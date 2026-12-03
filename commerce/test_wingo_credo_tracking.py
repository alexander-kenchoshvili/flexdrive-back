"""Real local Credo completion followed by authenticated, mocked Wingo reads."""

import copy
import json
from datetime import timedelta
from unittest.mock import Mock, patch
from uuid import uuid4

from django.test import override_settings
from django.urls import reverse
from django.utils import timezone

from .credo_checkout import apply_credo_observation, prepare_buy_now_credo_application
from .models import BuyNowSession, Cart, CartItem, CredoApplication, Order, OrderReturn, PaymentTransaction
from .test_credo_checkout import CredoCheckoutFixture
from .test_wingo import reference_client
from .test_wingo_checkout import item
from .wingo import WingoClient
from .wingo_locations import WingoLocality, resolve_delivery_location
from .wingo_quotes import build_delivery_quote
from .wingo_references import refresh_wingo_references
from .wingo_shipments import can_submit, submit_shipment
from .wingo_tracking import sync_shipment
from .wingo_webhook_urls import webhook_token


@override_settings(WINGO_MERCHANT_USER_ID="merchant-test-id", WINGO_PICKUP_TITLE="Test store",
                   WINGO_PICKUP_ADDRESS="Test warehouse", WINGO_PICKUP_PHONE="+995322123456")
class WingoCredoTrackingTests(CredoCheckoutFixture):
    def setUp(self):
        super().setUp()
        refresh_wingo_references(client=reference_client())
        mapping = WingoLocality.objects.get(external_id="oayK3wTbTlSTuvTHkTHc")
        location = resolve_delivery_location(mapping.region_id, mapping.pk)
        # Preserve the object returned by the fixture's validated-quote boundary.
        self.quote.clear()
        self.quote.update(build_delivery_quote(source="cart", items=[item()], region=location, city=location))
        self.data.update(delivery_region_id=mapping.region_id, delivery_city_id=mapping.pk)
        self.clock = timezone.now()
        self.carrier = Mock(spec=WingoClient)
        self.carrier.api_base_url = "https://wingo.example/api/v1"
        self.carrier.account_mode = "test"
        self.carrier.create_order.side_effect = lambda payload: {
            **copy.deepcopy(payload), "id": "wingo-" + payload["supplierOrderId"],
            "orderNumber": "tracking-" + payload["supplierOrderId"],
            "serviceFee": 46, "orderStatusId": 1,
        }

    def signed_shipment(self, source="cart", offer="dayavi"):
        options = dict(user=None, validated_data=self.data, terms_acceptance=self.terms,
                       idempotency_key=uuid4(), requested_offer=offer, merchant_id="999999999999",
                       reservation_ttl_seconds=1200)
        if source == "cart":
            cart = Cart.objects.create(guest_token=uuid4())
            CartItem.objects.create(cart=cart, product=self.product, quantity=1, unit_price_snapshot=150)
            application = self.prepare(cart=cart, **options).application
        else:
            session = BuyNowSession.objects.create(guest_token=uuid4(), product=self.product,
                                                   quantity=1, unit_price_snapshot=150)
            application = prepare_buy_now_credo_application(session=session, **options).application
        application = apply_credo_observation(application.pk, 12)
        self.order = application.order
        self.assertEqual((self.order.status, self.order.payment_status), ("new", "pending"))
        self.shipment = submit_shipment(self.order.pk, parcel_count=1, prepared=True, client=self.carrier)
        return application

    def current_result(self, status, seconds):
        return {**copy.deepcopy(self.shipment.request_payload), "id": self.shipment.provider_order_id,
                "orderNumber": self.shipment.tracking_number, "serviceFee": 46, "orderStatusId": status,
                "updatedAt": (self.clock + timedelta(seconds=seconds)).isoformat()}

    def sync(self, status, seconds=0, *, webhook=False):
        self.carrier.get_order.return_value = self.current_result(status, seconds)
        if webhook:
            body = {"event": "order.status_changed", "timestamp": self.clock.isoformat(), "order": {
                "id": self.shipment.provider_order_id, "orderNumber": self.shipment.tracking_number,
                "supplierOrderId": self.order.order_number, "orderStatusId": status}}
            url = reverse("commerce-wingo-webhook", args=[self.order.public_token, webhook_token(self.order)])
            with patch("commerce.wingo_tracking.WingoClient.from_settings", return_value=self.carrier):
                response = self.client.post(url, data=json.dumps(body), content_type="application/json")
            self.assertEqual(response.status_code, 200)
            outcome = response.json()["result"]
        else:
            outcome = sync_shipment(self.order.pk, client=self.carrier)
        self.order.refresh_from_db()
        self.shipment.refresh_from_db()
        return outcome

    def test_both_offers_and_sources_follow_all_five_stages_before_cash(self):
        for source in ("cart", "buy_now"):
            for offer in ("installment", "dayavi"):
                with self.subTest(source=source, offer=offer):
                    application = self.signed_shipment(source, offer)
                    before = Order.objects.values().get(pk=self.order.pk)
                    self.product.refresh_from_db()
                    stock = self.product.stock_qty
                    for seconds, (carrier, expected) in enumerate((
                        (1, "new"), (2, "confirmed"), (3, "confirmed"), (5, "processing"),
                        (6, "shipped"), (7, "shipped"), (9, "delivered"),
                    )):
                        self.assertEqual(self.sync(carrier, seconds, webhook=True), "synced")
                        self.assertEqual(self.order.status, expected)
                        summary = self.client.get(reverse("commerce-order-summary", args=[self.order.public_token]))
                        self.assertEqual(summary.status_code, 200)
                        self.assertEqual((summary.json()["status"], summary.json()["payment_status"]),
                                         (expected, "pending"))
                    after = Order.objects.values().get(pk=self.order.pk)
                    unchanged = set(before) - {"status", "updated_at"}
                    self.assertEqual({key: before[key] for key in unchanged},
                                     {key: after[key] for key in unchanged})
                    self.product.refresh_from_db()
                    self.assertEqual(self.product.stock_qty, stock)
                    application.refresh_from_db()
                    self.assertEqual(application.bank_status, 12)
        self.assertFalse(PaymentTransaction.objects.exists())
        self.assertFalse(OrderReturn.objects.exists())
        self.assertEqual(self.carrier.create_order.call_count, 4)

    def test_completed_existing_shipment_advances_without_another_booking(self):
        application = self.signed_shipment()
        apply_credo_observation(application.pk, 5)
        self.order.refresh_from_db()
        self.assertFalse(can_submit(self.order))
        self.assertEqual(self.sync(5), "synced")
        self.assertEqual((self.order.status, self.order.payment_status), ("processing", "pending"))
        self.assertEqual(self.sync(9, 1), "synced")
        self.assertEqual((self.order.status, self.order.payment_status), ("delivered", "pending"))
        self.carrier.create_order.assert_called_once()
        self.assertFalse(PaymentTransaction.objects.exists())

    def test_same_confirmed_warehouse_observation_can_repair_pre_fix_new_status(self):
        self.signed_shipment()
        self.shipment.carrier_status = 5
        self.shipment.carrier_updated_at = self.clock
        self.shipment.tracking_history = [{"status": 5, "provider_updated_at": self.clock.isoformat(), "result": "review"}]
        self.shipment.save(update_fields=["carrier_status", "carrier_updated_at", "tracking_history"])
        self.assertEqual(self.sync(5), "synced")
        self.assertEqual(self.order.status, "processing")

    def test_unsigned_review_unlinked_and_refunded_credo_cannot_advance(self):
        application = self.signed_shipment()
        for seconds, changes in enumerate((
            {"bank_status": 4}, {"needs_review": True}, {"order_id": None},
        )):
            with self.subTest(changes=changes):
                original = {key: getattr(application, key) for key in changes}
                CredoApplication.objects.filter(pk=application.pk).update(**changes)
                self.assertEqual(self.sync(6, seconds), "review")
                self.assertEqual(self.order.status, "new")
                CredoApplication.objects.filter(pk=application.pk).update(**original)
        for seconds, linked in enumerate((application.checkout_attempt, application.reservation), start=3):
            field = "completed_order" if linked == application.reservation else "order"
            setattr(linked, field, None)
            linked.save(update_fields=[field])
            self.assertEqual(self.sync(6, seconds), "review")
            self.assertEqual(self.order.status, "new")
            setattr(linked, field, self.order)
            linked.save(update_fields=[field])
        for seconds, payment_status in enumerate(("refund_pending", "refunded", "failed", "cancelled"), start=10):
            Order.objects.filter(pk=self.order.pk).update(payment_status=payment_status)
            self.assertEqual(self.sync(6, seconds), "review")
            self.assertEqual(self.order.status, "new")
        self.assertFalse(PaymentTransaction.objects.exists())

    def test_paid_flag_does_not_replace_credo_signature_and_review_checks(self):
        application = self.signed_shipment()
        Order.objects.filter(pk=self.order.pk).update(payment_status="paid")
        CredoApplication.objects.filter(pk=application.pk).update(bank_status=4)
        self.assertEqual(self.sync(5), "review")
        self.assertEqual(self.order.status, "new")
        CredoApplication.objects.filter(pk=application.pk).update(bank_status=12, needs_review=True)
        self.assertEqual(self.sync(5, 1), "review")
        self.assertEqual(self.order.status, "new")
        CredoApplication.objects.filter(pk=application.pk).update(needs_review=False)
        self.assertEqual(self.sync(5, 2), "synced")
        self.assertEqual((self.order.status, self.order.payment_status), ("processing", "paid"))

    def test_cancelled_returning_and_restocked_credo_orders_stay_blocked(self):
        self.signed_shipment()
        for seconds, changes in enumerate(({"status": "cancelled"}, {"stock_restored_at": timezone.now()})):
            original = {key: getattr(self.order, key) for key in changes}
            Order.objects.filter(pk=self.order.pk).update(**changes)
            self.assertEqual(self.sync(6, seconds), "review")
            self.assertEqual(self.order.status, changes.get("status", "new"))
            Order.objects.filter(pk=self.order.pk).update(**original)
            self.order.refresh_from_db()
        OrderReturn.objects.create(order=self.order, disposition="not_purchased", receipt_status="not_required")
        self.assertEqual(self.sync(9, 10), "review")
        self.assertEqual((self.order.status, self.order.payment_status), ("new", "pending"))
