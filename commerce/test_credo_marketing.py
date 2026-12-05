from datetime import timedelta
from io import StringIO
from unittest.mock import Mock, patch
from uuid import uuid4

import requests
from django.core.management import call_command
from django.db import transaction
from django.test import override_settings
from django.utils import timezone

from common.models import OutboundTask
from common.management.commands.process_outbound_tasks import Command
from .credo_checkout import apply_credo_observation, prepare_buy_now_credo_application
from .credo_finance import is_credo_marketing_purchase_eligible, is_credo_purchase_eligible
from .credo_payments import CredoStatus, CredoStatusResult
from .credo_reconciliation import reconcile_credo_application
from .models import BuyNowSession, Cart, CartItem, CredoApplication, Order, OrderReturn, PaymentTransaction
from .serializers import PublicOrderSummarySerializer
from .test_credo_checkout import CredoCheckoutFixture


@override_settings(
    META_CAPI_ENABLED=True, META_PIXEL_ID="test-pixel", META_CAPI_ACCESS_TOKEN="fake-test-token",
    META_CAPI_TEST_EVENT_CODE="", FRONTEND_BASE_URL="https://flexdrive.ge",
    STORAGES={"default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
              "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}},
)
class CredoMarketingTests(CredoCheckoutFixture):
    def setUp(self):
        super().setUp()
        # Exercise actual CAPI payload creation, stopping at the HTTP boundary.
        self.post = patch("commerce.meta_conversions.requests.post", return_value=Mock()).start()
        self.context = {"fbp": "fb.1.1700000000000.12345", "fbc": "fb.1.1700000000000.Original_Click"}

    def prepare_case(self, source="cart", offer="dayavi", **changes):
        options = dict(user=None, validated_data=self.data, terms_acceptance=self.terms,
            idempotency_key=uuid4(), requested_offer=offer, merchant_id="999999999999",
            reservation_ttl_seconds=1200, marketing_consent=True, marketing_context=self.context)
        options.update(changes)
        if source == "cart":
            cart = Cart.objects.create(guest_token=uuid4())
            CartItem.objects.create(cart=cart, product=self.product, quantity=1, unit_price_snapshot="150.00")
            return self.prepare(cart=cart, **options).application
        session = BuyNowSession.objects.create(guest_token=uuid4(), product=self.product,
            quantity=1, unit_price_snapshot="150.00")
        return prepare_buy_now_credo_application(session=session, **options).application

    def observe(self, application, status=12):
        with self.captureOnCommitCallbacks(execute=True):
            return apply_credo_observation(application.pk, status)

    def retry(self):
        OutboundTask.objects.update(available_at=timezone.now() - timedelta(seconds=1))
        call_command("process_outbound_tasks", credo_only=True, stdout=StringIO())

    def test_both_offers_and_sources_send_after_signature_without_cash_or_browser_return(self):
        for source in ("cart", "buy_now"):
            for offer in ("dayavi", "installment"):
                with self.subTest(source=source, offer=offer):
                    application = self.prepare_case(source, offer)
                    self.post.reset_mock()
                    with self.captureOnCommitCallbacks(execute=True):
                        application = apply_credo_observation(application.pk, 12)
                        self.post.assert_not_called()
                        self.assertTrue(OutboundTask.objects.filter(
                            unique_key=f"credo-purchase:{application.order_id}").exists())
                    self.post.assert_called_once()
                    event = self.post.call_args.kwargs["json"]["data"][0]
                    self.assertEqual(event["event_id"], f"purchase-{application.order.order_number}")
                    self.assertEqual(event["event_time"], int(application.order.created_at.timestamp()))
                    self.assertEqual(event["custom_data"]["value"], 159.0)
                    self.assertEqual(event["custom_data"]["currency"], "GEL")
                    self.assertEqual(event["custom_data"]["content_ids"], ["FD-10-0001"])
                    self.assertEqual(event["user_data"]["fbp"], self.context["fbp"])
                    self.assertEqual(event["user_data"]["fbc"], self.context["fbc"])
                    self.assertTrue(PublicOrderSummarySerializer(application.order).data["purchase_eligible"])
                    self.assertFalse(is_credo_purchase_eligible(application.order))
                    self.assertEqual(application.order.payment_status, "pending")
                    self.assertIsNone(application.funding_completed_at)
        self.assertFalse(PaymentTransaction.objects.exists())

    def test_signature_and_funding_replays_never_create_another_event(self):
        application = self.observe(self.prepare_case())
        self.observe(application, 12)
        self.observe(application, 5)
        self.observe(application, 5)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(OutboundTask.objects.count(), 1)
        self.post.assert_called_once()

    def test_direct_trusted_completed_status_also_works(self):
        application = self.observe(self.prepare_case(), 5)
        self.assertTrue(is_credo_purchase_eligible(application.order))
        self.assertTrue(is_credo_marketing_purchase_eligible(application.order))
        self.post.assert_called_once()

    def test_unsigned_approved_or_pending_application_is_not_a_purchase(self):
        application = self.prepare_case()
        for status in (CredoStatus.PROCESSING, CredoStatus.APPROVED, CredoStatus.AWAITING_SIGNATURE):
            application = self.observe(application, status)
            self.assertIsNone(application.order_id)
        self.assertFalse(OutboundTask.objects.exists())
        self.post.assert_not_called()

    def test_consent_denied_or_test_mode_never_queues_or_sends(self):
        for changes in ({"marketing_consent": False}, {"is_test": True}):
            with self.subTest(changes=changes):
                application = self.observe(self.prepare_case(**changes))
                self.assertFalse(application.order.marketing_consent)
                if changes.get("is_test"):
                    self.assertFalse(PublicOrderSummarySerializer(application.order).data["purchase_eligible"])
        self.assertFalse(OutboundTask.objects.exists())
        self.post.assert_not_called()

    def test_stock_review_does_not_emit(self):
        application = self.prepare_case()
        self.product.__class__.objects.filter(pk=self.product.pk).update(stock_qty=0)
        result = self.observe(application)
        self.assertTrue(result.needs_review)
        self.assertIsNone(result.order_id)
        self.assertFalse(OutboundTask.objects.exists())
        self.post.assert_not_called()

    def test_rejected_and_cancelled_applications_without_orders_do_not_emit(self):
        for status in (CredoStatus.REJECTED, CredoStatus.CANCELLED):
            application = self.observe(self.prepare_case(), status)
            self.assertIsNone(application.order_id)
        self.assertFalse(OutboundTask.objects.exists())
        self.post.assert_not_called()

    def test_failed_send_retries_with_original_event_id_time_and_no_new_order(self):
        self.post.side_effect = requests.RequestException("simulated temporary failure")
        application = self.observe(self.prepare_case())
        task = OutboundTask.objects.get()
        self.assertEqual((task.status, task.attempts), ("failed", 1))
        original = self.post.call_args.kwargs["json"]["data"][0]
        self.post.side_effect = None
        with patch("commerce.meta_conversions.time.time", return_value=2000000000):
            self.retry()
        resent = self.post.call_args.kwargs["json"]["data"][0]
        self.assertEqual(resent, original)
        task.refresh_from_db()
        self.assertEqual((task.status, task.attempts), ("completed", 2))
        self.assertEqual(Order.objects.count(), 1)
        self.observe(application, 5)
        self.assertEqual(self.post.call_count, 2)

    def test_deferred_send_rechecks_consent_review_cancellation_restock_and_returns(self):
        for change in ("consent", "review", "cancelled", "restocked", "return"):
            with self.subTest(change=change):
                self.post.side_effect = requests.RequestException("temporary failure")
                application = self.observe(self.prepare_case())
                self.post.reset_mock()
                self.post.side_effect = None
                if change == "consent":
                    Order.objects.filter(pk=application.order_id).update(marketing_consent=False)
                elif change == "review":
                    CredoApplication.objects.filter(pk=application.pk).update(needs_review=True)
                elif change == "cancelled":
                    Order.objects.filter(pk=application.order_id).update(status="cancelled")
                elif change == "restocked":
                    Order.objects.filter(pk=application.order_id).update(stock_restored_at=timezone.now())
                else:
                    OrderReturn.objects.create(order=application.order, disposition="from_customer")
                self.retry()
                self.post.assert_not_called()

    def test_paid_flag_alone_or_broken_links_cannot_authorize_marketing(self):
        application = self.observe(self.prepare_case())
        for change in ({"bank_status": 10}, {"bank_checked_at": None}, {"signed_at": None},
                       {"is_test": True}, {"needs_review": True}):
            with self.subTest(change=change), transaction.atomic():
                CredoApplication.objects.filter(pk=application.pk).update(**change)
                self.assertFalse(is_credo_marketing_purchase_eligible(application.order))
                transaction.set_rollback(True)
        with transaction.atomic():
            application.checkout_attempt.__class__.objects.filter(pk=application.checkout_attempt_id).update(order=None)
            self.assertFalse(is_credo_marketing_purchase_eligible(application.order))
            transaction.set_rollback(True)

    def test_order_rollback_rolls_back_marker_task_and_callback(self):
        application = self.prepare_case()
        with self.captureOnCommitCallbacks(execute=True):
            with self.assertRaisesRegex(RuntimeError, "rollback"), transaction.atomic():
                apply_credo_observation(application.pk, 12)
                raise RuntimeError("rollback")
        self.assertFalse(Order.objects.exists())
        self.assertFalse(OutboundTask.objects.exists())
        application.refresh_from_db()
        self.assertIsNone(application.purchase_queued_at)
        self.post.assert_not_called()

    def test_outbox_write_failure_does_not_roll_back_customer_order(self):
        application = self.prepare_case()
        with patch("common.models.OutboundTask.objects.get_or_create", side_effect=RuntimeError("outbox unavailable")):
            application = self.observe(application)
        self.assertIsNotNone(application.order_id)
        application.refresh_from_db()
        self.assertIsNone(application.purchase_queued_at)
        self.assertFalse(OutboundTask.objects.exists())
        self.post.assert_not_called()
        # A subsequent trusted observation can recover a queue failure.
        self.observe(application, 12)
        self.post.assert_called_once()

    def test_callback_failure_keeps_durable_work_and_stale_processing_can_recover(self):
        with patch.object(Command, "process_credo_purchase", side_effect=RuntimeError("worker unavailable")):
            self.observe(self.prepare_case())
        task = OutboundTask.objects.get()
        self.assertEqual(task.status, "pending")
        self.post.assert_not_called()
        OutboundTask.objects.filter(pk=task.pk).update(status="processing", updated_at=timezone.now())
        self.retry()
        self.post.assert_not_called()
        OutboundTask.objects.filter(pk=task.pk).update(updated_at=timezone.now()-timedelta(minutes=11))
        self.retry()
        self.post.assert_called_once()
        task.refresh_from_db()
        self.assertEqual(task.status, "completed")

    def test_existing_queued_marker_is_not_backfilled_or_resent(self):
        application = self.observe(self.prepare_case(marketing_consent=False))
        Order.objects.filter(pk=application.order_id).update(marketing_consent=True)
        CredoApplication.objects.filter(pk=application.pk).update(purchase_queued_at=timezone.now())
        self.observe(application, 5)
        self.assertFalse(OutboundTask.objects.exists())
        self.post.assert_not_called()

    def test_background_bank_check_can_send_without_customer_returning(self):
        application = self.prepare_case()
        application.submission_state = "submitted"
        application.save(update_fields=["submission_state"])
        client = Mock(merchant_id=application.merchant_id)
        client.get_status.return_value = CredoStatusResult(CredoStatus.SIGNED)
        with self.captureOnCommitCallbacks(execute=True):
            result = reconcile_credo_application(application.pk, client=client,
                created_before=timezone.now()+timedelta(seconds=1),
                attempted_before=timezone.now()+timedelta(seconds=1))
        self.assertEqual(result, "ready")
        self.post.assert_called_once()
        client.get_status.assert_called_once()

    def test_credo_retry_job_leaves_unrelated_outbound_work_untouched(self):
        unrelated = OutboundTask.objects.create(task_type="meta_purchase", payload={"order_id": -1},
            unique_key="other-purchase:test")
        self.retry()
        unrelated.refresh_from_db()
        self.assertEqual((unrelated.status, unrelated.attempts), ("pending", 0))
        self.post.assert_not_called()

    def test_disabled_capi_does_not_consume_pending_retry_attempts(self):
        with patch.object(Command, "process_credo_purchase"):
            self.observe(self.prepare_case())
        task = OutboundTask.objects.get()
        with override_settings(META_CAPI_ENABLED=False):
            self.retry()
        task.refresh_from_db()
        self.assertEqual((task.status, task.attempts), ("pending", 0))
        self.post.assert_not_called()
        self.retry()
        self.post.assert_called_once()
