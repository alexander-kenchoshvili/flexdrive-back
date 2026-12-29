import io
import uuid
from datetime import timedelta
from unittest.mock import Mock, patch

from django.core.management import call_command, CommandError
from django.test import override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from .credo_admin import credo_bank_state, credo_next_action
from .credo_checkout import apply_credo_observation
from .credo_guards import unresolved_credo_applications
from .credo_monitoring import NO_DATA_ISSUE, credo_monitoring_paused
from .credo_payments import CredoResponseError, CredoStatusResult
from .credo_reconciliation import due_credo_applications, reconcile_credo_application
from .credo_status import CredoStatus
from .models import CredoApplication, Order, PaymentTransaction
from .services import CART_TOKEN_COOKIE_NAME
from .test_credo_checkout import CredoCheckoutFixture


@override_settings(CREDO_STATUS_CHECK_ENABLED=True, CREDO_REDIRECT_ORIGIN="https://bank.example")
class CredoNoDataTests(CredoCheckoutFixture):
    def setUp(self):
        super().setUp()
        self.application = self.prepare().application
        CredoApplication.objects.filter(pk=self.application.pk).update(
            submission_state="submitted", redirect_url="https://bank.example/installment/existing",
            created_at=timezone.now()-timedelta(minutes=5),
        )
        self.application.refresh_from_db()
        self.bank = Mock(merchant_id=self.application.merchant_id)
        self.bank.get_status.side_effect = CredoResponseError(code=NO_DATA_ISSUE, status_code=404)
        self.client = APIClient()
        self.client.cookies[CART_TOKEN_COOKIE_NAME] = str(self.cart.guest_token)
        self.url = reverse("commerce-credo-application-refresh", kwargs={"public_token": self.application.public_token})
        self.local_url = reverse("commerce-credo-application-status", kwargs={"public_token": self.application.public_token})
        patch("commerce.credo_views.configured_credo_client", return_value=self.bank).start()

    def timing(self):
        return {"created_before": timezone.now()+timedelta(seconds=1),
                "attempted_before": timezone.now()+timedelta(seconds=1)}

    def read(self, **kwargs):
        return reconcile_credo_application(self.application.pk, client=self.bank, **self.timing(), **kwargs)

    def age(self, minutes=31):
        CredoApplication.objects.filter(pk=self.application.pk).update(
            created_at=timezone.now()-timedelta(minutes=minutes),
            bank_check_attempted_at=timezone.now()-timedelta(minutes=1),
        )

    def test_no_data_waits_without_bank_confirmation_order_or_stock_release(self):
        self.assertEqual(self.read(), "not_found")
        self.application.refresh_from_db()
        self.assertFalse(credo_monitoring_paused(self.application))
        self.assertIsNone(self.application.bank_checked_at)
        self.assertIsNone(self.application.bank_status)
        self.assertEqual(self.application.reservation.status, "active")
        self.assertFalse(Order.objects.exists())
        self.assertFalse(PaymentTransaction.objects.exists())
        self.bank.create_order.assert_not_called()
        payload = self.client.get(self.local_url).data
        self.assertEqual(payload["stage"], "not_found")
        self.assertFalse(payload["automatic_check_paused"])
        self.assertFalse(payload["can_restart_checkout"])
        self.assertIsNotNone(payload["redirect_url"])

    def test_pause_at_exact_thirty_minutes_is_local_and_respects_known_states(self):
        self.read()
        boundary = self.application.created_at+timedelta(minutes=30)
        self.application.refresh_from_db()
        self.assertFalse(credo_monitoring_paused(self.application, now=boundary-timedelta(microseconds=1)))
        self.assertTrue(credo_monitoring_paused(self.application, now=boundary))
        self.age()
        self.assertFalse(due_credo_applications(**self.timing()).exists())
        self.assertTrue(due_credo_applications(**self.timing(), include_paused=True).exists())
        self.assertEqual(self.read(), "skipped")
        self.assertEqual(self.bank.get_status.call_count, 1)
        self.assertTrue(unresolved_credo_applications().filter(pk=self.application.pk).exists())
        payload = self.client.get(self.local_url).data
        self.assertTrue(payload["automatic_check_paused"])
        self.assertFalse(payload["can_restart_checkout"])
        self.application.refresh_from_db()
        self.assertIn("შეჩერებულია", credo_bank_state(self.application))
        self.assertIn("გაუქმება არ დასტურდება", credo_next_action(self.application))

    def test_old_legacy_http_error_gets_one_classified_read_before_pause(self):
        self.age()
        CredoApplication.objects.filter(pk=self.application.pk).update(last_issue="credo_http_error")
        self.assertTrue(due_credo_applications(**self.timing()).exists())
        self.assertEqual(self.read(), "paused")
        self.assertFalse(due_credo_applications(**self.timing()).exists())

    def test_real_http_404_or_transport_failures_are_not_silenced_or_paused(self):
        self.age()
        self.bank.get_status.side_effect = CredoResponseError(code="credo_http_error", status_code=404)
        self.assertEqual(self.client.post(self.url).status_code, 503)
        self.application.refresh_from_db()
        self.assertFalse(credo_monitoring_paused(self.application))
        self.age()
        self.assertTrue(due_credo_applications(**self.timing()).exists())

    def test_previously_observed_application_never_enters_no_data_pause(self):
        self.age()
        for status in (CredoStatus.DRAFT, CredoStatus.NEEDS_IDENTIFICATION, CredoStatus.PROCESSING,
                       CredoStatus.APPROVED, CredoStatus.AWAITING_SIGNATURE):
            apply_credo_observation(self.application.pk, status)
            self.assertEqual(self.read(), "failed")
            self.application.refresh_from_db()
            self.assertFalse(credo_monitoring_paused(self.application))
            self.assertTrue(due_credo_applications(**self.timing()).exists())

    def test_ambiguous_create_and_review_cases_retain_failure_alerts(self):
        self.age()
        for updates in ({"submission_state": "unknown"},
                        {"submission_state": "submitted", "needs_review": True, "last_issue": "credo_stock_unavailable"}):
            CredoApplication.objects.filter(pk=self.application.pk).update(**updates)
            self.assertEqual(self.read(), "failed")
            self.application.refresh_from_db()
            self.assertFalse(credo_monitoring_paused(self.application))
        self.assertEqual(self.application.last_issue, "credo_stock_unavailable")

    def test_unconfirmed_no_data_alerts_once_then_reminds_and_checks_daily(self):
        self.age()
        CredoApplication.objects.filter(pk=self.application.pk).update(submission_state="unknown", redirect_url="")
        start = timezone.now()
        with patch("commerce.management.commands.reconcile_credo_applications.CredoPaymentsClient", return_value=self.bank):
            for minutes, expected in ((0, "alert"), (15, "repeated=1"), (1440, "alert"),
                                      (1455, "No eligible"), (2880, "repeated=1")):
                with patch("django.utils.timezone.now", return_value=start + timedelta(minutes=minutes)):
                    output = io.StringIO()
                    def check():
                        call_command("reconcile_credo_applications", min_age_seconds=1, retry_seconds=30, stdout=output)
                    if expected == "alert":
                        with self.assertRaisesMessage(CommandError, "Credo applications need attention"):
                            check()
                    else:
                        check()
                        self.assertIn(expected, output.getvalue())
        self.application.refresh_from_db()
        self.assertEqual(self.application.submission_state, "unknown")
        self.assertIsNone(self.application.order_id)
        self.assertEqual(self.bank.get_status.call_count, 4)
        self.bank.create_order.assert_not_called()

    def test_no_data_reuses_outage_window_but_keeps_review_and_observed_alerts(self):
        rows = CredoApplication.objects.filter(pk=self.application.pk)
        rows.update(submission_state="submitting", status_alert_started_at=timezone.now(), last_issue="credo_http_error")
        self.assertEqual(self.read(scheduled=True), "repeated")
        rows.update(needs_review=True)
        self.assertEqual(self.read(scheduled=True), "failed")
        rows.update(needs_review=False, bank_checked_at=timezone.now())
        self.assertEqual(self.read(scheduled=True), "failed")

    def test_stale_no_data_cannot_replace_concurrent_signature(self):
        self.age()
        def late_no_data(**kwargs):
            apply_credo_observation(self.application.pk, CredoStatus.SIGNED)
            raise CredoResponseError(code=NO_DATA_ISSUE, status_code=404)
        self.bank.get_status.side_effect = late_no_data
        self.read()
        self.application.refresh_from_db()
        self.assertEqual(self.application.bank_status, CredoStatus.SIGNED)
        self.assertEqual(self.application.last_issue, "")
        self.assertFalse(credo_monitoring_paused(self.application))
        self.assertEqual(Order.objects.count(), 1)

    def test_automatic_paused_refresh_stays_local_but_manual_read_can_find_signature(self):
        self.age()
        self.assertEqual(self.client.post(self.url).status_code, 200)
        self.bank.get_status.assert_called_once()
        self.assertTrue(self.client.get(self.local_url).data["automatic_check_paused"])
        self.age()
        self.assertEqual(self.client.post(self.url).status_code, 200)
        self.assertEqual(self.bank.get_status.call_count, 1)
        self.bank.get_status.side_effect = None
        self.bank.get_status.return_value = CredoStatusResult(CredoStatus.SIGNED)
        response = self.client.post(self.url, {"manual": True}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["ready_to_ship"])
        self.assertFalse(response.data["automatic_check_paused"])
        self.assertEqual(self.bank.get_status.call_count, 2)
        self.assertEqual(Order.objects.count(), 1)
        self.bank.create_order.assert_not_called()

    def test_manual_pause_override_keeps_access_csrf_and_shared_cooldown(self):
        self.age()
        self.client.post(self.url)
        self.client.post(self.url, {"manual": True}, format="json")
        self.assertEqual(self.bank.get_status.call_count, 1)
        self.age()
        outsider = APIClient()
        outsider.cookies[CART_TOKEN_COOKIE_NAME] = str(uuid.uuid4())
        self.assertEqual(outsider.post(self.url, {"manual": True}, format="json").status_code, 404)
        protected = APIClient(enforce_csrf_checks=True)
        protected.cookies[CART_TOKEN_COOKIE_NAME] = str(self.cart.guest_token)
        self.assertEqual(protected.post(self.url, {"manual": True}, format="json").status_code, 403)
        self.assertEqual(self.bank.get_status.call_count, 1)

    def test_combined_job_no_data_does_not_fail_or_skip_bog_and_paused_repeat_makes_no_http(self):
        self.age()
        out = io.StringIO()
        real_command = call_command
        def run(name, **options):
            if name in ("reconcile_bog_payments", "process_outbound_tasks"):
                return
            return real_command(name, **options)
        with patch("commerce.management.commands.reconcile_credo_applications.CredoPaymentsClient", return_value=self.bank), patch(
            "commerce.management.commands.reconcile_payments.call_command", side_effect=run,
        ) as children:
            call_command("reconcile_payments", stdout=out)
            self.assertIn("paused=1", out.getvalue())
            self.assertEqual([child.args[0] for child in children.call_args_list], [
                "reconcile_credo_applications", "reconcile_bog_payments", "process_outbound_tasks",
            ])
            call_command("reconcile_payments", stdout=out)
        self.bank.get_status.assert_called_once()

    def test_normal_http_error_still_fails_credo_job(self):
        self.age()
        self.bank.get_status.side_effect = CredoResponseError(code="credo_http_error", status_code=500)
        with patch("commerce.management.commands.reconcile_credo_applications.CredoPaymentsClient", return_value=self.bank):
            with self.assertRaises(CommandError):
                call_command("reconcile_credo_applications", min_age_seconds=1, retry_seconds=30, stdout=io.StringIO())
