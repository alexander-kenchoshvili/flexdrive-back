from django import forms

from .hero import HERO_COPY_FIELDS, HERO_LANGUAGES


def hero_translation_fields(language):
    return tuple(f"{language}_{field}" for field in (*HERO_COPY_FIELDS, "published"))


class HeroTranslationForm(forms.ModelForm):
    ru_title = forms.CharField(label="სათაური (RU)", max_length=255, required=False)
    ru_subtitle = forms.CharField(label="აღწერა (RU)", max_length=255, required=False,
                                  widget=forms.Textarea(attrs={"rows": 2}))
    ru_button_text = forms.CharField(label="ღილაკის ტექსტი (RU)", max_length=100, required=False)
    ru_published = forms.BooleanField(label="გამოქვეყნება (RU)", required=False)
    en_title = forms.CharField(label="სათაური (EN)", max_length=255, required=False)
    en_subtitle = forms.CharField(label="აღწერა (EN)", max_length=255, required=False,
                                  widget=forms.Textarea(attrs={"rows": 2}))
    en_button_text = forms.CharField(label="ღილაკის ტექსტი (EN)", max_length=100, required=False)
    en_published = forms.BooleanField(label="გამოქვეყნება (EN)", required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for language in HERO_LANGUAGES:
            translation = self.instance.hero_translations.get(language, {})
            for field in (*HERO_COPY_FIELDS, "published"):
                self.initial.setdefault(f"{language}_{field}", translation.get(field))

    def clean(self):
        data = super().clean()
        for language in HERO_LANGUAGES:
            if data.get(f"{language}_published"):
                for field in HERO_COPY_FIELDS:
                    if data.get(field) and not data.get(f"{language}_{field}"):
                        self.add_error(f"{language}_{field}", "გამოსაქვეყნებლად შეავსეთ თარგმანი.")
        return data

    def save(self, commit=True):
        if not self.errors:
            self.instance.hero_translations = {
                language: {field: self.cleaned_data[f"{language}_{field}"]
                           for field in (*HERO_COPY_FIELDS, "published")}
                for language in HERO_LANGUAGES
            }
        return super().save(commit=commit)
