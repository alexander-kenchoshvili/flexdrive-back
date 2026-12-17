from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import Client, override_settings
from django.urls import reverse

from .models import Order, WingoShipment
from .test_wingo_shipments import PDF, WingoShipmentFixture
from .warehouse_access import WAREHOUSE_GROUP
from .wingo_shipments import WingoShipmentError


@override_settings(STORAGES={
    "default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
})
class WarehouseAdminTests(WingoShipmentFixture):
    def setUp(self):
        super().setUp()
        self.worker = get_user_model().objects.create_user(
            username="warehouse-worker", email="worker@example.com", password="test-password",
        )
        self.worker.groups.add(Group.objects.get(name=WAREHOUSE_GROUP))
        self.owner = get_user_model().objects.create_superuser(
            username="warehouse-owner", email="owner@example.com", password="test-password",
        )

    def order_url(self, name):
        return reverse(f"warehouse:{name}", args=[self.order.pk])

    def test_main_admin_login_leads_to_warehouse_and_other_admin_routes_stay_private(self):
        for login_url in (reverse("admin:login"), reverse("warehouse:login")):
            with self.subTest(login_url=login_url):
                client = Client()
                response = client.post(login_url, {"username": self.worker.username, "password": "test-password"})
                self.assertRedirects(response, reverse("warehouse:index"))
                self.assertEqual(client.get(reverse("warehouse:index") + "r/1/1/").status_code, 404)
                for name, args in (
                    ("admin:commerce_order_changelist", []),
                    ("admin:commerce_order_change", [self.order.pk]),
                    ("admin:commerce_order_wingo_submit", [self.order.pk]),
                    ("admin:commerce_order_wingo_label", [self.order.pk]),
                    ("admin:accounts_customuser_changelist", []),
                    ("accounting-report", []),
                ):
                    response = client.get(reverse(name, args=args))
                    self.assertEqual(response.status_code, 302, name)
                    self.assertTrue(response.url.startswith(reverse("admin:login")), name)

        self.client.force_login(self.owner)
        self.assertContains(self.client.get(reverse("admin:commerce_order_change", args=[self.order.pk])),
                            'name="show_in_warehouse"')
        self.assertEqual(self.client.get(reverse("warehouse:index")).status_code, 302)

    def test_only_marked_orders_are_listed_and_direct_access_is_revoked(self):
        self.client.force_login(self.worker)
        self.assertNotContains(self.client.get(reverse("warehouse:index")), self.order.order_number)
        self.change_order(show_in_warehouse=True)
        hidden = Order.objects.create(order_number="UNSHARED-ORDER", subtotal=0, total=0)
        page = self.client.get(reverse("warehouse:index"))
        self.assertContains(page, self.order.order_number)
        self.assertNotContains(page, hidden.order_number)
        detail = self.client.get(self.order_url("order"))
        self.assertContains(detail, "სატესტო ნაწილი")
        self.assertContains(detail, "FD-03-0001")
        self.assertNotContains(detail, self.order.personal_number)
        self.assertNotContains(detail, str(self.order.public_token))
        self.assertContains(detail, self.order_url("submit"))

        self.change_order(show_in_warehouse=False)
        for route in ("order", "submit", "label"):
            self.assertEqual(self.client.get(self.order_url(route)).status_code, 404)
        self.assertEqual(self.client.post(self.order_url("submit"), {"parcel_count": 1, "prepared": "on"}).status_code, 404)

        with self.assertRaisesMessage(WingoShipmentError, "საწყობის განყოფილებაში აღარ არის ხელმისაწვდომი"):
            self.submit(require_warehouse_visibility=True)
        self.carrier.create_order.assert_not_called()

    def test_worker_sends_once_then_prints_existing_label(self):
        self.change_order(show_in_warehouse=True)
        self.client.force_login(self.worker)
        confirm = self.client.get(self.order_url("submit"))
        self.assertContains(confirm, 'name="parcel_count"')
        self.assertNotContains(confirm, self.order.address_line)
        with patch("commerce.wingo_shipments.WingoClient.from_settings", return_value=self.carrier):
            for _ in range(2):
                response = self.client.post(self.order_url("submit"), {"parcel_count": 1, "prepared": "on"})
                self.assertRedirects(response, self.order_url("order"), fetch_redirect_response=False)
            shipment = WingoShipment.objects.get(order=self.order)
            self.carrier.get_order.return_value = self.result(shipment.request_payload)
            self.carrier.get_label.return_value = PDF
            detail = self.client.get(self.order_url("order"))
            self.assertContains(detail, self.order_url("label"))
            self.assertNotContains(detail, self.order_url("submit"))
            label = self.client.get(self.order_url("label"))
            self.assertEqual(b"".join(label.streaming_content), PDF)
            self.assertIn("no-store", label["Cache-Control"])
        self.carrier.create_order.assert_called_once()

    def test_ordinary_user_cannot_use_warehouse_and_booking_post_needs_csrf(self):
        unrelated = get_user_model().objects.create_user(username="ordinary-user", email="user@example.com")
        self.client.force_login(unrelated)
        self.assertEqual(self.client.get(reverse("warehouse:index")).status_code, 302)
        self.change_order(show_in_warehouse=True)
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.worker)
        self.assertEqual(client.post(self.order_url("submit"), {"parcel_count": 1, "prepared": "on"}).status_code, 403)
