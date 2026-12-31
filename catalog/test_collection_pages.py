from datetime import datetime, timezone
from decimal import Decimal
from unittest.mock import patch
from urllib.parse import unquote

from django.core.cache import cache
from django.db import connection
from django.http import Http404
from django.test import override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from rest_framework.test import APITestCase

from catalog.collection_pages import collection_inventory, collection_sitemap_entries, landing_path, part_key, resolve_landing
from catalog.models import Category, CollectionAlias, Product, ProductFitment, VehicleEngine, VehicleMake, VehicleModel
from pages.models import Component, ComponentType, Page


def cached_catalog(test):
    backend = "django.core.cache.backends.locmem.LocMemCache"
    return override_settings(CACHE_ENABLED=True, CACHES={
        "default": {"BACKEND": backend, "LOCATION": test.__name__},
        "throttling": {"BACKEND": backend, "LOCATION": "throttle-" + test.__name__},
    })(test)


@override_settings(CACHE_ENABLED=False)
class CollectionPageTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.make, _ = VehicleMake.objects.get_or_create(slug="collection-subaru", defaults={"name": "Subaru"})
        self.model = VehicleModel.objects.create(make=self.make, name="Forester", slug="collection-forester")
        self.category = Category.objects.create(name="ფარები", slug="collection-lights")
        catalog, _ = Page.objects.get_or_create(slug="catalog", defaults={"name": "Catalog"})
        catalog.seo_noindex = False
        catalog.save()
        component_type, _ = ComponentType.objects.get_or_create(name="ProductCatalog")
        if not Component.objects.filter(page=catalog, enabled=True, component_type=component_type).exists():
            Component.objects.create(page=catalog, component_type=component_type, enabled=True)
        self.old = self.product("COLLECTION-1", "წინა ფარი (LH)", 2008, 2012)
        self.right = self.product("COLLECTION-2", "წინა ფარი (RH)", 2008, 2012)
        self.new = self.product("COLLECTION-3", "წინა ფარი (LH)", 2013, 2018)
        self.bracket = self.product("COLLECTION-4", "წინა ფარის სალასკა (LH)", 2008, 2012)
        self.part = part_key(self.category.slug, self.old.name)
        self.path = landing_path(self.make.slug, self.model.slug, self.part, 2010)

    def product(self, sku, name, start, end):
        product = Product.objects.create(category=self.category, sku=sku, internal_sku=sku,
                                        name=name, slug=sku.lower(), status="published", price="100.00")
        ProductFitment.objects.create(product=product, vehicle_model=self.model, year_from=start, year_to=end)
        return product

    @cached_catalog
    def test_landing_cache_keeps_canonical_and_rechecks_publication(self):
        with self.settings(CACHE_ENABLED=False):
            expected = resolve_landing(self.path)
        self.assertEqual(resolve_landing(unquote(self.path))["canonical_path"], self.path)
        with self.assertNumQueries(0):
            self.assertEqual(resolve_landing(self.path), expected)
        with patch("catalog.collection_pages.collection_inventory", side_effect=AssertionError):
            resolve_landing(self.path.replace("/2010/", "/2013/"))
            with self.assertRaises(Http404):
                resolve_landing(self.path.replace("/2010/", "/2025/"))
        with self.captureOnCommitCallbacks(execute=True):
            self.category.is_active = False
            self.category.save()
        with self.assertRaises(Http404):
            resolve_landing(self.path)

    @cached_catalog
    def test_filter_cache_preserves_live_prices_stock_and_fitment_changes(self):
        url = reverse("catalog-product-list")
        params = {"make": self.make.slug, "model": self.model.slug, "year": 2010, "part": self.part}
        with self.settings(CACHE_ENABLED=False):
            expected = self.client.get(url, params).json()
        resolve_landing(self.path)
        with patch("catalog.collection_pages.collection_inventory", side_effect=AssertionError):
            with CaptureQueriesContext(connection) as cold:
                self.assertEqual(self.client.get(url, params).json(), expected)
            with CaptureQueriesContext(connection) as warm:
                self.assertEqual(self.client.get(url, params).json(), expected)
        self.assertLessEqual(len(warm), len(cold) - 4)
        Product.objects.filter(pk=self.old.pk).update(price="75.00", stock_qty=20)
        fresh = self.client.get(url, params).json()
        self.assertEqual(Decimal(fresh["facets"]["price"]["min"]), 75)
        self.assertEqual(Decimal(fresh["results"][0]["price"]), 75)
        available = {**params, "in_stock": "true"}
        self.assertEqual(self.client.get(url, available).json()["facets"]["categories"][0]["count"], 1)
        Product.objects.filter(pk=self.old.pk).update(stock_qty=0)
        self.assertEqual(self.client.get(url, available).json()["facets"]["categories"], [])
        with self.captureOnCommitCallbacks(execute=True):
            self.old.fitments.all().delete()
        self.assertEqual(self.client.get(url, params).json()["facets"]["categories"][0]["count"], 1)

    def test_real_year_and_exact_part_name_filter_with_inclusive_endpoints(self):
        params = {"make": self.make.slug, "model": self.model.slug, "year": 2010, "part": self.part}
        response = self.client.get(reverse("catalog-product-list"), params)
        self.assertEqual(response.status_code, 200)
        self.assertEqual({row["id"] for row in response.data["results"]}, {self.old.id, self.right.id})
        params["year"] = 2012
        self.assertEqual(self.client.get(reverse("catalog-product-list"), params).data["count"], 2)
        params["year"] = 2013
        self.assertEqual(self.client.get(reverse("catalog-product-list"), params).data["count"], 1)

    def test_sitemap_year_date_only_uses_products_present_in_that_year(self):
        def entries():
            return {entry["loc"]: entry["lastmod"] for entry in collection_sitemap_entries()}

        before = entries()
        newer_year = landing_path(self.make.slug, self.model.slug, self.part, 2014)
        all_years = landing_path(self.make.slug, self.model.slug, self.part)
        changed = datetime(2090, 1, 1, tzinfo=timezone.utc)
        Product.objects.filter(pk=self.new.pk).update(price="120.00", updated_at=changed)
        after = entries()
        self.assertEqual(after.keys(), before.keys())
        self.assertEqual(after[self.path], before[self.path])
        self.assertEqual(after[newer_year], changed)
        self.assertEqual(after[all_years], changed)

    def test_cms_contract_heading_canonical_context_and_no_database_page_creation(self):
        count = Page.objects.count()
        response = self.client.post(reverse("get-current-content"), {"catalog_path": self.path}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.data["seo"]["noindex"])
        self.assertIn("Subaru Forester 2010 — წინა ფარი", response.data["seo"]["title"])
        self.assertEqual(response.data["seo"]["canonical"], self.path)
        context = response.data["secondary"]["catalog_landing"]["data"]["vehicle_model"]
        self.assertEqual((context["year"], context["part"]), (2010, self.part))
        self.assertNotIn("category", context)  # Part identity survives category reassignment.
        self.assertEqual(context["breadcrumbs"][-1]["url"], self.path)
        self.assertEqual(Page.objects.count(), count)

    def test_georgian_part_description_keeps_year_and_material_out_of_route_logic(self):
        self.product("COLLECTION-HOOD", "კაპოტი (რკინა)", 2019, 2021)
        part = part_key(self.category.slug, "კაპოტი (რკინა)")
        for year, prefix in ((None, ""), (2019, "2019 წლის ")):
            path = landing_path(self.make.slug, self.model.slug, part, year)
            result = resolve_landing(path)
            data = result["secondary"]["catalog_landing"]["data"]
            description = result["seo"]["description"]
            self.assertIn(f"{prefix}ფორესტერის კაპოტი (რკინა)", description)
            self.assertEqual(description, data["vehicle_model"]["listing_seo"]["ka"]["description"])
            self.assertEqual(result["seo"]["canonical"], path)
            self.assertNotIn("ფორესტერის", data["title"] + data["subtitle"] + result["seo"]["title"])

    def test_translated_heading_uses_parts_for_the_selected_year_without_changing_identity(self):
        Product.objects.filter(pk=self.old.pk).update(catalog_translations={
            "en": {"name": "Left headlight", "published": True},
            "ru": {"name": "Левая фара", "published": True},
        })
        Product.objects.filter(pk=self.right.pk).update(catalog_translations={
            "en": {"name": "Right headlight", "published": True},
            "ru": {"name": "Правая фара", "published": True},
        })
        Product.objects.filter(pk=self.new.pk).update(catalog_translations={
            "en": {"name": "LED headlight", "published": True},
        })
        result = resolve_landing(self.path)
        data = result["secondary"]["catalog_landing"]["data"]
        self.assertEqual(result["seo"]["canonical"], self.path)
        self.assertEqual(data["vehicle_model"]["part"], self.part)
        self.assertEqual(data["vehicle_model"]["localized_part_names"], {"en": "headlight", "ru": "фара"})
        self.assertEqual(data["home_translations"]["en"]["title"], "Subaru Forester 2010 — headlight")
        self.assertEqual(data["home_translations"]["ru"]["title"], "Subaru Forester 2010 — фара")
        metadata = data["vehicle_model"]["listing_seo"]
        self.assertEqual(metadata["ka"]["title"], result["seo"]["title"])
        self.assertIn("ფასი და შერჩევა", metadata["ka"]["title"])
        self.assertIn("headlight — Prices & Fitment", metadata["en"]["title"])
        self.assertIn("фара для Subaru Forester 2010", metadata["ru"]["title"])

    def test_unknown_empty_cross_make_and_unpublished_combinations_are_404(self):
        for path in [self.path.replace("/2010/", "/2007/"), self.path.replace(self.make.slug, "wrong-make"),
                     self.path + "-invented", "/parts/x/y/2010/unknown", "/parts/x/y/2010/unknown/extra"]:
            self.assertEqual(self.client.post(reverse("get-current-content"), {"catalog_path": path}, format="json").status_code, 404)
        self.old.status = self.right.status = "draft"
        self.old.save(); self.right.save()
        self.assertEqual(self.client.post(reverse("get-current-content"), {"catalog_path": self.path}, format="json").status_code, 404)

    def test_future_published_product_automatically_adds_a_new_name_and_year(self):
        before = {row["loc"] for row in collection_sitemap_entries()}
        added = self.product("COLLECTION-NEW", "უკანა ფარი", 2025, 2026)
        key = part_key(self.category.slug, added.name)
        path = landing_path(self.make.slug, self.model.slug, key, 2025)
        self.assertNotIn(path, before)
        self.assertIn(path, {row["loc"] for row in collection_sitemap_entries()})
        self.assertEqual(resolve_landing(path)["seo"]["canonical"], path)

    def test_seo_exclusions_and_deactivation_remove_sitemap_entries(self):
        self.category.seo_noindex = True
        self.category.save()
        self.assertTrue(resolve_landing(self.path)["seo"]["noindex"])
        self.assertNotIn(self.path, {row["loc"] for row in collection_sitemap_entries()})
        self.make.is_active = False
        self.make.save()
        self.assertEqual(self.client.post(reverse("get-current-content"), {"catalog_path": self.path}, format="json").status_code, 404)

    def test_sitemap_contains_real_pages_without_visual_navigation_payload(self):
        entries = collection_sitemap_entries()
        locs = {row["loc"] for row in entries}
        self.assertIn(self.path, locs)
        self.assertEqual(len(locs), len(entries))
        self.assertTrue(all("?" not in loc and "/parts/" in loc for loc in locs))
        response = self.client.get(reverse("catalog-product-list"), {"make": self.make.slug, "model": self.model.slug,
                                                                    "part": self.part, "year": 2010, "min_price": 999})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 0)
        self.assertNotIn("seo_navigation", response.data)
        self.assertIn(self.path, {row["loc"] for row in collection_sitemap_entries()})

    def test_engine_inactive_fitment_is_not_a_landing_and_unknown_part_is_rejected(self):
        engine = VehicleEngine.objects.create(model=self.model, name="inactive", slug="collection-inactive", is_active=False)
        ProductFitment.objects.create(product=self.old, vehicle_model=self.model, engine=engine, year_from=1990, year_to=1991)
        self.assertNotIn(1990, collection_inventory()["groups"][(self.make.slug, self.model.slug, self.part)]["years"])
        response = self.client.get(reverse("catalog-product-list"), {"part": "made-up"})
        self.assertEqual(response.status_code, 400)

    @override_settings(CACHE_ENABLED=True, CACHE_TTL_CATALOG_VEHICLES=3600,
                       CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache",
                                           "LOCATION": "collection-invalidation-tests"}})
    def test_admin_save_invalidates_inventory_without_waiting_for_cache_expiry(self):
        self.assertNotIn("cached-new-part", collection_inventory()["parts"])
        with self.captureOnCommitCallbacks(execute=True):
            added = self.product("COLLECTION-CACHE", "ახალი განსხვავებული ნაწილი", 2027, 2027)
        key = part_key(self.category.slug, added.name)
        self.assertIn(key, collection_inventory()["parts"])
        self.assertIn(2027, collection_inventory()["groups"][(self.make.slug, self.model.slug, key)]["years"])

    def test_disjoint_ranges_and_overlapping_fitments_do_not_create_gaps_or_duplicates(self):
        ProductFitment.objects.create(product=self.old, vehicle_model=self.model, year_from=2025, year_to=2026)
        ProductFitment.objects.create(product=self.old, vehicle_model=self.model, year_from=2009, year_to=2011)
        years = collection_inventory()["groups"][(self.make.slug, self.model.slug, self.part)]["years"]
        self.assertNotIn(2020, years)
        self.assertEqual(years[2010], {self.old.id, self.right.id})
        self.assertEqual(years[2025], {self.old.id})

    def test_grouping_only_removes_side_and_preserves_trim_information(self):
        self.assertEqual(part_key("lights", "წინა ფარი (მარცხენა)"), part_key("lights", "წინა ფარი (RH)"))
        self.assertNotEqual(part_key("lights", "წინა ფარი LED"), part_key("lights", "წინა ფარი"))

    @cached_catalog
    def test_rename_redirects_only_complete_groups_and_skips_intermediate_names(self):
        base = landing_path(self.make.slug, self.model.slug, self.part)
        self.assertIsNone(resolve_landing(self.path)["canonical_path"])
        for name in ("ახალი ფარი", "ბოლო ფარი"):
            with self.captureOnCommitCallbacks(execute=True):
                self.old.name = name + " (LH)"
                self.old.save(update_fields=["name"])
            if name == "ახალი ფარი":
                self.assertIsNone(resolve_landing(self.path)["canonical_path"])
            else:
                with self.assertRaises(Http404):
                    resolve_landing(self.path)
            with self.captureOnCommitCallbacks(execute=True):
                self.right.name = name + " (RH)"
                self.right.save()
            target = landing_path(self.make.slug, self.model.slug, part_key(self.category.slug, name), 2010)
            payload = resolve_landing(self.path)
            self.assertEqual(payload["canonical_path"], target)
            self.assertEqual(payload["seo"]["canonical"], target)
            self.assertIsNone(resolve_landing(target)["canonical_path"])
            self.assertIsNone(resolve_landing(base)["canonical_path"])
        with self.captureOnCommitCallbacks(execute=True):
            self.old.status = "archived"
            self.old.save()
        with self.assertRaises(Http404):
            resolve_landing(self.path)

    def test_historical_alias_is_scoped_to_model_year_and_exact_skus(self):
        old = landing_path(self.make.slug, self.model.slug, "legacy-0123456789ab", 2010)
        alias = CollectionAlias.objects.create(path=unquote(old), skus=[self.old.internal_sku, self.right.internal_sku])
        response = self.client.post(reverse("get-current-content"), {"catalog_path": old}, format="json")
        self.assertEqual(response.data["canonical_path"], self.path)
        self.assertNotIn(old, {row["loc"] for row in collection_sitemap_entries()})
        for wrong in (old.replace("2010", "2011"), old.replace("forester", "outback")):
            with self.assertRaises(Http404):
                resolve_landing(wrong)
        self.category.seo_noindex = True
        self.category.save()
        with self.assertRaises(Http404):
            resolve_landing(old)
        self.category.seo_noindex = False
        self.category.save()
        alias.skus = [self.old.internal_sku]
        alias.save()
        with self.assertRaises(Http404):
            resolve_landing(old)

    def test_model_level_alias_and_unchanged_side_label(self):
        old = part_key(self.category.slug, self.bracket.name)
        path = landing_path(self.make.slug, self.model.slug, old)
        self.bracket.name = "წინა ფარის სალასკა მარცხენა"
        self.bracket.save()
        self.assertFalse(CollectionAlias.objects.filter(path=unquote(path)).exists())
        self.bracket.name = "ფარის სამაგრი"
        self.bracket.save()
        self.assertEqual(resolve_landing(path)["canonical_path"], landing_path(
            self.make.slug, self.model.slug, part_key(self.category.slug, self.bracket.name)))

    def test_configured_model_publication_and_component_gates_remain_authoritative(self):
        from pages.models import VehicleModelPage
        page = Page.objects.create(name="Forester", slug="collection-forester-page", seo_noindex=False)
        meta = VehicleModelPage.objects.create(page=page, vehicle_model=self.model, is_published=True)
        # A configured but disabled/empty model landing cannot publish collections.
        self.assertEqual(self.client.post(reverse("get-current-content"), {"catalog_path": self.path}, format="json").status_code, 404)
        component = Component.objects.create(page=page, component_type=ComponentType.objects.get(name="ProductCatalog"), enabled=True)
        self.assertEqual(resolve_landing(self.path)["seo"]["noindex"], False)
        component.enabled = False
        component.save()
        self.assertNotIn(self.path, {row["loc"] for row in collection_sitemap_entries()})
