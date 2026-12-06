import importlib
from types import SimpleNamespace

from django.apps import apps
from django.db import connection
from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APITestCase

from commerce.credo_policy import CREDO_MINIMUM_AMOUNT
from pages.models import Component, ContentItem, Page


@override_settings(CACHE_ENABLED=False)
class FinancingInformationTests(APITestCase):
    def test_financing_cms_contract_and_indexing(self):
        response = self.client.post(reverse("get-current-content"), {"slug": "installments"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.data["seo"]["noindex"])
        self.assertEqual(response.data["seo"]["canonical"], "/installments")
        self.assertIn("ავტონაწილები განვადებით", response.data["seo"]["title"])
        component = next(iter(response.data["secondary"].values()))
        self.assertEqual(component["conf"]["componentName"], "Financing")
        sections = component["data"]["contentData"]["list"]
        self.assertEqual([item["slug"] for item in sections], ["credo-installment", "credo-dayavi", "how-to-buy", "conditions"])
        self.assertEqual(CREDO_MINIMUM_AMOUNT, 150)
        self.assertIn("150", sections[-1]["description"])
        self.assertIn("მიწოდების ჩათვლით", sections[-1]["description"])

    def test_payment_information_is_linked_and_seo_mentions_both_methods(self):
        response = self.client.post(reverse("get-current-content"), {"slug": "payment-methods"}, format="json")
        self.assertEqual(response.status_code, 200)
        for field in ("title", "description"):
            self.assertIn("განვადება", response.data["seo"][field])
            self.assertIn("დაყავი", response.data["seo"][field])
        component = next(iter(response.data["secondary"].values()))
        item = component["data"]["contentData"]["list"][0]
        self.assertEqual(item["slug"], "financing-options")
        self.assertIn('href="/installments"', item["editor"])
        self.assertNotIn("მხოლოდ საბანკო ბარათით", component["data"]["subtitle"])

    def test_new_page_is_in_existing_footer_and_sitemap(self):
        page = Page.objects.get(slug="installments")
        self.assertTrue(page.show_in_footer)
        self.assertFalse(page.show_in_menu)
        response = self.client.get(reverse("sitemap-entries"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("/installments", {item["loc"] for item in response.data["entries"]})

    def test_data_operation_is_idempotent_and_preserves_editorial_and_unrelated_rows(self):
        migration = importlib.import_module("pages.migrations.0095_financing_information")
        item = ContentItem.objects.get(content__name="financing_sections", slug="credo-dayavi")
        item.description = "რედაქტორის დამატებული ტექსტი"
        item.save()
        before = list(ContentItem.objects.order_by("pk").values())
        counts = (Page.objects.count(), Component.objects.count())
        migration.add_financing_information(apps, SimpleNamespace(connection=connection))
        self.assertEqual(list(ContentItem.objects.order_by("pk").values()), before)
        self.assertEqual((Page.objects.count(), Component.objects.count()), counts)
