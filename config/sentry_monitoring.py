import hashlib
import logging
import re
from os import getenv
from time import monotonic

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
    "bog_refund": ("bog", "POST"),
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


def record_step(operation, stage, **data):
    """Only pass technical labels and counters, never request or response bodies."""
    try:
        if is_initialized():
            get_current_scope().add_breadcrumb(
                category="flexdrive", message=stage, data={"operation": operation, **data},
            )
    except Exception:
        pass


def monitored_http(operation, send, *args, **kwargs):
    """Observe one actual attempt. Leave retries and exceptions to the caller."""
    record_step(operation, "send")
    started = monotonic()
    try:
        response = send(*args, **kwargs)
    except Exception as error:
        record_step(operation, "transport_error", error_type=type(error).__name__,
                    elapsed_ms=round((monotonic() - started) * 1000))
        raise
    record_step(operation, "response", status=getattr(response, "status_code", None),
                elapsed_ms=round((monotonic() - started) * 1000))
    return response


def _breadcrumbs(event):
    result = []
    for crumb in (event.get("breadcrumbs") or {}).get("values", ()):
        if crumb.get("category") != "flexdrive":
            continue
        data = crumb.get("data") or {}
        operation = data.get("operation")
        stage = crumb.get("message")
        if operation not in OPERATIONS and operation not in ("product_list", "product_detail", "request"):
            continue
        if stage not in ("send", "response", "transport_error", "received", "prepare_page", "validate", "import", "save_report"):
            continue
        details = {"operation": operation}
        for field in ("elapsed_ms", "status", "page"):
            if type(data.get(field)) is int:
                details[field] = data[field]
        kind = data.get("error_type")
        if isinstance(kind, str) and re.fullmatch(r"[a-zA-Z_]{1,80}", kind):
            details["error_type"] = kind
        result.append({"category": "flexdrive", "message": stage, "data": details,
                       "timestamp": crumb.get("timestamp")})
    return result[-12:]


def _technical_text(value):
    if not isinstance(value, str):
        return ""
    text = value[:1500].splitlines()[0] if value else ""
    text = re.sub(r"(?i)\b(?:authorization|cookie|password|passwd|api[_-]?key|secret|token|bearer|dsn)\b.*",
                  "[redacted]", text)
    text = re.sub(r"(?i)\b[\w+.-]+://\S+|[^\s]+@[^\s]+|\?\S+=\S*|\b[\w-]{30,}\b|\d{7,}", "[redacted]", text)
    text = re.sub(r"(?i)\b(?:insert into|select .+ from|update .+ set|delete from)\b.*", "[SQL]", text)
    return text[:360]


def _error_code(error):
    code = getattr(error, "code", None)
    if isinstance(code, str) and re.fullmatch(r"(?:bog|credo|wingo|crossmotors)_[a-z0-9_-]{1,64}", code):
        return code


def _provider_context(error):
    details = {}
    for field in ("retryable", "outcome_unknown"):
        if type(getattr(error, field, None)) is bool:
            details[field] = getattr(error, field)
    ray = getattr(error, "cf_ray", None)
    if isinstance(ray, str) and re.fullmatch(r"[0-9a-fA-F]{16}(?:-[A-Z]{3})?", ray):
        details["cf_ray"] = ray
    kind = getattr(error, "response_kind", None)
    if kind in ("cloudflare_challenge", "cloudflare_block_page", "cloudflare_error_page",
                "json", "html", "json_content_type", "other"):
        details["response_kind"] = kind
    redirect = getattr(error, "redirect_state", None)
    if redirect in ("missing", "present"):
        details["redirect_state"] = redirect
    return details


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
        )
        with new_scope() as scope:
            operation = "request"
            if request.method in METHODS:
                scope.set_tag("request_method", request.method)
            if product:
                operation = "product_list" if request.path_info == "/api/catalog/products/" else "product_detail"
                scope.set_tag("operation", operation)
                if REQUEST_ID.fullmatch(request_id):
                    scope.set_tag("product_request_id", request_id)
                sku = re.search(r"(?:-|/)(fd-\d{2}-\d{4,8})/?$", request.path_info, re.I)
                if sku:
                    scope.set_tag("product_sku", sku.group(1).upper())
            record_step(operation, "received")
            response = self.get_response(request)
        if product and REQUEST_ID.fullmatch(request_id):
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


def report_failure(error, operation, *, record_id=None):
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
        if operation in ("bog_create", "bog_status", "bog_refund") and (
            type(error).__name__ == "BogAuthenticationError"
            or getattr(error, "code", None) in ("bog_auth_transport_error", "bog_invalid_authentication_response")
        ):
            operation = "bog_auth"
        source = error.__cause__ or error.__context__
        signature = (operation, type(error).__name__, _status(error), _error_code(error),
                     type(source).__name__, _provider_context(error).get("response_kind"), site)
        key = "sentry:handled:" + hashlib.sha256(repr(signature).encode()).hexdigest()
        try:
            if not cache.add(key, 1, timeout=86400):
                try:
                    count = cache.incr(key)
                    logger.info("Repeated failure operation=%s type=%s http=%s count=%s incident=%s",
                                operation, type(error).__name__, _status(error), count, key[-12:])
                except Exception:
                    pass
                return
        except Exception:
            pass  # A cache outage must not hide an incident.
        with new_scope() as scope:
            scope.set_tag("operation", operation)
            scope.set_tag("incident", key[-12:])
            if type(record_id) is int:
                scope.set_tag("record_id", str(record_id))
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
        for field, pattern in (("incident", r"[a-f0-9]{12}"), ("record_id", r"[0-9]{1,19}")):
            if isinstance(raw.get(field), str) and re.fullmatch(pattern, raw[field]):
                tags[field] = raw[field]
        if method:
            tags["upstream_method"] = method
    elif operation in ("product_list", "product_detail"):
        tags["operation"] = operation
        request_id = raw.get("product_request_id")
        if isinstance(request_id, str) and REQUEST_ID.fullmatch(request_id):
            tags["product_request_id"] = request_id
        sku = raw.get("product_sku")
        if isinstance(sku, str) and re.fullmatch(r"FD-\d{2}-\d{4,8}", sku):
            tags["product_sku"] = sku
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
    code = _error_code(error)
    if code:
        tags["error_code"] = code
    provider = _provider_context(error)
    if provider:
        clean["contexts"] = {"provider": provider}
    steps = _breadcrumbs(event)
    if steps:
        clean["breadcrumbs"] = {"values": steps}
    context = tags.get("operation") or tags.get("api") or "backend"
    if status:
        context += f" (HTTP {status})"
    if operation in OPERATIONS:
        clean["fingerprint"] = ["{{ default }}", operation, str(status or "unknown"), code or reason or "other"]
    values = []
    for exception in exceptions:
        kind = exception.get("type") or "Exception"
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]{0,100}", kind):
            kind = "Exception"
        message = _technical_text(exception.get("value"))
        description = " - ".join(dict.fromkeys(filter(None, (reason, message)))) or kind
        item = {
            "type": kind,
            "value": f"{context} - {description}",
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
            if safe.get("module", "").split(".")[0] in (
                "accounts", "business", "catalog", "commerce", "common", "pages", "config", "launch",
            ) and not safe.get("filename", "").startswith(("test", "settings")) and frame.get("context_line"):
                safe["context_line"] = _technical_text(frame["context_line"])
                safe["pre_context"] = [_technical_text(line) for line in (frame.get("pre_context") or [])[-2:]]
                safe["post_context"] = [_technical_text(line) for line in (frame.get("post_context") or [])[:2]]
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
            "frame_context_lines": 5,
            "stack_frame_variables": False,
        },
        max_breadcrumbs=12,
        before_breadcrumb=lambda crumb, hint: crumb if crumb.get("category") == "flexdrive" else None,
        send_client_reports=False,
        before_send=_error_only,
    )
