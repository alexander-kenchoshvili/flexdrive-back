"""Store only allowlisted attribution codes, never arbitrary URLs or search strings."""
import re
from uuid import UUID

from django.utils.crypto import salted_hmac

SOURCES = ("direct", "google", "google_ads", "facebook", "facebook_ads", "instagram",
           "instagram_ads", "other", "unknown")
BOT = re.compile(r"bot\b|crawler|spider|facebookexternalhit|headless|lighthouse|slurp|preview|monitoring|python-requests|curl/|go-http-client", re.I)


def excluded(request):
    return bool(getattr(getattr(request, "user", None), "is_staff", False)
                or BOT.search(request.META.get("HTTP_USER_AGENT", "")))


def identity(visitor):
    return salted_hmac("store.visitor", str(UUID(visitor)), algorithm="sha256").hexdigest()


def checkout_tracking(request):
    raw = request.META.get("HTTP_X_FLEXDRIVE_ANALYTICS", "")
    if raw == "internal" or excluded(request):
        return {"internal": True}
    if not raw or len(raw) > 220:
        return {}
    try:
        visitor, source, client, session, path = raw.split("|")
        result = {"visitor": identity(visitor), "source": source if source in SOURCES else "unknown",
                  "path": path if path in ("cart", "buy_now") else "unknown"}
        if re.fullmatch(r"\d{1,20}\.\d{1,20}", client):
            result["client"] = client
            if re.fullmatch(r"[1-9]\d{0,11}", session):
                result["session"] = int(session)
        return result
    except (ValueError, TypeError):
        return {}


def tracking(context):
    value = (context or {}).get("store")
    return value if isinstance(value, dict) else {}
