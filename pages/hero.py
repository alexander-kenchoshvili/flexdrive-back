"""Hero banner presentation, without changing the legacy first banner."""
from urllib.parse import unquote, urlsplit

HERO_LANGUAGES = ("ru", "en")
HERO_COPY_FIELDS = ("title", "subtitle", "button_text")


def hero_translation(instance, language):
    translation = instance.hero_translations.get(language, {})
    if not translation.get("published"):
        return None
    if any(getattr(instance, field) and not translation.get(field) for field in HERO_COPY_FIELDS):
        return None
    return {
        "title": translation.get("title", ""),
        "subtitle": translation.get("subtitle", ""),
        "buttonText": translation.get("button_text", ""),
    }


def add_hero_translations(data, component):
    if component.page.slug != "main":
        return
    translations = {language: hero_translation(component, language) for language in HERO_LANGUAGES}
    published = {
        language: copy for language, copy in translations.items()
        if copy and all(language in slide.get("translations", {}) for slide in data["slides"])
    }
    if published:
        data["translations"] = published
    for slide in data["slides"]:
        usable = {language: slide["translations"][language] for language in published}
        if usable:
            slide["translations"] = usable
        else:
            slide.pop("translations", None)


def is_internal_hero_url(value):
    if not isinstance(value, str) or not value.startswith("/"):
        return False
    decoded = unquote(value)
    if decoded.startswith("//") or "\\" in decoded or any(ord(c) < 33 for c in decoded):
        return False
    parsed = urlsplit(decoded)
    return not parsed.scheme and not parsed.netloc


def hero_slide_payloads(component, request, *, include_translations=False):
    if component.component_type.name != "HeroSection":
        return []
    slides = getattr(component, "prefetched_hero_slides", None)
    if slides is None:
        slides = component.hero_slides.filter(enabled=True).order_by("position", "id")

    def image_url(image):
        if not image:
            return None
        return request.build_absolute_uri(image.url) if request else image.url

    result = []
    for slide in slides:
        if not (slide.enabled and slide.title.strip() and is_internal_hero_url(slide.button_url)
                and any((slide.image_mobile, slide.image_tablet, slide.image_desktop))):
            continue
        payload = {
            "id": slide.pk,
            "title": slide.title,
            "subtitle": slide.subtitle,
            "buttonText": slide.button_text,
            "buttonUrl": slide.button_url,
            "image": {device: image_url(getattr(slide, f"image_{device}"))
                      for device in ("desktop", "tablet", "mobile")},
        }
        if include_translations:
            payload["translations"] = {
                language: copy for language in HERO_LANGUAGES
                if (copy := hero_translation(slide, language))
            }
        result.append(payload)
    return result
