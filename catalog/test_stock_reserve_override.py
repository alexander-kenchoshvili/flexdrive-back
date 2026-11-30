import json
from unittest.mock import patch
from uuid import uuid4

from django.contrib import admin
from django.contrib.admin.models import LogEntry
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import Client, RequestFactory, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from catalog.admin import InStockListFilter
from catalog.crossmotors_import import build_crossmotors_report, import_crossmotors_report, import_crossmotors_report_bulk
from catalog.models import Category, Product, ProductSupplierSource, SkuSequence, customer_in_stock_q
from catalog.recommendations import recommended_products
from catalog.supplier_reports import create_success_report, supplier_snapshot
from catalog.test_supplier_sync import feed_item
from commerce.inventory import consume_order_inventory
from commerce.models import Cart, Order, OrderItem, SupplierStockHold
from commerce.services import StockReservationError, add_product_to_cart, create_stock_reservation_from_cart, get_available_stock_quantity


FIELD = "crossmotors_safety_reserve_disabled"


@override_settings(
    STOREFRONT_ACCESS_GUARD_ENABLED=False,
    PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"],
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    },
)
class StockReserveOverrideTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(
            name="Parts", slug="stock-override-parts", sku_sequence=SkuSequence.objects.get(pk="01"),
        )
        cls.owner = get_user_model().objects.create_superuser("stock-owner", "stock@example.test", "password")

    def product(self, **values):
        n = Product.objects.count() + 1
        return Product.objects.create(**{
            "category": self.category, "name": f"ფარი {n}", "slug": f"stock-override-{n}",
            "sku": f"CM-OVERRIDE-{n}", "internal_sku": f"FD-01-{n:04d}",
            "price": 150, "supplier_price": 100, "shipping_weight_kg": 1,
            "stock_qty": 3, "supplier_stock_qty": 3, "supplier_source": "cross_motors",
            "status": "published", **values,
        })

    def data(self, product, **updates):
        values = {
            "name": product.name, "slug": product.slug, "sku": product.sku,
            "category": product.category_id, "status": product.status,
            "price": "150", "supplier_price": "100", "markup_percent_override": "50",
            "stock_qty": str(product.stock_qty), "side": product.side,
        }
        for prefix in ("images", "specs", "fitments", "supplier_stock_holds"):
            values.update({f"{prefix}-TOTAL_FORMS": "0", f"{prefix}-INITIAL_FORMS": "0"})
        values.update(updates)
        return values

    def editor(self, product):
        return reverse("admin:catalog_product_change", args=[product.pk])

    def test_default_is_protected_and_only_crossmotors_can_use_exception(self):
        product = self.product()
        self.assertFalse(getattr(product, FIELD))
        self.assertEqual(product.customer_available_stock_qty, 0)
        setattr(product, FIELD, True)
        self.assertEqual(product.customer_available_stock_qty, 3)
        product.supplier_source = ProductSupplierSource.MANUAL
        self.assertEqual(product.customer_available_stock_qty, 0)

    def test_sql_availability_matches_model_for_source_override_stock_and_owned_balance(self):
        expected = set()
        for source in ("manual", "cross_motors"):
            for enabled in (False, True):
                for stock in (0, 1, 3, 5, 6, 9):
                    for owned in (0, 2):
                        product = self.product(supplier_source=source, stock_qty=stock, **{FIELD: enabled})
                        Product.objects.filter(pk=product.pk).update(owned_stock_qty=owned)
                        product.refresh_from_db()
                        reserve = 0 if source == "cross_motors" and enabled else 5
                        quantity = owned + max(stock - reserve, 0)
                        self.assertEqual(product.customer_available_stock_qty, quantity)
                        if quantity:
                            expected.add(product.pk)
        self.assertEqual(set(Product.objects.filter(customer_in_stock_q()).values_list("pk", flat=True)), expected)
        self.assertEqual(set(Product.objects.exclude(customer_in_stock_q()).values_list("pk", flat=True)),
                         set(Product.objects.values_list("pk", flat=True)) - expected)

    def test_public_detail_filters_search_and_recommended_order_agree_after_toggle(self):
        protected = self.product()
        available = self.product(**{FIELD: True})
        zero = self.product(stock_qty=0, **{FIELD: True})
        listing = reverse("catalog-product-list")
        detail = reverse("catalog-product-detail", args=[available.public_slug])
        for query in ({"in_stock": "true"}, {"in_stock": "true", "q": available.internal_sku}):
            response = self.client.get(listing, query)
            self.assertEqual(response.status_code, 200)
            self.assertEqual([p["id"] for p in response.json()["results"]], [available.pk])
        response = self.client.get(listing, {"in_stock": "false"})
        self.assertEqual({p["id"] for p in response.json()["results"]}, {protected.pk, zero.pk})
        response = self.client.get(detail)
        self.assertTrue(response.json()["in_stock"])
        self.assertEqual(response.json()["stock_qty"], 3)
        self.assertNotIn(FIELD, response.json())
        rows = list(recommended_products(Product.objects.all()))
        self.assertEqual(rows[0].pk, available.pk)
        self.assertEqual([p.pk for p in rows if p.merch_stock], [available.pk])
        Product.objects.filter(pk=available.pk).update(**{FIELD: False})
        self.assertFalse(self.client.get(detail).json()["in_stock"])
        self.assertEqual(self.client.get(listing, {"in_stock": "true"}).json()["count"], 0)

    def test_admin_checkbox_save_on_off_audit_cache_and_stock_filters(self):
        product = self.product()
        other = self.product()
        self.client.force_login(self.owner)
        self.assertContains(self.client.get(self.editor(product)), f'name="{FIELD}"')
        model_admin = admin.site.get_model_admin(Product)
        for enabled in (True, False):
            with patch("catalog.signals.invalidate_groups") as invalidate, self.captureOnCommitCallbacks(execute=True):
                response = self.client.post(self.editor(product), self.data(product, **({FIELD: "on"} if enabled else {})))
            self.assertEqual(response.status_code, 302, response.context and response.context["adminform"].form.errors)
            product.refresh_from_db()
            other.refresh_from_db()
            self.assertEqual(getattr(product, FIELD), enabled)
            self.assertFalse(getattr(other, FIELD))
            self.assertEqual((product.stock_qty, product.supplier_stock_qty), (3, 3))
            self.assertEqual(product.customer_available_stock_qty, 3 if enabled else 0)
            self.assertTrue(invalidate.called)
            request = RequestFactory().get("/", {"in_stock": "yes"})
            selected = InStockListFilter(request, {"in_stock": ["yes"]}, Product, model_admin)
            self.assertEqual(set(selected.queryset(request, Product.objects.all()).values_list("pk", flat=True)),
                             {product.pk} if enabled else set())
        history = [json.loads(message) for message in LogEntry.objects.filter(object_id=str(product.pk)).values_list("change_message", flat=True)]
        self.assertIn(str(Product._meta.get_field(FIELD).verbose_name), str(history))

    def test_admin_save_uses_fresh_supplier_stock_and_preserves_unedited_override(self):
        product = self.product()
        self.client.force_login(self.owner)
        model_admin = admin.site.get_model_admin(Product)
        save = type(model_admin).save_model

        def synced_before_save(instance, request, obj, form, change):
            Product.objects.filter(pk=obj.pk).update(stock_qty=2, supplier_stock_qty=2,
                                                    supplier_stock_synced_at=timezone.now(), **{FIELD: True})
            save(instance, request, obj, form, change)

        with patch.object(type(model_admin), "save_model", synced_before_save):
            response = self.client.post(self.editor(product), self.data(product))
        self.assertEqual(response.status_code, 302)
        product.refresh_from_db()
        self.assertEqual((product.stock_qty, product.supplier_stock_qty), (2, 2))
        self.assertTrue(getattr(product, FIELD))

    def test_invalid_form_readonly_user_csrf_and_manual_product_cannot_enable_override(self):
        product = self.product()
        self.client.force_login(self.owner)
        response = self.client.post(self.editor(product), self.data(product, name="", **{FIELD: "on"}))
        self.assertEqual(response.status_code, 200)
        product.refresh_from_db()
        self.assertFalse(getattr(product, FIELD))
        strict = Client(enforce_csrf_checks=True)
        strict.force_login(self.owner)
        self.assertEqual(strict.post(self.editor(product), self.data(product, **{FIELD: "on"})).status_code, 403)
        viewer = get_user_model().objects.create_user("stock-viewer", is_staff=True)
        viewer.user_permissions.add(Permission.objects.get(codename="view_product"))
        self.client.force_login(viewer)
        self.assertEqual(self.client.get(self.editor(product)).status_code, 200)
        self.assertEqual(self.client.post(self.editor(product), self.data(product, **{FIELD: "on"})).status_code, 403)
        self.client.force_login(self.owner)
        manual = self.product(supplier_source="manual")
        self.assertNotContains(self.client.get(self.editor(manual)), f'name="{FIELD}"')
        self.assertEqual(self.client.post(self.editor(manual), self.data(manual, **{FIELD: "on"})).status_code, 302)
        manual.refresh_from_db()
        self.assertFalse(getattr(manual, FIELD))

    def test_both_supplier_imports_keep_override_and_continue_real_stock_updates(self):
        product = self.product(sku="CM-000015", **{FIELD: True})
        for importer in (import_crossmotors_report, import_crossmotors_report_bulk):
            for qty in (3, 1, 0):
                with self.subTest(importer=importer.__name__, qty=qty):
                    importer(build_crossmotors_report([feed_item(qty=qty)]))
                    product.refresh_from_db()
                    self.assertTrue(getattr(product, FIELD))
                    self.assertEqual((product.supplier_stock_qty, product.stock_qty), (qty, qty))
                    self.assertEqual(product.customer_available_stock_qty, qty)
                    self.assertEqual(product.price, 150)

    def test_supplier_report_uses_override_and_owned_stock_without_false_restock(self):
        product = self.product(sku="CM-000015", **{FIELD: True})
        before = supplier_snapshot()
        Product.objects.filter(pk=product.pk).update(stock_qty=1)
        report = create_success_report(started_at=timezone.now(), before=before, after=supplier_snapshot())
        self.assertEqual(report.changes["out_of_stock"]["count"], 0)
        before = supplier_snapshot()
        Product.objects.filter(pk=product.pk).update(stock_qty=0)
        report = create_success_report(started_at=timezone.now(), before=before, after=supplier_snapshot())
        self.assertEqual(report.changes["out_of_stock"]["count"], 1)

    def test_cart_and_checkout_reservations_still_limit_sellable_quantity(self):
        product = self.product(**{FIELD: True})
        cart = Cart.objects.create(user=self.owner)
        add_product_to_cart(cart, product, 2)
        with self.assertRaises(ValidationError):
            add_product_to_cart(cart, product, 2)
        reservation = create_stock_reservation_from_cart(cart=cart, user=self.owner)
        self.assertEqual(get_available_stock_quantity(product=product), 1)
        self.assertEqual(get_available_stock_quantity(product=product, exclude_reservation_ids=[reservation.pk]), 3)
        other = Cart.objects.create(guest_token=uuid4())
        add_product_to_cart(other, product, 2)
        with self.assertRaises(StockReservationError):
            create_stock_reservation_from_cart(cart=other, guest_token=other.guest_token)
        Product.objects.filter(pk=product.pk).update(**{FIELD: False})
        product.refresh_from_db()
        self.assertEqual(get_available_stock_quantity(product=product), 0)
        self.assertEqual(reservation.items.get().quantity, 2)
        with self.assertRaises(ValidationError):
            add_product_to_cart(cart, product, 1)

    def test_sale_and_supplier_resync_keep_real_holds_with_exception_enabled(self):
        product = self.product(sku="CM-000015", **{FIELD: True})
        order = Order.objects.create(order_number="STOCK-OVERRIDE-SALE", subtotal=150, total=150)
        OrderItem.objects.create(order=order, product=product, product_name=product.name, sku=product.sku,
                                 unit_price=150, line_total=150, quantity=1)
        consume_order_inventory(order=order)
        consume_order_inventory(order=order)
        self.assertEqual(SupplierStockHold.objects.get().quantity, 1)
        for importer in (import_crossmotors_report, import_crossmotors_report_bulk):
            importer(build_crossmotors_report([feed_item(qty=3)]))
            product.refresh_from_db()
            self.assertEqual(product.stock_qty, 2)
            self.assertEqual(product.customer_available_stock_qty, 2)
            self.assertTrue(getattr(product, FIELD))
