"""Coarse checkout device hints only; never persist the raw User-Agent."""

DEVICE_CHOICES = (
    ("mobile", "ტელეფონი"),
    ("tablet", "ტაბლეტი"),
    ("desktop", "კომპიუტერი (ლეპტოპი / დესკტოპი)"),
    ("unknown", "უცნობია"),
)
DEVICE_TYPES = frozenset(key for key, _ in DEVICE_CHOICES)


def checkout_device_type(request):
    # This is a browser-supplied hint, not verified hardware or an identity.
    agent = request.headers.get("User-Agent", "")[:1024].lower()
    if not agent or any(word in agent for word in (
            "bot", "crawler", "spider", "headless", "smart-tv", "smarttv", "android tv",
            "appletv", "playstation", "xbox")):
        return "unknown"
    if (any(word in agent for word in ("ipad", "tablet", "kindle", "silk/", "playbook"))
            or ("android" in agent and "mobile" not in agent)
            or ("macintosh" in agent and "mobile" in agent)):
        return "tablet"
    if any(word in agent for word in ("iphone", "ipod", "windows phone")) or (
            "android" in agent and "mobile" in agent):
        return "mobile"
    if any(word in agent for word in ("windows nt", "macintosh", "x11", "cros")):
        return "desktop"
    return "unknown"
