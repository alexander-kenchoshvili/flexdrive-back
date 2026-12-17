from django.contrib import admin
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils.decorators import method_decorator
from django.views.decorators.http import require_GET

from .models import Order, WingoShipment
from .warehouse_access import is_warehouse_worker
from .wingo_order_admin import OrderWingoAdminMixin
from .wingo_shipments import can_submit


class WarehouseLoginForm(AuthenticationForm):
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not is_warehouse_worker(user):
            raise ValidationError(self.error_messages["invalid_login"], code="invalid_login",
                                  params={"username": self.username_field.verbose_name})


class WarehouseOrderAdmin(OrderWingoAdminMixin, admin.ModelAdmin):
    # Only the explicitly wired methods below are exposed; no model admin is registered.
    def _get_action_order(self, request, object_id):
        return get_object_or_404(Order, pk=object_id, show_in_warehouse=True)

    def _wingo_order_url(self, order):
        return reverse("warehouse:order", args=[order.pk])

    def _wingo_submit_options(self):
        return {"require_warehouse_visibility": True}

    @method_decorator(require_GET)
    def detail_view(self, request, object_id):
        order = self._get_action_order(request, object_id)
        shipment = WingoShipment.objects.filter(order=order).first()
        show_label = bool(shipment and shipment.state == "created" and shipment.provider_order_id
                          and shipment.carrier_status not in {10, 11})
        request.current_app = self.admin_site.name
        return TemplateResponse(request, "admin/commerce/warehouse/order.html", {
            **self.admin_site.each_context(request),
            "title": f"შეკვეთა {order.order_number}",
            "items": order.items.order_by("pk").values("product_name", "sku", "internal_sku", "quantity"),
            "show_wingo_submit": can_submit(order),
            "show_wingo_label": show_label,
            "wingo_submit_url": reverse("warehouse:submit", args=[order.pk]),
            "wingo_label_url": reverse("warehouse:label", args=[order.pk]),
        })


class WarehouseAdminSite(admin.AdminSite):
    site_header = "FlexDrive — საწყობის შეკვეთები"
    site_title = "FlexDrive — საწყობი"
    site_url = None
    enable_nav_sidebar = False
    login_form = WarehouseLoginForm

    def has_permission(self, request):
        return is_warehouse_worker(request.user)

    def login(self, request, extra_context=None):
        response = super().login(request, extra_context)
        if self.has_permission(request):
            return redirect("warehouse:index")
        return response

    def get_urls(self):
        orders = WarehouseOrderAdmin(Order, self)
        account_routes = {"index", "login", "logout", "password_change", "password_change_done", None}
        return [
            path("orders/<int:object_id>/", self.admin_view(orders.detail_view), name="order"),
            path("orders/<int:object_id>/send/", self.admin_view(orders.wingo_submit_view), name="submit"),
            path("orders/<int:object_id>/label/", self.admin_view(orders.wingo_label_view), name="label"),
        ] + [route for route in super().get_urls() if route.name in account_routes]

    def index(self, request, extra_context=None):
        orders = Order.objects.filter(show_in_warehouse=True).order_by("-pk").values("pk", "order_number")
        request.current_app = self.name
        return TemplateResponse(request, "admin/commerce/warehouse/index.html", {
            **self.each_context(request),
            "title": "საწყობის შეკვეთები",
            "orders": Paginator(orders, 50).get_page(request.GET.get("page")),
        })


warehouse_site = WarehouseAdminSite(name="warehouse")
