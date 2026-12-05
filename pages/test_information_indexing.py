from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.db import connection
from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework.test import APIClient

from .models import Component, ContentItem, Page


migration = import_module("pages.migrations.0089_index_customer_information_pages")
TARGETS = ("delivery", "payment-methods", "returns")
LEGAL = ("privacy-policy", "terms")


@override_settings(CACHE_ENABLED=False)
class CustomerInformationIndexingTests(TestCase):
    def apply_migration(self):
        migration.allow_customer_information_indexing(apps, SimpleNamespace(connection=connection))

    def test_migrated_pages_are_indexable_in_both_public_apis_and_sitemap(self):
        client = APIClient()
        locations = [entry["loc"] for entry in client.get(reverse("sitemap-entries")).data["entries"]]
        for slug in TARGETS + LEGAL:
            with self.subTest(slug=slug):
                content = client.post(reverse("get-current-content"), {"slug": slug}, format="json")
                detail = client.get(reverse("page-detail", args=[slug]))
                self.assertEqual((content.status_code, detail.status_code), (200, 200))
                self.assertEqual(content.data["seo"]["noindex"], slug in LEGAL)
                self.assertEqual(detail.data["seo_noindex"], slug in LEGAL)
                if slug in TARGETS:
                    self.assertEqual(content.data["seo"]["canonical"], f"/{slug}")
                    self.assertEqual(detail.data["seo_canonical_url"], f"/{slug}")
                    self.assertEqual(locations.count(f"/{slug}"), 1)
                else:
                    self.assertNotIn(f"/{slug}", locations)

    def test_only_three_pages_metadata_changes_without_touching_other_page_or_content_data(self):
        Page.objects.filter(slug__in=TARGETS).update(seo_noindex=True, seo_canonical_url=None)
        Page.objects.create(name="Unrelated", slug="delivery-extra", seo_noindex=True)
        before = {row["id"]: row for row in Page.objects.values()}
        components = list(Component.objects.order_by("pk").values())
        items = list(ContentItem.objects.order_by("pk").values())
        self.apply_migration()
        self.apply_migration()
        after = {row["id"]: row for row in Page.objects.values()}
        expected = {
            pk: {**row, "seo_noindex": False, "seo_canonical_url": f'/{row["slug"]}'} if row["slug"] in TARGETS else row
            for pk, row in before.items()
        }
        self.assertEqual(after, expected)
        self.assertEqual(list(Component.objects.order_by("pk").values()), components)
        self.assertEqual(list(ContentItem.objects.order_by("pk").values()), items)

    def test_missing_pages_are_not_created(self):
        Page.objects.filter(slug__in=TARGETS).delete()
        before = list(Page.objects.order_by("pk").values())
        self.apply_migration()
        self.assertEqual(list(Page.objects.order_by("pk").values()), before)

    def test_slash_alias_gets_one_canonical_and_custom_canonical_is_preserved(self):
        Page.objects.filter(slug="delivery").update(seo_canonical_url="/delivery/")
        Page.objects.filter(slug="returns").update(seo_canonical_url="/custom-returns")
        self.apply_migration()
        self.assertEqual(Page.objects.get(slug="delivery").seo_canonical_url, "/delivery")
        self.assertEqual(Page.objects.get(slug="returns").seo_canonical_url, "/custom-returns")

    def test_admin_can_still_exclude_a_page_after_the_one_time_migration(self):
        page = Page.objects.get(slug="delivery")
        page.seo_noindex = True
        page.save(update_fields=["seo_noindex"])
        client = APIClient()
        response = client.post(reverse("get-current-content"), {"slug": page.slug}, format="json")
        self.assertTrue(response.data["seo"]["noindex"])
        locations = [entry["loc"] for entry in client.get(reverse("sitemap-entries")).data["entries"]]
        self.assertNotIn("/delivery", locations)
