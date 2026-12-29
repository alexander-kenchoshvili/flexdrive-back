import uuid
from datetime import timedelta
from io import StringIO
from unittest.mock import Mock, patch

from django.core import mail
from django.core.management import call_command
from django.db import transaction
from django.test import override_settings
from django.utils import timezone

from common.management.commands.process_outbound_tasks import Command
from common.models import OutboundTask
from .credo_checkout import apply_credo_observation
from .models import BuyNowSession, Order
from .order_notifications import queue_order_notification
from .services import create_order_from_cart, create_order_from_buy_now_session
from .test_credo_checkout import CredoCheckoutFixture


@override_settings(ORDER_NOTIFICATION_EMAIL="owner@example.test", BREVO_API_KEY="",
                   EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
                   META_CAPI_ENABLED=False)
class NotificationTests(CredoCheckoutFixture):
    def setUp(self):
        super().setUp()
        self.start = self.enterContext(patch("commerce.order_notifications._start_delivery"))
        self.enterContext(patch("commerce.services.resolve_checkout_delivery", return_value=self.quote))

    def cash_order(self, buy_now=False):
        options = dict(user=None, validated_data={**self.data, "payment_method": "cash_on_delivery"},
                       terms_acceptance=self.terms)
        if buy_now:
            session = BuyNowSession.objects.create(guest_token=uuid.uuid4(), product=self.product,
                                                  quantity=2, unit_price_snapshot=self.product.price)
            return create_order_from_buy_now_session(session=session, **options).order
        return create_order_from_cart(cart=self.cart, **options).order

    def test_cart_commit_single_delivery_and_private_fields_excluded(self):
        with self.captureOnCommitCallbacks(execute=True):
            order = self.cash_order()
            queue_order_notification(order)
            self.start.assert_not_called()
        task = OutboundTask.objects.get()
        self.start.assert_called_once_with(task.pk)
        Command().process_order_email(task.pk)
        Command().process_order_email(task.pk)
        self.assertEqual(len(mail.outbox), 1)
        message = mail.outbox[0]
        self.assertEqual(message.to, ["owner@example.test"])
        self.assertIn(order.order_number, message.subject)
        for value in ("FD-10-0001", "159.00", "9.00", self.product.name,
                      f"https://api.flexdrive.ge/manager-fd/commerce/order/{order.pk}/change/"):
            self.assertIn(value, message.body)
        for value in (order.email, order.phone, order.personal_number, order.address_line, str(order.public_token)):
            self.assertNotIn(value, message.body)

    def test_no_delivery_after_rollback(self):
        with self.captureOnCommitCallbacks(execute=True), transaction.atomic():
            self.cash_order()
            transaction.set_rollback(True)
        self.assertFalse(OutboundTask.objects.exists())
        self.start.assert_not_called()

    def test_signed_credo_once(self):
        app = self.prepare().application
        apply_credo_observation(app.pk, 11)
        self.assertFalse(OutboundTask.objects.exists())
        apply_credo_observation(app.pk, 12)
        apply_credo_observation(app.pk, 12)
        self.assertEqual(OutboundTask.objects.count(), 1)

    def test_test_credo_never_notifies(self):
        apply_credo_observation(self.prepare(is_test=True).application.pk, 12)
        self.assertFalse(OutboundTask.objects.exists())

    def test_queue_failure_does_not_abort_order(self):
        with patch.object(OutboundTask.objects, "get_or_create", side_effect=RuntimeError):
            order = self.cash_order()
        self.assertTrue(Order.objects.filter(pk=order.pk).exists())

    def test_failed_buy_now_retried_without_meta_or_unrelated_tasks(self):
        self.cash_order(buy_now=True)
        task = OutboundTask.objects.get()
        with patch("commerce.order_notifications.send_transactional_email", side_effect=RuntimeError("SECRET")):
            Command().process_order_email(task.pk)
        task.refresh_from_db()
        self.assertEqual(task.status, "failed")
        self.assertNotIn("SECRET", task.last_error)
        other = OutboundTask.objects.create(task_type="unrelated")
        OutboundTask.objects.filter(pk=task.pk).update(available_at=timezone.now())
        for _ in range(2):
            call_command("process_outbound_tasks", scheduled_only=True, stdout=StringIO())
        task.refresh_from_db()
        other.refresh_from_db()
        self.assertEqual(other.attempts, 0)
        self.assertEqual(task.status, "completed")
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("2 × 150.00", mail.outbox[0].body)

    @override_settings(BREVO_API_KEY="fake", EMAIL_DELIVERY_RETRY_DELAY_SECONDS=0, EMAIL_DELIVERY_MAX_ATTEMPTS=2)
    def test_brevo_reuses_delivery_key_on_retry(self):
        self.cash_order()
        task = OutboundTask.objects.get()
        duplicate = Mock(status_code=400)
        duplicate.json.return_value = {"code": "duplicate_parameter", "message": "duplicate idempotency key"}
        with patch("accounts.email_delivery.requests.post", side_effect=[Mock(status_code=503), duplicate]) as post:
            Command().process_order_email(task.pk)
        task.refresh_from_db()
        self.assertEqual(task.status, "completed")
        self.assertEqual(post.call_count, 2)
        for call in post.call_args_list:
            self.assertEqual(call.kwargs["json"]["headers"]["idempotencyKey"], task.payload["delivery_key"])
