from io import BytesIO

from django import forms
from django.contrib import admin, messages
from django.http import FileResponse, Http404, HttpResponseNotAllowed, HttpResponseRedirect
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils.html import format_html, format_html_join
from django.utils import timezone

from .models import WingoShipment
from .wingo import WingoClient, WingoError
from .wingo_shipments import (
    CREATION_UNCONFIRMED_MESSAGE, can_submit, get_shipment_label, recover_submission, submit_shipment,
)
from .wingo_tracking import STATUS_LABELS, WingoTrackingError, provider_datetime, sync_shipment
from .wingo_services import booking_deadline, delivery_summary
from .delivery_quote_data import DeliveryQuoteError
from .courier_state import wingo_cancellation_verified


def _wingo_status_time(shipment, status):
    for observation in shipment.tracking_history:
        if observation.get("status") != status or observation.get("result") != "synced":
            continue
        try:
            updated_at = provider_datetime(observation.get("provider_updated_at"))
        except WingoTrackingError:
            continue
        return timezone.localtime(updated_at).strftime("%d.%m.%Y %H:%M:%S")
    return "—"


class WingoPrepareForm(forms.Form):
    parcel_count = forms.IntegerField(label="შეფუთვების რაოდენობა", min_value=1, max_value=1000, initial=1,
        help_text="მიუთითეთ ყუთების ან ცალკე შეფუთული ამანათების რაოდენობა, და არა პროდუქტების რაოდენობა.",
        error_messages={"required": "მიუთითეთ შეფუთვების რაოდენობა.", "invalid": "მიუთითეთ მთელი რიცხვი.",
                        "min_value": "მინიმუმ ერთი შეფუთვაა საჭირო.", "max_value": "მაქსიმუმ 1000 შეფუთვაა დასაშვები."})
    prepared = forms.BooleanField(label="ნივთები შემოწმებულია, შეფუთულია და მზადაა კურიერისთვის",
        error_messages={"required": "დაადასტურეთ ნივთების შემოწმება და მომზადება."})

    def __init__(self, *args, late=False, **kwargs):
        super().__init__(*args, **kwargs)
        if late:
            self.fields["late_delivery_confirmed"] = forms.BooleanField(
                label="მომხმარებელთან შეთანხმებულია სტანდარტული მიტანის ვადის გადაწევა",
                error_messages={"required": "დაადასტურეთ მომხმარებელთან ახალი ვადის შეთანხმება."})


class OrderWingoAdminMixin:
    def get_urls(self):
        routes = [("submit", self.wingo_submit_view), ("recover", self.wingo_recover_view),
                  ("tracking", self.wingo_tracking_view),
                  ("label", self.wingo_label_view)]
        return [path(f"<path:object_id>/wingo-{action}/", self.admin_site.admin_view(view),
                     name=f"commerce_order_wingo_{action}") for action, view in routes] + super().get_urls()

    def get_fieldsets(self, request, obj=None):
        fields = super().get_fieldsets(request, obj)
        return fields if obj and obj.delivery_provider == "wingo" else [row for row in fields if row[0] != "Wingo მიწოდება"]

    def changeform_view(self, request, object_id=None, form_url="", extra_context=None):
        context = dict(extra_context or {})
        order = self.get_object(request, object_id) if object_id else None
        if order and order.delivery_provider == "wingo" and self.has_change_permission(request, order):
            shipment = WingoShipment.objects.filter(order=order).first()
            context["show_wingo_submit"] = can_submit(order)
            context["show_wingo_recover"] = bool(shipment and shipment.state in {"unknown", "submitting"})
            context["wingo_creation_pending_message"] = CREATION_UNCONFIRMED_MESSAGE
            context["show_wingo_tracking"] = bool(shipment and shipment.state == "created" and shipment.provider_order_id)
            context["show_wingo_label"] = context["show_wingo_tracking"] and shipment.carrier_status not in {10, 11}
            context["wingo_platform_actions"] = context["show_wingo_tracking"]
            context["wingo_cancellation_verified"] = wingo_cancellation_verified(shipment)
            for action in ("submit", "recover", "label", "tracking"):
                context[f"wingo_{action}_url"] = reverse(f"admin:commerce_order_wingo_{action}", args=[order.pk])
        return super().changeform_view(request, object_id, form_url, context)

    @admin.display(description="გზავნილი")
    def wingo_overview(self, obj):
        shipment = WingoShipment.objects.filter(order=obj).first()
        summary = delivery_summary(obj) or {"label": "მიწოდების ტიპი შესამოწმებელია", "estimate_label": ""}
        intro = format_html("<p>მომსახურება: <strong>{}</strong><br>შეკვეთაზე ნაჩვენები ვადა: {}</p>",
                            summary["label"], summary["estimate_label"] or "—")
        if shipment is None:
            return format_html("{}<p>გზავნილი ჯერ არ შექმნილა. ნივთების მომზადების შემდეგ გამოიყენეთ „Wingo-ში გაგზავნა“.</p>", intro)
        price = f"{shipment.booked_price:.2f} ₾" if shipment.booked_price is not None else "ჯერ არ დადასტურებულა"
        difference = (f"{shipment.booked_price - obj.carrier_delivery_cost:+.2f} ₾"
                      if shipment.booked_price is not None else "ჯერ არ დადასტურებულა")
        history = format_html_join("", "<li>{} — {}{}</li>", (
            (row.get("observed_at", "—"), STATUS_LABELS.get(row.get("status"), "უცნობი სტატუსი"),
             " (საჭიროა გადამოწმება)" if row.get("result") == "review" else
             " (ძველი პასუხი — უგულებელყოფილია)" if row.get("result") == "stale" else "")
            for row in shipment.tracking_history[-20:]))
        pending = ("მიღებული შეტყობინება ჯერ ვერ გადამოწმდა. გამოიყენეთ „Wingo-ს სტატუსის განახლება“."
                   if shipment.webhook_received_at and (not shipment.webhook_checked_at
                   or shipment.webhook_received_at > shipment.webhook_checked_at) else "")
        automatic = ("ავტომატური განახლების მისამართი გაგზავნილია Wingo-ში."
                     if shipment.request_payload.get("callback_url") else
                     "ამ გზავნილს ავტომატური განახლების მისამართი არ გაგზავნია. სტატუსი შეამოწმეთ ღილაკით.")
        return format_html(
            "{}<p><strong>{}</strong></p><p>გზავნილის ნომერი: {}<br>შეფუთვები: {}<br>"
            "მომხმარებლის მიერ გადახდილი მიტანა: {} ₾<br>შენახული საკურიერო ტარიფი: {} ₾<br>"
            "Wingo-ში დაფიქსირებული ფასი: {}<br>სხვაობა ტარიფთან: {}<br>"
            "გზავნილის დადასტურების დრო: {}<br>Wingo-ს სტატუსი: {}<br>"
            "ჩასაბარებლად გატანის დრო (Wingo): <strong>{}</strong><br>"
            "ჩაბარების დრო (Wingo): <strong>{}</strong><br>გაუქმების დადასტურება: {}<br>"
            "ბოლო წარმატებული შემოწმება: {}</p><p>{}</p><p>{}</p><p>{}</p><p>{}</p>"
            "<p>ბოლო 20 დაკვირვება (შემოწმების დრო):</p><ul>{}</ul>",
            intro, shipment.get_state_display(), shipment.tracking_number or "—", shipment.parcel_count,
            obj.delivery_price, obj.carrier_delivery_cost, price, difference,
            shipment.submitted_at or "—", STATUS_LABELS.get(shipment.carrier_status, "ჯერ არ დადასტურებულა"),
            _wingo_status_time(shipment, 6), _wingo_status_time(shipment, 9),
            shipment.cancellation_verified_at if wingo_cancellation_verified(shipment) else "ჯერ არ დადასტურებულა",
            shipment.tracking_checked_at or "—", shipment.last_error, shipment.tracking_error,
            pending, automatic, history)

    def _wingo_order(self, request, object_id):
        order = self._get_action_order(request, object_id)
        if order.delivery_provider != "wingo":
            raise Http404
        return order

    def _wingo_order_url(self, order):
        return reverse("admin:commerce_order_change", args=[order.pk])

    def _wingo_submit_options(self):
        return {}

    def _wingo_action(self, request, order, *, title, action, form=None, recovery=False, tracking=False):
        request.current_app = self.admin_site.name
        return TemplateResponse(request, "admin/commerce/order/wingo_action.html", {
            **self.admin_site.each_context(request), "opts": self.model._meta, "original": order,
            "title": title, "action": action, "form": form, "recovery": recovery, "tracking": tracking,
            "delivery_summary": delivery_summary(order),
            "cancel_url": self._wingo_order_url(order),
            "warehouse_view": self.admin_site.name == "warehouse",
        })

    def wingo_submit_view(self, request, object_id):
        order = self._wingo_order(request, object_id)
        if request.method not in {"GET", "POST"}:
            return HttpResponseNotAllowed(["GET", "POST"])
        if not can_submit(order):
            self.message_user(request, "გაგზავნა შეუძლებელია. გადაამოწმეთ გადახდა და არსებული გზავნილის შედეგი.", messages.WARNING)
            return HttpResponseRedirect(self._wingo_order_url(order))
        try:
            deadline = booking_deadline(order)
        except DeliveryQuoteError:
            deadline = None  # Service validation below still rejects malformed saved dates.
        late = bool(deadline and timezone.now() >= deadline and order.delivery_service_slug == "standard")
        form = WingoPrepareForm(request.POST if request.method == "POST" else None, late=late)
        if request.method == "POST" and form.is_valid():
            try:
                shipment = submit_shipment(order.pk, **form.cleaned_data, **self._wingo_submit_options())
            except WingoError as exc:
                if not can_submit(order):
                    shipment = WingoShipment.objects.filter(order=order).first()
                    if shipment and shipment.state in {"unknown", "submitting"}:
                        try:
                            # No POST retry. Limit this inline check; the manual
                            # action retains the full ten-page recovery search.
                            recover_submission(order.pk, max_pages=2, client=WingoClient.from_settings(
                                connect_timeout=2, read_timeout=4))
                        except WingoError:
                            pass  # Unverified creation remains blocked, not failed.
                        shipment.refresh_from_db()
                    if shipment and shipment.state == "created":
                        return self._wingo_submission_success(request, order, shipment, late=late)
                    message = (CREATION_UNCONFIRMED_MESSAGE if shipment and
                               shipment.state in {"unknown", "submitting"} else str(exc))
                    self.message_user(request, message, messages.WARNING)
                    return HttpResponseRedirect(self._wingo_order_url(order))
                form.add_error(None, str(exc))
            else:
                return self._wingo_submission_success(request, order, shipment, late=late)
        return self._wingo_action(request, order, title="Wingo-ში გაგზავნა", action="Wingo-ში გაგზავნის დადასტურება", form=form)

    def _wingo_submission_success(self, request, order, shipment, *, late):
        self.log_change(request, order, "Wingo-ს გზავნილი შექმნილია." +
                        (" სტანდარტული მიტანის ვადის გადაწევა შეთანხმებულია მომხმარებელთან." if late else ""))
        self.message_user(request, f"გზავნილი წარმატებით შეიქმნა. ნომერი: {shipment.tracking_number}", messages.SUCCESS)
        return HttpResponseRedirect(self._wingo_order_url(order))

    def wingo_recover_view(self, request, object_id):
        order = self._wingo_order(request, object_id)
        if request.method not in {"GET", "POST"}:
            return HttpResponseNotAllowed(["GET", "POST"])
        if request.method == "POST":
            try:
                shipment = recover_submission(order.pk)
            except WingoError as exc:
                self.message_user(request, str(exc), messages.ERROR)
            else:
                self.log_change(request, order, "არსებული Wingo გზავნილი დაუკავშირდა შეკვეთას.")
                self.message_user(request, f"არსებული გზავნილი დადასტურდა: {shipment.tracking_number}. ახალი არ შექმნილა.")
            return HttpResponseRedirect(reverse("admin:commerce_order_change", args=[order.pk]))
        return self._wingo_action(request, order, title="Wingo-ში გაგზავნის შედეგის გადამოწმება",
                                  action="არსებული გზავნილის მოძებნა", recovery=True)

    def wingo_label_view(self, request, object_id):
        order = self._wingo_order(request, object_id)
        if request.method != "GET":
            return HttpResponseNotAllowed(["GET"])
        size = request.GET.get("size", "a4")
        if size not in {"a4", "small"}:
            raise Http404
        try:
            pdf = get_shipment_label(order.pk, size=size)
        except WingoError as exc:
            self.message_user(request, str(exc), messages.ERROR)
            return HttpResponseRedirect(self._wingo_order_url(order))
        response = FileResponse(BytesIO(pdf), content_type="application/pdf",
            as_attachment=request.GET.get("download") == "1", filename=f"wingo-order-{order.pk}-{size}.pdf")
        response["Cache-Control"] = "private, no-store"
        response["Pragma"] = "no-cache"
        response["X-Content-Type-Options"] = "nosniff"
        return response

    def wingo_tracking_view(self, request, object_id):
        order = self._wingo_order(request, object_id)
        if request.method not in {"GET", "POST"}:
            return HttpResponseNotAllowed(["GET", "POST"])
        if request.method == "POST":
            try:
                result = sync_shipment(order.pk)
            except WingoError as exc:
                self.message_user(request, str(exc), messages.ERROR)
            else:
                self.log_change(request, order, "Wingo-ს სტატუსი გადამოწმებულია.")
                message = {"synced": "Wingo-ს სტატუსი განახლდა.",
                           "review": "Wingo-ს პასუხი შენახულია. იხილეთ შეკვეთაზე შენიშვნა.",
                           "stale": "ძველი პასუხი უგულებელყოფილია. შენახული მდგომარეობა უცვლელია.",
                           "skipped": "მიმდინარე შემოწმება უფრო ახალმა შემოწმებამ ჩაანაცვლა."}[result]
                self.message_user(request, message, messages.SUCCESS if result == "synced" else messages.WARNING)
            return HttpResponseRedirect(reverse("admin:commerce_order_change", args=[order.pk]))
        return self._wingo_action(request, order, title="Wingo-ს სტატუსის განახლება",
                                  action="მიმდინარე სტატუსის შემოწმება", tracking=True)
