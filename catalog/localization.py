from django.core.exceptions import ValidationError


LANGUAGES = ("en", "ru")
FIELDS = ("name", "short_description", "description")


def catalog_locale(request):
    params = getattr(request, "query_params", {})
    locale = params.get("locale")
    return locale if locale in LANGUAGES else None


def translated_catalog_products(queryset, locale):
    if not locale:
        return queryset
    return queryset.filter(**{f"catalog_translations__{locale}__published": True})


def catalog_translation(translations, locale):
    copy = translations.get(locale, {}) if locale else {}
    return copy if copy.get("published") else {}


def validate_catalog_translations(translations):
    if not isinstance(translations, dict) or any(locale not in LANGUAGES for locale in translations):
        raise ValidationError("თარგმანის კოდები უნდა იყოს en ან ru.")
    for copy in translations.values():
        if not isinstance(copy, dict) or copy.keys() - {*FIELDS, "published"}:
            raise ValidationError("გამოიყენეთ name, short_description, description და published ველები.")
        if not all(isinstance(copy.get(field, ""), str) for field in FIELDS):
            raise ValidationError("თარგმანის ველები ტექსტური უნდა იყოს.")
        if not isinstance(copy.get("published", False), bool):
            raise ValidationError("published ველის მნიშვნელობა უნდა იყოს true ან false.")
        if len(copy.get("name", "")) > 255 or (copy.get("published") and not copy.get("name", "").strip()):
            raise ValidationError("გამოსაქვეყნებლად მიუთითეთ დასახელება, მაქსიმუმ 255 სიმბოლო.")
