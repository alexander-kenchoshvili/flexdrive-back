from datetime import timedelta
from uuid import uuid4
from unittest.mock import patch

from django.test import override_settings
from django.utils import timezone

from commerce.accounting_reports import ReportPeriod
from commerce.credo_checkout import apply_credo_observation, prepare_buy_now_credo_application
from commerce.models import BuyNowSession, Order
from commerce.services import create_order_from_cart, create_order_from_buy_now_session, build_checkout_owner_fingerprint
from commerce.test_credo_checkout import CredoCheckoutFixture

from .checkout_completion import snapshot_identity
from .checkout_progress import basket_key
from .checkout_report import build_checkout_report
from .models import CheckoutProgress


class CheckoutCompletionTests(CredoCheckoutFixture):
    def observe(self, identity, *, error):
        return CheckoutProgress.objects.create(basket_key=basket_key(identity), event_key=uuid4().hex,
            source=identity[1], items=identity[3], stage="form_invalid" if error else "form_updated", context_id=uuid4(),
            form_snapshot={"values": {"phone": "555123456", "personal_number": "PRIVATE-ID"}},
            form_diagnostics={"origin": "browser", "payment_method": "card", "fields": [{"field": "personal_number", "code": "invalid_format"}]} if error else {})

    def report(self):
        day = timezone.localdate()
        return build_checkout_report(ReportPeriod(day, day), {"q": "", "result": "all", "page": 1, "case_page": 1, "product_id": self.product.pk})

    def test_credo_order_after_trusted_signature_clears_both_sources_without_waiting_for_cash(self):
        for source in ("cart", "buy_now"):
            with self.subTest(source=source):
                if source == "cart":
                    application = self.prepare().application
                else:
                    session = BuyNowSession.objects.create(guest_token=uuid4(), product=self.product, quantity=1, unit_price_snapshot=150)
                    application = prepare_buy_now_credo_application(session=session, user=None, validated_data=self.data,
                        terms_acceptance=self.terms, idempotency_key=uuid4(), requested_offer="dayavi", merchant_id="999999999999", reservation_ttl_seconds=1200).application
                self.observe(snapshot_identity(application.checkout_snapshot), error=True)
                with self.captureOnCommitCallbacks(execute=True):
                    result = apply_credo_observation(application.pk, 12)
                self.assertIsNotNone(result.order_id)
                self.assertEqual(result.order.payment_status, "pending")
                self.assertFalse(CheckoutProgress.objects.exclude(form_snapshot={}).exists())
                report = self.report()
                self.assertTrue(report["detail"]["cases"])
                self.assertTrue(all(case["result"] == "paid_later" and case["form_snapshot"] is None for case in report["detail"]["cases"]))

    def test_unsigned_credo_approval_keeps_support_fields(self):
        application = self.prepare().application
        self.observe(snapshot_identity(application.checkout_snapshot), error=True)
        with self.captureOnCommitCallbacks(execute=True):
            result = apply_credo_observation(application.pk, 10)
        self.assertIsNone(result.order_id)
        self.assertTrue(CheckoutProgress.objects.exclude(form_snapshot={}).exists())

    @override_settings(CASH_ON_DELIVERY_ENABLED=True)
    def test_cod_success_clears_values_and_keeps_only_prior_problem_cases(self):
        for source in ("cart", "buy_now"):
            with self.subTest(source=source):
                if source == "cart":
                    target = self.cart
                else:
                    target = BuyNowSession.objects.create(guest_token=uuid4(), product=self.product, quantity=1, unit_price_snapshot=150)
                identity = (build_checkout_owner_fingerprint(guest_token=target.guest_token), source, target.pk,
                            ((self.product.pk, 1, "150.00"),), "GEL")
                self.observe(identity, error=source == "buy_now")
                with patch("commerce.services.resolve_checkout_delivery", return_value=self.quote), self.captureOnCommitCallbacks(execute=True):
                    options = {"user": None, "validated_data": {**self.data, "payment_method": "cash_on_delivery"}, "terms_acceptance": self.terms}
                    result = create_order_from_cart(cart=target, **options) if source == "cart" else create_order_from_buy_now_session(session=target, **options)
                self.assertEqual(result.order.payment_status, "pending")
                self.assertFalse(CheckoutProgress.objects.exclude(form_snapshot={}).exists())
                report = self.report()
                if source == "cart":
                    self.assertEqual(report["products"], [])
                else:
                    self.assertEqual(report["detail"]["cases"][0]["result"], "paid_later")

    def test_credo_completed_status_without_separate_signature_event_also_erases_fields(self):
        application = self.prepare().application
        self.observe(snapshot_identity(application.checkout_snapshot), error=False)
        with self.captureOnCommitCallbacks(execute=True):
            result = apply_credo_observation(application.pk, 5)
        self.assertIsNotNone(result.order_id)
        self.assertFalse(CheckoutProgress.objects.exclude(form_snapshot={}).exists())
        self.assertEqual(self.report()["products"], [])
