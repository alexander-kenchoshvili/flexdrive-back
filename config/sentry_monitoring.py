import logging
import re
from os import getenv

from sentry_sdk import init, new_scope
from sentry_sdk.integrations.django import DjangoIntegration

DEFAULT_SENTRY_DSN = "https://5c5c41d1c8a3edee01460dd0d1c08350@o4512634650820608.ingest.de.sentry.io/4512634705608784"


logger = logging.getLogger("uvicorn.error")
REQUEST_ID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}")


class ProductRequestDiagnostics:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request_id = request.headers.get("X-FlexDrive-Request-Id", "")
        operation = "product_list" if request.path_info == "/api/catalog/products/" else "product_detail"
        if (
            request.method != "GET"
            or not re.fullmatch(r"/api/catalog/products/(?:[^/]+/?)?", request.path_info)
            or not REQUEST_ID.fullmatch(request_id)
        ):
            return self.get_response(request)

        with new_scope() as scope:
            scope.set_tag("operation", operation)
            scope.set_tag("product_request_id", request_id)
            response = self.get_response(request)
        logger.info("%s request_id=%s status=%d", operation, request_id, response.status_code)
        return response


def _error_only(event, _hint):
    exceptions = event.get("exception", {}).get("values", ())
    if not exceptions:
        return None

    clean = {
        key: event[key]
        for key in ("event_id", "timestamp", "platform", "level", "environment", "release", "sdk")
        if key in event
    }
    request_id = event.get("tags", {}).get("product_request_id")
    if isinstance(request_id, str) and REQUEST_ID.fullmatch(request_id):
        operation = event["tags"].get("operation")
        clean["tags"] = {
            "operation": "product_list" if operation == "product_list" else "product_detail",
            "product_request_id": request_id,
        }
    clean["exception"] = {
        "values": [
            {
                "type": exception.get("type", "Exception"),
                "mechanism": {"type": "django", "handled": exception.get("mechanism", {}).get("handled", True)},
                "stacktrace": {
                    "frames": [
                        {
                            key: frame[key]
                            for key in ("filename", "module", "function", "lineno", "colno", "in_app")
                            if key in frame
                        }
                        for frame in exception.get("stacktrace", {}).get("frames", ())
                    ],
                },
            }
            for exception in exceptions
        ],
    }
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
