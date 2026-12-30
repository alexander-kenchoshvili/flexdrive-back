from django.db import models


class TranslatedListingSEO(models.Model):
    seo_title_en = models.CharField("SEO title (EN)", max_length=255, null=True, blank=True)
    seo_description_en = models.TextField("SEO description (EN)", null=True, blank=True)
    seo_title_ru = models.CharField("SEO title (RU)", max_length=255, null=True, blank=True)
    seo_description_ru = models.TextField("SEO description (RU)", null=True, blank=True)

    class Meta:
        abstract = True

    def listing_seo(self):
        return {
            language: {
                field: (getattr(self, f"seo_{field}{suffix}") or "").strip()
                for field in ("title", "description")
            }
            for language, suffix in (("ka", ""), ("en", "_en"), ("ru", "_ru"))
        }
