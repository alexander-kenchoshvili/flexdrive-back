from datetime import timedelta
from decimal import Decimal
from uuid import uuid4

from django.contrib.admin.models import LogEntry
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from business.reports import ReportPeriod, build_dashboard_report
from catalog.models import Category, Product

from .models import Order, PaymentTransaction, StockReservation, StockReservationItem, WingoShipment
from .serializers import CheckoutSerializer


@override_settings(STORAGES={
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
})
class ManualOrderTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.admin = users.create_user(
            username="manual-order-admin", email="admin@example.test", is_staff=True, is_superuser=True,
        )
        cls.staff = users.create_user(username="manual-order-staff", email="staff@example.test", is_staff=True)
        cls.product = Product.objects.create(
            category=Category.objects.create(name="ცხაურა", slug="manual-grille"),
            name="სატესტო ნაწილი", sku="TEST-MANUAL", internal_sku="FD-01-8999",
            slug="manual-part", price=Decimal("120.00"), supplier_price=Decimal("59.00"), stock_qty=3,
            status="published",
        )

    def setUp(self):
        self.url = reverse("admin:commerce_order_add")
        self.client.force_login(self.admin)
        self.paid_on = timezone.localdate() - timedelta(days=2)
        self.data = {
            "submission_key": uuid4(), "first_name": "სატესტო", "last_name": "მყიდველი",
            "personal_number": "00000000001", "phone": "555000000", "product": self.product.pk,
            "quantity": 1, "unit_price": "100.00", "paid_on": self.paid_on.isoformat(),
            "bank_reference": "TEST-TRANSFER", "confirmed_payment": "on", "status": "shipped",
        }

    def test_admin_form_and_permissions(self):
        changelist = self.client.get(reverse("admin:commerce_order_changelist"))
        self.assertContains(changelist, "ხელით შეკვეთის შექმნა")
        form = self.client.get(self.url)
        self.assertContains(form, "პირადი ნომერი")
        self.assertContains(form, "admin-autocomplete")
        self.client.force_login(self.staff)
        self.assertEqual(self.client.post(self.url, self.data).status_code, 403)
        self.assertFalse(Order.objects.exists())
        self.assertNotIn("bank_transfer", CheckoutSerializer().fields["payment_method"].choices)

    def test_order_appears_once_in_business_totals_on_transfer_date(self):
        response = self.client.post(self.url, self.data)
        self.assertEqual(response.status_code, 302, response.context["form"].errors if response.status_code == 200 else "")
        order = Order.objects.get()
        self.assertRedirects(response, reverse("admin:commerce_order_change", args=[order.pk]))
        self.assertEqual(order.personal_number, "00000000001")
        self.assertEqual((order.checkout_source, order.payment_method, order.payment_status),
                         ("manual", "bank_transfer", "paid"))
        self.assertEqual((order.delivery_provider, order.status, order.delivery_price), ("taxi", "shipped", 0))
        self.assertFalse(WingoShipment.objects.exists())
        self.assertEqual(order.items.get().inventory.purchase_total_gross, Decimal("59.00"))

        self.assertEqual(self.client.post(self.url, self.data).status_code, 302)
        duplicate = self.client.post(self.url, {**self.data, "submission_key": uuid4()})
        self.assertFormError(duplicate.context["form"], "bank_reference", "ამ ნომრით გადარიცხვა უკვე აღრიცხულია.")
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(PaymentTransaction.objects.count(), 1)
        self.assertEqual(LogEntry.objects.filter(object_id=str(order.pk)).count(), 1)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_qty, 2)

        report = build_dashboard_report(ReportPeriod(self.paid_on, self.paid_on))["summary"]
        self.assertEqual(report["paid_orders"], 1)
        self.assertEqual(report["product_received"], "100.00")
        self.assertEqual(report["delivery_received"], "0.00")
        self.assertEqual(report["unallocated_events"], 0)

    def test_reserved_stock_is_protected_and_already_adjusted_stock_is_untouched(self):
        reservation = StockReservation.objects.create(
            user=self.admin, source="cart", expires_at=timezone.now() + timedelta(minutes=10),
        )
        StockReservationItem.objects.create(
            reservation=reservation, product=self.product, quantity=3, unit_price_snapshot=Decimal("100.00"),
        )
        response = self.client.post(self.url, self.data)
        self.assertFormError(response.context["form"], "quantity", "არჩეული რაოდენობა თავისუფალ მარაგს აღემატება.")
        self.assertFalse(Order.objects.exists())
        self.assertFalse(PaymentTransaction.objects.exists())

        response = self.client.post(self.url, {**self.data, "stock_already_adjusted": "on"})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Order.objects.get().stock_already_adjusted)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_qty, 3)

    def test_validation_rejects_invalid_id_and_unconfirmed_transfer(self):
        response = self.client.post(self.url, {**self.data, "personal_number": "123", "confirmed_payment": ""})
        self.assertEqual(set(response.context["form"].errors), {"personal_number", "confirmed_payment"})
        self.assertFalse(Order.objects.exists())
