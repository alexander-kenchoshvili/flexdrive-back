from io import StringIO
from types import SimpleNamespace
from unittest.mock import Mock, patch
from uuid import uuid4

from django.core.cache import cache
from django.core.management import call_command, CommandError
from django.http import HttpResponse
from django.test import RequestFactory, SimpleTestCase, override_settings
import requests
import sentry_sdk
from sentry_sdk import get_current_scope

from commerce.credo_payments import CredoPaymentError, CredoPaymentsClient
from config import sentry_monitoring as monitor


@override_settings(CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache",
                                       "LOCATION": "sentry-test"}})
class MonitoringTests(SimpleTestCase):
    def setUp(self):
        cache.clear()
        self.events = []
        self.enterContext(patch.object(monitor, "is_initialized", return_value=True))
        self.enterContext(patch.object(monitor, "capture_exception", side_effect=self.record))

    def record(self, error):
        event = {
            "tags": {**get_current_scope()._tags, "untrusted": "SECRET"},
            "request": {"url": "SECRET"}, "user": {"email": "SECRET"},
            "exception": {"values": [{"type": type(error).__name__, "value": "SECRET",
                "stacktrace": {"frames": [{"filename": "/SECRET/client.py", "lineno": 9,
                                           "vars": {"token": "SECRET"}, "context_line": "SECRET"}]}}]},
        }
        self.events.append(monitor._error_only(event, {"exc_info": (type(error), error, None)}))

    def test_status_dedup_and_safe_context(self):
        for status in (403, 403, 500):
            error = CredoPaymentError(code="credo_http_error", status_code=status)
            monitor.report_failure(error, "credo_status")
        self.assertEqual([e["tags"]["http_status"] for e in self.events], ["403", "500"])
        self.assertNotIn("SECRET", str(self.events))
        first = self.events[0]
        self.assertEqual(first["tags"]["upstream_method"], "GET")
        self.assertEqual(first["tags"]["service"], "credo")
        item = first["exception"]["values"][0]
        self.assertIn("HTTP 403", item["value"])
        self.assertEqual(item["stacktrace"]["frames"], [{"filename": "client.py", "lineno": 9}])

    def test_request_scope_and_product_correlation(self):
        def view(request):
            middleware.process_view(request, None, (), {})
            self.record(TypeError("SECRET"))
            return HttpResponse()
        middleware = monitor.ProductRequestDiagnostics(view)
        request_id = str(uuid4())
        request = RequestFactory().get("/api/catalog/products/SECRET-fd-01-0001/", HTTP_X_FLEXDRIVE_REQUEST_ID=request_id)
        request.resolver_match = SimpleNamespace(url_name="catalog-product-detail")
        middleware(request)
        self.assertEqual(self.events[0]["tags"]["product_request_id"], request_id)
        self.assertEqual(self.events[0]["tags"]["product_sku"], "FD-01-0001")
        request = RequestFactory().post("/SECRET/")
        request.resolver_match = SimpleNamespace(url_name="commerce-credo-application-refresh")
        middleware(request)
        self.assertEqual(self.events[1]["tags"], {"request_method": "POST", "service": "credo",
                                                  "api": "commerce-credo-application-refresh"})
        self.assertNotIn("SECRET", str(self.events))
        self.assertIsNone(monitor._error_only({"message": "SECRET"}, {}))

    @override_settings(CREDO_STATUS_CHECK_ENABLED=True)
    def test_unexpected_job_failure_preserves_exit_and_other_checks(self):
        with patch("commerce.management.commands.reconcile_payments.call_command",
                   side_effect=[RuntimeError("SECRET"), CommandError("SECRET"), None]) as run:
            with self.assertRaises(CommandError):
                call_command("reconcile_payments", stdout=StringIO(), stderr=StringIO())
        self.assertEqual(run.call_count, 3)
        self.assertEqual(len(self.events), 1)
        self.assertEqual(self.events[0]["tags"]["operation"], "reconcile_credo")
        self.assertNotIn("SECRET", str(self.events))

    def test_monitoring_failure_is_nonfatal(self):
        with patch.object(monitor.cache, "add", side_effect=RuntimeError), patch.object(
            monitor, "capture_exception", side_effect=RuntimeError
        ) as send, self.assertLogs(monitor.logger, level="WARNING"):
            monitor.report_failure(RuntimeError(), "reconcile_bog")
        send.assert_called_once()


@override_settings(CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache",
                                       "LOCATION": "sentry-envelope-test"}})
class EnvelopeTests(SimpleTestCase):
    def setUp(self):
        cache.clear()
        self.events = []
        events = self.events

        class LocalTransport(sentry_sdk.Transport):
            def capture_envelope(self, envelope):
                events.append(envelope.get_event())

        with patch.object(monitor, "init") as setup, patch.object(
            monitor, "getenv", return_value="https://test@example.invalid/1",
        ):
            monitor.initialize_sentry()
        options = dict(setup.call_args.kwargs)
        options.update(default_integrations=False, integrations=[], transport=LocalTransport)
        client = sentry_sdk.Client(**options)
        self.addCleanup(client.close)
        self.enterContext(sentry_sdk.new_scope()).set_client(client)

    def test_credo_cloudflare_diagnostics_at_sdk_transport(self):
        http = Mock()
        http.request.return_value = SimpleNamespace(
            status_code=403, headers={"CF-Ray": "1234567890abcdef-TBS", "cf-mitigated": "challenge"},
            content=b"PRIVATE_PAYLOAD",
        )
        bank = CredoPaymentsClient(
            merchant_id="999999999999", secret_key="PRIVATE_KEY",
            order_url="https://bank.example/widget_api/order.php", status_url="https://bank.example/widget/api.php",
            redirect_origin="https://bank.example", http_client=http,
        )
        for _ in range(2):
            try:
                bank.get_status(order_code="ORDER_001")
            except CredoPaymentError as exc:
                monitor.report_failure(exc, "credo_status", record_id=82)
        self.assertEqual(http.request.call_count, 2)
        self.assertEqual(len(self.events), 1)
        event = self.events[0]
        self.assertEqual(event["tags"]["record_id"], "82")
        self.assertEqual(event["tags"]["http_status"], "403")
        provider = event["contexts"]["provider"]
        self.assertEqual(provider["cf_ray"], "1234567890abcdef-TBS")
        self.assertEqual(provider["response_kind"], "cloudflare_challenge")
        steps = event["breadcrumbs"]["values"]
        self.assertEqual([step["message"] for step in steps], ["send", "response"])
        self.assertEqual(steps[-1]["data"]["status"], 403)
        self.assertIn("elapsed_ms", steps[-1]["data"])
        frames = event["exception"]["values"][-1]["stacktrace"]["frames"]
        self.assertIn("raise CredoResponseError", frames[-1]["context_line"])
        self.assertNotIn("PRIVATE_", str(event))
        self.assertNotIn("ORDER_001", str(event))

    def test_transport_failure_and_unexpected_exception(self):
        send = Mock(side_effect=requests.ReadTimeout("read timed out https://bank.example/?token=PRIVATE"))
        try:
            monitor.monitored_http("wingo_create", send)
        except requests.ReadTimeout as exc:
            monitor.report_failure(exc, "wingo_create")
        event = self.events[0]
        self.assertEqual(event["breadcrumbs"]["values"][-1]["data"]["error_type"], "ReadTimeout")
        self.assertIn("read timed out", event["exception"]["values"][-1]["value"])
        self.assertNotIn("PRIVATE", str(event))
        sentry_sdk.capture_exception(ValueError("Invalid product configuration"))
        self.assertIn("Invalid product configuration", self.events[-1]["exception"]["values"][-1]["value"])

    def test_sync_records_page_and_failure_count_without_collecting_request(self):
        monitor.record_step("crossmotors_stock", "prepare_page", page=7)
        monitor.monitored_http("crossmotors_stock", Mock(return_value=SimpleNamespace(status_code=200)),
                               "https://example.invalid/?token=PRIVATE")
        monitor.record_step("crossmotors_sync", "validate")
        with self.assertLogs(monitor.logger, level="INFO") as log:
            for _ in range(2):
                monitor.report_failure(ValueError("Supplier snapshot changed"), "crossmotors_sync")
        self.assertEqual(len(self.events), 1)
        event = self.events[0]
        steps = event["breadcrumbs"]["values"]
        self.assertEqual(steps[0]["data"]["page"], 7)
        self.assertEqual(steps[-1]["message"], "validate")
        self.assertNotIn("PRIVATE", str(event))
        self.assertIn("count=2", log.output[-1])
        self.assertIn(event["tags"]["incident"], log.output[-1])

    def test_card_start_reports_transport_failure_once_and_remains_pending(self):
        from commerce import card_payments as cards

        payment = SimpleNamespace(
            pk=23, status=cards.PaymentTransactionStatus.PENDING, provider_order_id="",
            public_token=uuid4(), idempotency_key=uuid4(),
            checkout_snapshot={"items": [], "totals": {"total": "100", "delivery": "0"}},
        )
        client = Mock()
        client.create_order.side_effect = cards.BogTransportError(code="bog_create_order_transport_error")
        with patch.object(cards.PaymentTransaction.objects, "select_related") as query, patch.object(
            cards, "_provider_order_has_expired", return_value=False,
        ), patch.object(cards, "_record_start_pending", return_value=payment) as pending:
            query.return_value.get.return_value = payment
            with self.assertRaises(cards.CardPaymentStartPending):
                cards._start_prepared_bog_payment(payment, client=client)
        client.create_order.assert_called_once()
        pending.assert_called_once()
        self.assertEqual(len(self.events), 1)
        self.assertEqual(self.events[0]["tags"]["operation"], "bog_create")
        self.assertEqual(self.events[0]["tags"]["record_id"], "23")
