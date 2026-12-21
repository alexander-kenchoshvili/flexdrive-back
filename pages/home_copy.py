from django.core.exceptions import ValidationError


TEXT_FIELDS = {
    "title", "subtitle", "buttonText", "description", "name", "category", "excerpt",
    "author_name", "author_role", "brand_description", "working_hours", "city", "copyright_text",
    "editor", "seo_title", "seo_description",
}


def validate_home_translations(value):
    if not isinstance(value, dict) or any(language not in ("en", "ru") for language in value):
        raise ValidationError("მიუთითეთ EN და RU თარგმანები ობიექტის სახით (en, ru).")
    for translation in value.values():
        if not isinstance(translation, dict):
            raise ValidationError("თითოეული ენის თარგმანი ობიექტი უნდა იყოს.")
        for field, text in translation.items():
            if field in ("cards", "links"):
                if not isinstance(text, dict) or not all(
                    isinstance(key, str) and isinstance(copy, dict) and
                    all(name in TEXT_FIELDS and isinstance(item, str) for name, item in copy.items())
                    for key, copy in text.items()
                ):
                    raise ValidationError("ბარათებსა და ბმულებს უნდა ჰქონდეთ გასაღები და ტექსტური ველები.")
            elif field not in TEXT_FIELDS or not isinstance(text, str):
                raise ValidationError(f"თარგმანის ამ ველში მხოლოდ ტექსტია დაშვებული: {field}")
