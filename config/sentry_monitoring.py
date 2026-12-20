from os import getenv

from sentry_sdk import init
from sentry_sdk.integrations.django import DjangoIntegration

DEFAULT_SENTRY_DSN = "https://5c5c41d1c8a3edee01460dd0d1c08350@o4512634650820608.ingest.de.sentry.io/4512634705608784"


def _error_only(event, _hint):
    exceptions = event.get("exception", {}).get("values", ())
    if not exceptions:
        return None

    clean = {
        key: event[key]
        for key in ("event_id", "timestamp", "platform", "level", "environment", "release", "sdk")
        if key in event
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
