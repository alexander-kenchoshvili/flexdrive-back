from io import StringIO
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

from django.core.cache import cache
from django.core.management import call_command, CommandError
from django.http import HttpResponse
from django.test import RequestFactory, SimpleTestCase, override_settings
from sentry_sdk import get_current_scope

from commerce.credo_payments import CredoPaymentError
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
        request = RequestFactory().get("/api/catalog/products/SECRET/", HTTP_X_FLEXDRIVE_REQUEST_ID=request_id)
        request.resolver_match = SimpleNamespace(url_name="catalog-product-detail")
        middleware(request)
        self.assertEqual(self.events[0]["tags"]["product_request_id"], request_id)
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
