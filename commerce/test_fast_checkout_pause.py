from datetime import datetime
from unittest.mock import Mock, patch
from uuid import uuid4

from django.db import transaction
from django.test import override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from .delivery_quote_data import DeliveryQuoteError, delivery_order_fields
from .legal import TermsAcceptanceSnapshot
from .models import BuyNowSession, Cart, CartItem, CheckoutAttempt, CredoApplication, Order, PaymentTransaction, StockReservation
from .test_card_payment_flow import BOG_TEST_SETTINGS
from .test_wingo_checkout import WingoQuoteAPITests
from .wingo_quotes import build_delivery_quote, validate_delivery_quote
from .wingo_locations import resolve_delivery_location
from .wingo_services import FAST_PAUSED_MESSAGE, TBILISI, service_policy


@override_settings(WINGO_FAST_CHECKOUT_ENABLED=False, **BOG_TEST_SETTINGS,
                   CREDO_PAYMENTS_ENABLED=True, CREDO_STATUS_CHECK_ENABLED=True,
                   CREDO_TEST_MODE=True, CREDO_REDIRECT_ORIGIN="https://ganvadeba.credo.ge")
class FastCheckoutPauseTests(WingoQuoteAPITests):
    def test_pause_has_no_automatic_expiry_and_standard_keeps_its_calendar(self):
        for date in ("2026-12-02", "2026-12-04", "2027-02-01"):
            now = datetime.fromisoformat(date).replace(hour=10, tzinfo=TBILISI)
            policy = service_policy("tbilisi", "fast", now=now)
            self.assertFalse(policy["available"])
            self.assertEqual(policy["unavailable_reason"], FAST_PAUSED_MESSAGE)
            self.assertEqual(policy["unavailable_code"], "delivery_service_paused")
            self.assertIsNone(policy["estimated_delivery_date"])
            self.assertIsNone(policy["booking_deadline_at"])
            self.assertTrue(service_policy("tbilisi", "standard", now=now)["available"])
            with self.settings(WINGO_FAST_CHECKOUT_ENABLED=True):
                self.assertTrue(service_policy("tbilisi", "fast", now=now)["available"])

    def test_standard_quote_exposes_disabled_fast_and_frozen_fast_values_still_decode(self):
        location = resolve_delivery_location(self.mapping.region_id, self.mapping.pk)
        session = BuyNowSession.objects.create(user=self.user, product=self.product, quantity=1)
        for source in ("cart", "buy_now"):
            with self.subTest(source=source):
                quote = build_delivery_quote(source=source, items=[session], region=location, city=location)
                fast = next(option for option in quote["options"] if option["service_slug"] == "fast")
                self.assertFalse(fast["available"])
                self.assertEqual(fast["unavailable_reason"], FAST_PAUSED_MESSAGE)
                self.assertEqual(quote["customer_delivery_price"], "46.00")
                with self.settings(WINGO_FAST_CHECKOUT_ENABLED=True):
                    fast_quote = build_delivery_quote(source=source, items=[session], region=location,
                                                     city=location, service_slug="fast")
                frozen = delivery_order_fields(fast_quote)
                self.assertEqual(frozen["delivery_service_slug"], "fast")
                self.assertEqual(str(frozen["delivery_price"]), "83.00")
                with self.assertRaises(DeliveryQuoteError) as blocked:
                    validate_delivery_quote(quote_token=fast_quote["quote_token"], source=source,
                                            items=[session], region=location, city=location, service_slug="fast")
                self.assertEqual(blocked.exception.code, "delivery_service_paused")

    def test_stale_fast_quote_cannot_start_card_or_either_credo_offer_for_any_owner_or_source(self):
        bank = Mock(merchant_id="999999999999")
        terms = TermsAcceptanceSnapshot(timezone.now(), "test-version", "a" * 64,
                                        {"title": "Test terms"}, "https://shop.example/terms", None, "test")
        models = (Order, PaymentTransaction, CredoApplication, StockReservation, CheckoutAttempt)
        with patch("commerce.card_payments.BogPaymentsClient.from_settings", return_value=bank), \
             patch("commerce.credo_submission.configured_credo_client", return_value=bank), \
             patch("commerce.views.validate_recaptcha", return_value=True), \
             patch("commerce.credo_views.validate_recaptcha", return_value=True), \
             patch("commerce.views.build_terms_acceptance_snapshot", return_value=terms), \
             patch("commerce.credo_views.build_terms_acceptance_snapshot", return_value=terms):
            for source in ("cart", "buy_now"):
                for account in (False, True):
                    for method in ("card", "dayavi", "installment"):
                        with self.subTest(source=source, account=account, method=method), transaction.atomic():
                            api = APIClient()
                            token = uuid4()
                            if account:
                                api.force_authenticate(self.user)
                            owner = {"user": self.user} if account else {"guest_token": token}
                            if source == "cart":
                                cart = Cart.objects.create(**owner)
                                CartItem.objects.create(cart=cart, product=self.product, quantity=1,
                                                        unit_price_snapshot=self.product.price)
                            else:
                                BuyNowSession.objects.create(**owner, product=self.product, quantity=1,
                                                             unit_price_snapshot=self.product.price)
                            api.cookies[f'{source}_token'] = str(token)
                            with self.settings(WINGO_FAST_CHECKOUT_ENABLED=True):
                                quote = api.post(reverse("commerce-delivery-quote"), {
                                    **self.payload(source), "delivery_service_slug": "fast"}, format="json")
                            self.assertEqual(quote.status_code, 200, quote.data)
                            denied = api.post(reverse("commerce-delivery-quote"), {
                                **self.payload(source), "delivery_service_slug": "fast"}, format="json")
                            self.assertEqual(denied.status_code, 400, denied.data)
                            payload = {
                                "first_name": "ტესტი", "last_name": "მყიდველი", "personal_number": "00000000001",
                                "phone": "+995 555 12 34 56", "email": "", "address_line": "სატესტო ქუჩა 1",
                                "city": "თბილისი", "delivery_region_id": self.mapping.region_id,
                                "delivery_city_id": self.mapping.pk, "delivery_service_slug": "fast",
                                "delivery_quote_token": quote.data["quote_token"], "terms_accepted": True,
                                "payment_method": "card" if method == "card" else "credo",
                                "requested_offer": method, "recaptcha_token": "mock-captcha",
                            }
                            before = [model.objects.count() for model in models]
                            suffix = "card-payment-start" if method == "card" else "credo-start"
                            response = api.post(reverse(f'commerce-{source.replace("_", "-")}-{suffix}'), payload,
                                                format="json", HTTP_IDEMPOTENCY_KEY=str(uuid4()))
                            self.assertEqual(response.status_code, 400, response.data)
                            self.assertEqual(str(response.data["code"]), "delivery_service_paused")
                            self.assertEqual(before, [model.objects.count() for model in models])
                            bank.create_order.assert_not_called()
                            transaction.set_rollback(True)
