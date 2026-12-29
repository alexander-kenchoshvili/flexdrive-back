import hashlib
import logging
import re
from os import getenv

from django.core.cache import cache
from django.core.management.base import CommandError
from sentry_sdk import capture_exception, get_current_scope, init, is_initialized, new_scope
from sentry_sdk.integrations.django import DjangoIntegration

DEFAULT_SENTRY_DSN = "https://5c5c41d1c8a3edee01460dd0d1c08350@o4512634650820608.ingest.de.sentry.io/4512634705608784"


logger = logging.getLogger("uvicorn.error")
REQUEST_ID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}")


# Static labels only. Never derive a label from request paths or error text.
OPERATIONS = {
    "credo_create": ("credo", "POST"),
    "credo_status": ("credo", "GET"),
    "bog_create": ("bog", "POST"),
    "bog_status": ("bog", "GET"),
    "wingo_label": ("wingo", "GET"),
    "wingo_create": ("wingo", "POST"),
    "wingo_read": ("wingo", "GET"),
    "crossmotors_sync": ("crossmotors", None),
    "crossmotors_stock": ("crossmotors", "GET"),
    "bog_auth": ("bog", "POST"),
    "reconcile_credo": ("credo", None),
    "reconcile_bog": ("bog", None),
    "outbound_tasks": ("outbound", None),
    "order_notification": ("email", None),
}
METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"}
ROUTE = re.compile(r"(?:accounts|business|catalog|commerce|pages|launch)[-_][a-z0-9_-]{1,90}")
REASONS = {
    "bog_auth_transport_error": "Authentication connection failed",
    "bog_invalid_authentication_response": "Invalid authentication response",
    "bog_authentication_rejected": "Authentication rejected",
    "bog_invalid_json_response": "Invalid JSON response",
    "bog_create_order_transport_error": "Connection failed",
    "bog_get_payment_details_transport_error": "Connection failed",
    "credo_create_result_unknown": "Submission result unknown",
    "credo_invalid_redirect": "Invalid redirect",
    "credo_invalid_json": "Invalid JSON response",
    "credo_invalid_response": "Invalid response format",
    "credo_transport_error": "Connection failed",
    "credo_http_error": "HTTP request failed",
    "credo_merchant_mismatch": "Merchant mismatch",
    "credo_unknown_application_status": "Unknown application status",
    "credo_duplicate_application": "Duplicate application",
}


class ProductRequestDiagnostics:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request_id = request.headers.get("X-FlexDrive-Request-Id", "")
        product = (
            request.method == "GET"
            and re.fullmatch(r"/api/catalog/products/(?:[^/]+/?)?", request.path_info)
            and REQUEST_ID.fullmatch(request_id)
        )
        with new_scope() as scope:
            if request.method in METHODS:
                scope.set_tag("request_method", request.method)
            if product:
                operation = "product_list" if request.path_info == "/api/catalog/products/" else "product_detail"
                scope.set_tag("operation", operation)
                scope.set_tag("product_request_id", request_id)
            response = self.get_response(request)
        if product:
            logger.info("%s request_id=%s status=%d", operation, request_id, response.status_code)
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        name = request.resolver_match.url_name
        if name and ROUTE.fullmatch(name):
            get_current_scope().set_tag("api", name)


def _status(error):
    status = getattr(error, "status_code", None)
    if status is None:
        status = getattr(getattr(error, "response", None), "status_code", None)
    return status if type(status) is int and 100 <= status <= 599 else None


def _reason(error):
    code = getattr(error, "code", None)
    return REASONS.get(code) if isinstance(code, str) else None


def report_failure(error, operation):
    """Report handled failures once per day per failure site across workers."""
    try:
        if not is_initialized():
            return
        if isinstance(error, CommandError):
            # Aggregate job outcomes are already reported by the individual checks.
            if not error.__cause__:
                return
            error = error.__cause__
        tb = error.__traceback__
        while tb and tb.tb_next:
            tb = tb.tb_next
        site = (tb.tb_frame.f_code.co_filename, tb.tb_lineno) if tb else None
        if operation in ("bog_create", "bog_status") and (
            type(error).__name__ == "BogAuthenticationError"
            or getattr(error, "code", None) in ("bog_auth_transport_error", "bog_invalid_authentication_response")
        ):
            operation = "bog_auth"
        signature = (operation, type(error).__name__, _status(error), _reason(error), site)
        key = "sentry:handled:" + hashlib.sha256(repr(signature).encode()).hexdigest()
        try:
            if not cache.add(key, 1, timeout=86400):
                return
        except Exception:
            pass  # A cache outage must not hide an incident.
        with new_scope() as scope:
            scope.set_tag("operation", operation)
            capture_exception(error)
    except Exception:
        # Monitoring must never change checkout or scheduled task outcomes.
        logger.warning("Backend diagnostic capture failed")


def _error_only(event, hint):
    exceptions = event.get("exception", {}).get("values", ())
    if not exceptions:
        return None
    clean = {
        key: event[key]
        for key in ("event_id", "timestamp", "platform", "level", "environment", "release", "sdk")
        if key in event
    }
    raw = event.get("tags") or {}
    tags = clean["tags"] = {}
    if raw.get("request_method") in METHODS:
        tags["request_method"] = raw["request_method"]
    route = raw.get("api")
    if isinstance(route, str) and ROUTE.fullmatch(route):
        tags["api"] = route
    operation = raw.get("operation")
    if operation in OPERATIONS:
        service, method = OPERATIONS[operation]
        tags["operation"] = operation
        tags["service"] = service
        if method:
            tags["upstream_method"] = method
    elif operation in ("product_list", "product_detail"):
        tags["operation"] = operation
        request_id = raw.get("product_request_id")
        if isinstance(request_id, str) and REQUEST_ID.fullmatch(request_id):
            tags["product_request_id"] = request_id
    elif "api" in tags:
        for token, service in (("credo", "credo"), ("card-payment", "bog"), ("bog", "bog"), ("wingo", "wingo")):
            if token in route:
                tags["service"] = service
                break

    info = (hint or {}).get("exc_info")
    error = info[1] if info else None
    status = _status(error)
    if status:
        tags["http_status"] = str(status)
    reason = _reason(error)
    context = tags.get("operation") or tags.get("api") or "backend"
    if status:
        context += f" (HTTP {status})"
    if operation in OPERATIONS:
        clean["fingerprint"] = ["{{ default }}", operation, str(status or "unknown"), reason or "other"]
    values = []
    for exception in exceptions:
        kind = exception.get("type") or "Exception"
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]{0,100}", kind):
            kind = "Exception"
        item = {
            "type": kind,
            "value": f"{context} - {reason or kind}",
            "mechanism": {"type": "django" if "api" in tags else "generic",
                          "handled": (exception.get("mechanism") or {}).get("handled", True)},
        }
        frames = []
        for frame in (exception.get("stacktrace") or {}).get("frames", ()):
            safe = {k: frame[k] for k in ("lineno", "colno", "in_app") if k in frame}
            for key in ("module", "function", "filename"):
                value = frame.get(key)
                if not isinstance(value, str):
                    continue
                if key == "filename":
                    value = re.split(r"[/\\]", value)[-1]
                if re.fullmatch(r"[\w.<>-]{1,160}", value):
                    safe[key] = value
            frames.append(safe)
        if frames:
            item["stacktrace"] = {"frames": frames}
        values.append(item)
    clean["exception"] = {"values": values}
    return clean


def initialize_sentry():
    dsn = getenv("SENTRY_DSN", DEFAULT_SENTRY_DSN).strip()
    if not dsn:
        return

    init(
        dsn=dsn,
        environment="production",
        auto_enabling_integrations=False,
        integrations=[DjangoIntegration()],
        data_collection={
            "user_info": False,
            "frame_context_lines": 0,
            "stack_frame_variables": False,
        },
        max_breadcrumbs=0,
        send_client_reports=False,
        before_send=_error_only,
    )
