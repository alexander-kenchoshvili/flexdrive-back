"""Hero banner presentation, without changing the legacy first banner."""
from urllib.parse import unquote, urlsplit


def is_internal_hero_url(value):
    if not isinstance(value, str) or not value.startswith("/"):
        return False
    decoded = unquote(value)
    if decoded.startswith("//") or "\\" in decoded or any(ord(c) < 33 for c in decoded):
        return False
    parsed = urlsplit(decoded)
    return not parsed.scheme and not parsed.netloc


def hero_slide_payloads(component, request):
    if component.component_type.name != "HeroSection":
        return []
    slides = getattr(component, "prefetched_hero_slides", None)
    if slides is None:
        slides = component.hero_slides.filter(enabled=True).order_by("position", "id")

    def image_url(image):
        if not image:
            return None
        return request.build_absolute_uri(image.url) if request else image.url

    return [{
        "id": slide.pk,
        "title": slide.title,
        "subtitle": slide.subtitle,
        "buttonText": slide.button_text,
        "buttonUrl": slide.button_url,
        "image": {device: image_url(getattr(slide, f"image_{device}"))
                  for device in ("desktop", "tablet", "mobile")},
    } for slide in slides if slide.enabled and slide.title.strip()
       and is_internal_hero_url(slide.button_url)
       and any((slide.image_mobile, slide.image_tablet, slide.image_desktop))]
