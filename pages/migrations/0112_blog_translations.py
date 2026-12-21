import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path

from django.db import migrations


class ArticleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, value):
        if value.strip():
            self.parts.append(value.strip())


def article_digest(html):
    document = ArticleText()
    document.feed(html)
    visible = re.sub(r"\s+", " ", " ".join(document.parts)).strip()
    return hashlib.sha256(visible.encode()).hexdigest()


def seed_blog_copy(apps, schema_editor):
    component = apps.get_model("pages", "Component")
    item = apps.get_model("pages", "ContentItem")
    database = schema_editor.connection.alias
    copy = json.loads(Path(__file__).with_name("blog_page_copy_0112.json").read_text(encoding="utf-8"))

    def merge(row, translations):
        values = {language: dict(fields) for language, fields in row.home_translations.items()}
        for language, fields in translations.items():
            for key, value in fields.items():
                values.setdefault(language, {}).setdefault(key, value)
        if values != row.home_translations:
            type(row).objects.using(database).filter(pk=row.pk).update(home_translations=values)

    for row in component.objects.using(database).filter(
        page__slug="blogs", component_type__name="BlogList", enabled=True
    ):
        translations = {}
        for field, expected in copy["section"].items():
            if getattr(row, field) == expected["source"]:
                for language in ("en", "ru"):
                    translations.setdefault(language, {})[field] = expected[language]
        merge(row, translations)

    for row in item.objects.using(database).select_related("blog_post").filter(
        slug=copy["slug"], content__name__iexact="bloglist", blog_post__status="published"
    ):
        if not row.editor or row.title != copy["title"] or row.blog_post.excerpt != copy["excerpt"]:
            continue
        body = copy["editions"].get(article_digest(row.editor))
        if body is None:
            continue
        merge(row, {
            language: {**copy["translations"][language], "editor": body[language]}
            for language in ("en", "ru")
        })


class Migration(migrations.Migration):
    dependencies = [("pages", "0111_vehicle_page_translations")]
    operations = [migrations.RunPython(seed_blog_copy, migrations.RunPython.noop)]
