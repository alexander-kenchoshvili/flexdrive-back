from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.db import connection
from django.test import TestCase

from pages.models import Page
from pages.views import _build_page_seo_payload


class StorefrontSeoTests(TestCase):
    def test_seed_and_admin_overrides(self):
        migration = import_module("pages.migrations.0115_storefront_page_seo")
        editor = SimpleNamespace(connection=connection)
        for slug in migration.COPY:
            Page.objects.update_or_create(slug=slug, defaults={
                "name": "Visible heading", "seo_title": None,
                "seo_description": "", "seo_title_en": "Custom title",
                "seo_description_ru": "Custom description",
            })
        migration.seed(apps, editor)
        with self.assertNumQueries(1):
            migration.seed(apps, editor)
        for slug, copy in migration.COPY.items():
            page = Page.objects.get(slug=slug)
            payload = _build_page_seo_payload(None, page)
            self.assertEqual(page.name, "Visible heading")
            self.assertEqual(payload["title"], copy["ka"][0])
            self.assertEqual(payload["description"], copy["ka"][1])
            self.assertEqual(payload["listing_seo"]["en"]["title"], "Custom title")
            self.assertEqual(payload["listing_seo"]["ru"]["description"], "Custom description")
