from io import BytesIO, StringIO
from tempfile import TemporaryDirectory

from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.core.management.base import CommandError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APITestCase

from catalog.models import Category, Product, ProductFitment, VehicleEngine, VehicleMake, VehicleModel
from pages.models import Component, ComponentType, ContentItem, Page, VehicleMakePage, VehicleModelImage, VehicleModelPage
from pages.vehicle_pages import vehicle_make_models


def cached_vehicle(test):
    backend = "django.core.cache.backends.locmem.LocMemCache"
    return override_settings(CACHE_ENABLED=True, CACHES={
        "default": {"BACKEND": backend, "LOCATION": test.__name__},
        "throttling": {"BACKEND": backend, "LOCATION": "throttle-" + test.__name__},
    })(test)


@override_settings(CACHE_ENABLED=False)
class VehicleMakePageTests(APITestCase):
    def setUp(self):
        self.make, _ = VehicleMake.objects.get_or_create(slug="subaru", defaults={"name": "Subaru"})
        self.model = VehicleModel.objects.create(make=self.make, name="Forester", slug="forester")
        self.category = Category.objects.create(name="Landing test", slug="landing-test")
        self.product = Product.objects.create(
            category=self.category, name="Test mirror", slug="landing-mirror", sku="LANDING-1",
            internal_sku="FD-99-9001", status="published", price="100.00",
        )
        self.fitment = ProductFitment.objects.create(
            product=self.product, vehicle_model=self.model, year_from=2019, year_to=2021,
        )
        self.item = ContentItem.objects.get(content__name="vehicle_brand_cards", slug="subaru")
        self.route = Page.objects.create(name="Vehicles", slug="vehicles", show_in_menu=False, seo_noindex=False)
        component_type = ComponentType.objects.get(name="VehicleBrandSwiper")
        self.component = Component.objects.create(
            page=self.route, content=self.item.content, component_type=component_type, enabled=True,
        )
        self.landing = VehicleMakePage.objects.create(
            content_item=self.item, route_page=self.route, vehicle_make=self.make,
            is_published=True, seo_noindex=False,
        )
        self.url = reverse("get-current-content")
        self.path = f"/vehicles/{self.item.pk}-subaru"

    def post(self, **values):
        payload = {"slug": "vehicles", "single_id": self.item.pk, "single_slug": "subaru"}
        payload.update(values)
        return self.client.post(self.url, payload, format="json")

    def data(self, response):
        return next(iter(response.data["secondary"].values()))

    def test_vehicle_editorial_seo_has_separate_locales(self):
        self.landing.seo_title_en = "Shop Subaru"
        self.landing.save()
        make = self.data(self.post())["data"]["vehicle"]
        self.assertEqual(make["listing_seo"]["en"]["title"], "Shop Subaru")
        page = self.prepare_model_page().page
        page.seo_description_ru = "Детали для Forester"
        page.save()
        response = self.client.post(self.url, {"slug": page.slug}, format="json")
        model = self.data(response)["data"]["vehicle_model"]
        self.assertEqual(model["listing_seo"]["ru"]["description"], page.seo_description_ru)
        self.assertEqual(model["listing_seo"]["ka"]["title"], page.seo_title)

    def test_existing_cms_envelope_inner_component_and_catalog_contract(self):
        response = self.post()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.data(response)["conf"]["componentName"], "VehicleMakeInner")
        vehicle = self.data(response)["data"]["vehicle"]
        self.assertEqual(vehicle["make"]["slug"], "subaru")
        self.assertEqual(vehicle["models"], [{
            "id": self.model.pk, "name": "Forester", "slug": "forester",
            "years": [2021, 2020, 2019], "product_count": 1,
            "image_url": None, "url": None,
            "catalog_url": "/catalog?make=subaru&model=forester",
        }])
        self.assertEqual(vehicle["breadcrumbs"][-1], {"name": "Subaru", "url": self.path})
        self.assertEqual(response.data["seo"]["canonical"], self.path)
        self.assertEqual(response.data["seo"]["title"], "Subaru — ავტონაწილები | FlexDrive")
        self.assertTrue(response.data["seo"]["description"].startswith("Subaru — ავტონაწილები"))
        self.assertFalse(response.data["seo"]["noindex"])
        self.assertIsNone(response.data["canonical_path"])
        self.assertNotIn("supplier_price", str(vehicle))

    def prepare_model_page(self, **kwargs):
        call_command("prepare_subaru_model_pages", publish_preview=True, stdout=StringIO(), **kwargs)
        return VehicleModelPage.objects.select_related("page").get(vehicle_model=self.model)

    def test_other_make_uses_same_flow_and_keeps_same_named_models_separate(self):
        subaru_page = self.prepare_model_page()
        subaru_before = Page.objects.filter(pk=subaru_page.page_id).values().get()
        make, _ = VehicleMake.objects.get_or_create(slug="toyota", defaults={"name": "Toyota"})
        model = VehicleModel.objects.create(make=make, name="Forester", slug="forester")
        product = Product.objects.create(category=self.category, name="Toyota mirror", slug="toyota-mirror",
            sku="MODEL-TOYOTA", internal_sku="FD-99-9004", status="published", price="120.00")
        ProductFitment.objects.create(product=product, vehicle_model=model, year_from=2008, year_to=2026)
        VehicleModelImage.objects.create(vehicle_model=model, image="vehicles/models/toyota.webp")
        fitments_before = list(ProductFitment.objects.order_by("pk").values())
        call_command("prepare_vehicle_make_page", "toyota", stdout=StringIO())
        make_page = VehicleMakePage.objects.get(vehicle_make=make)
        make_page.is_published = True
        make_page.save(update_fields=["is_published"])
        call_command("prepare_vehicle_model_pages", "toyota", publish_preview=True, stdout=StringIO())
        landing = VehicleModelPage.objects.select_related("page").get(vehicle_model=model)
        landing.page.seo_description = "Reviewed Toyota description"
        landing.page.save(update_fields=["seo_description"])
        call_command("prepare_vehicle_model_pages", "toyota", publish_preview=True, stdout=StringIO())
        landing.page.refresh_from_db()
        self.assertEqual(landing.page.seo_description, "Reviewed Toyota description")
        self.assertTrue(landing.page.seo_noindex)
        make_response = self.post(single_id=make_page.content_item_id, single_slug="toyota")
        self.assertEqual(make_response.status_code, 200)
        vehicle = self.data(make_response)["data"]["vehicle"]
        self.assertEqual([card["id"] for card in vehicle["models"]], [model.id])
        self.assertEqual(vehicle["models"][0]["url"], "/toyota-forester")
        self.assertTrue(vehicle["models"][0]["image_url"].endswith("/vehicles/models/toyota.webp"))
        response = self.client.post(self.url, {"slug": "toyota-forester"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["seo"]["canonical"], "/toyota-forester")
        context = self.data(response)["data"]["vehicle_model"]
        self.assertEqual(context["make"]["slug"], "toyota")
        self.assertEqual(context["model"]["slug"], "forester")
        self.assertEqual(context["breadcrumbs"][-2]["url"], f"/vehicles/{make_page.content_item_id}-toyota")
        for make_slug, expected_id in [("toyota", product.id), ("subaru", self.product.id)]:
            result = self.client.get(reverse("catalog-product-list"), {"make": make_slug, "model": "forester"})
            self.assertEqual([p["id"] for p in result.data["results"]], [expected_id])
        self.assertEqual(Page.objects.filter(pk=subaru_page.page_id).values().get(), subaru_before)
        self.assertEqual(list(ProductFitment.objects.order_by("pk").values()), fitments_before)
        self.assertEqual(VehicleModelPage.objects.count(), 2)

    def test_generic_model_prepare_rejects_empty_inactive_unknown_and_route_collision(self):
        with self.assertRaises(CommandError):
            call_command("prepare_vehicle_model_pages", "unknown-make", stdout=StringIO())
        self.make.is_active = False
        self.make.save(update_fields=["is_active"])
        with self.assertRaises(CommandError):
            call_command("prepare_vehicle_model_pages", "subaru", stdout=StringIO())
        self.make.is_active = True
        self.make.save(update_fields=["is_active"])
        self.product.status = "archived"
        self.product.save(update_fields=["status"])
        with self.assertRaises(CommandError):
            call_command("prepare_vehicle_model_pages", "subaru", stdout=StringIO())
        self.product.status = "published"
        self.product.save(update_fields=["status"])
        collision = Page.objects.create(name="Unrelated", slug="subaru-forester")
        before = Page.objects.filter(pk=collision.pk).values().get()
        with self.assertRaises(CommandError):
            call_command("prepare_vehicle_model_pages", "subaru", stdout=StringIO())
        self.assertEqual(Page.objects.filter(pk=collision.pk).values().get(), before)
        self.assertFalse(VehicleModelPage.objects.exists())
        with override_settings(APP_ENV="production"), self.assertRaises(CommandError):
            call_command("prepare_vehicle_model_pages", "subaru", stdout=StringIO())

    def test_model_page_uses_existing_catalog_and_own_cms_seo(self):
        landing = self.prepare_model_page()
        response = self.client.post(self.url, {"slug": landing.page.slug}, format="json")
        self.assertEqual(response.status_code, 200)
        component = self.data(response)
        self.assertEqual(component["conf"]["componentName"], "ProductCatalog")
        self.assertEqual(component["data"]["title"], "Subaru Forester — ავტონაწილები")
        self.assertEqual(response.data["seo"]["title"], "Subaru Forester — ავტონაწილები | FlexDrive")
        context = component["data"]["vehicle_model"]
        self.assertEqual(context["make"]["slug"], "subaru")
        self.assertEqual(context["model"]["slug"], "forester")
        self.assertEqual(context["url"], "/subaru-forester")
        self.assertEqual([b["name"] for b in context["breadcrumbs"]], ["მთავარი", "კატალოგი", "Subaru", "Subaru Forester"])
        self.assertEqual(response.data["seo"]["canonical"], "/subaru-forester")
        self.assertTrue(response.data["seo"]["noindex"])
        vehicle = self.data(self.post())["data"]["vehicle"]
        self.assertNotIn("periods", vehicle)
        self.assertEqual(vehicle["models"][0]["url"], "/subaru-forester")

    def test_model_all_years_and_original_exact_year_filters_do_not_mix_models(self):
        old = Product.objects.create(category=self.category, name="Old mirror", slug="old-mirror",
            sku="MODEL-OLD", internal_sku="FD-99-9002", status="published", price="90.00")
        ProductFitment.objects.create(product=old, vehicle_model=self.model, year_from=2008, year_to=2012)
        other = VehicleModel.objects.create(make=self.make, name="Outback", slug="outback")
        foreign = Product.objects.create(category=self.category, name="Other mirror", slug="other-mirror",
            sku="MODEL-OTHER", internal_sku="FD-99-9003", status="published", price="80.00")
        ProductFitment.objects.create(product=foreign, vehicle_model=other, year_from=2008, year_to=2021)
        url = reverse("catalog-product-list")
        params = {"make": "subaru", "model": "forester"}
        result = self.client.get(url, params)
        self.assertEqual(result.data["count"], 2)
        self.assertEqual({p["id"] for p in result.data["results"]}, {old.id, self.product.id})
        for year, product in [(2008, old), (2020, self.product)]:
            result = self.client.get(url, {**params, "year": year, "q": "mirror", "category": self.category.slug, "ordering": "price_asc"})
            self.assertEqual([p["id"] for p in result.data["results"]], [product.id])

    @cached_vehicle
    def test_model_draft_empty_and_disabled_guards_precede_cache_and_sitemap(self):
        cache.clear()
        self.addCleanup(cache.clear)
        landing = self.prepare_model_page()
        landing.page.seo_noindex = False
        landing.page.save(update_fields=["seo_noindex"])
        get = lambda: self.client.post(self.url, {"slug": landing.page.slug}, format="json")
        locs = lambda: [x["loc"] for x in self.client.get(reverse("sitemap-entries")).data["entries"]]
        self.assertFalse(get().data["seo"]["noindex"])
        self.assertEqual(get().headers["X-Cache-Status"], "HIT")
        self.assertIn("/subaru-forester", locs())
        landing.is_published = False
        landing.save(update_fields=["is_published"])
        self.assertEqual(get().status_code, 404)
        self.assertNotIn("/subaru-forester", locs())
        self.assertIsNone(self.data(self.post())["data"]["vehicle"]["models"][0]["url"])
        landing.is_published = True
        landing.save(update_fields=["is_published"])
        landing.page.components.update(enabled=False)
        self.assertEqual(get().status_code, 404)
        self.assertNotIn("/subaru-forester", locs())
        landing.page.components.update(enabled=True)
        self.product.status = "archived"
        self.product.save(update_fields=["status"])
        self.assertEqual(get().status_code, 404)
        self.assertNotIn("/subaru-forester", locs())

    def test_model_prepare_preserves_editorial_fields_other_makes_and_fitments(self):
        before = list(ProductFitment.objects.values())
        landing = self.prepare_model_page()
        landing.page.seo_description = "Reviewed text"
        landing.page.save(update_fields=["seo_description"])
        self.prepare_model_page()
        landing.page.refresh_from_db()
        self.assertEqual(landing.page.seo_description, "Reviewed text")
        self.assertEqual(list(ProductFitment.objects.values()), before)
        self.assertEqual(VehicleModelPage.objects.count(), 1)
        with override_settings(APP_ENV="production"), self.assertRaises(CommandError):
            call_command("prepare_subaru_model_pages", stdout=StringIO())

    def test_model_copy_refresh_changes_only_exact_legacy_generated_fields(self):
        landing = self.prepare_model_page()
        old_title = "Subaru Forester-ის ავტონაწილები"
        old_description = "იპოვე Subaru Forester-ის ავტონაწილები FlexDrive-ზე. დააზუსტე გამოშვების წელი და კატეგორია შესაბამისი ნაწილების შესარჩევად."
        Page.objects.filter(pk=landing.page_id).update(name=old_title,
            seo_title=f"{old_title} | FlexDrive", seo_description=old_description)
        Component.objects.filter(page=landing.page, component_type__name="ProductCatalog").update(title=old_title)
        before = Page.objects.filter(pk=landing.page_id).values().get()
        self.prepare_model_page()
        after = Page.objects.filter(pk=landing.page_id).values().get()
        for field in before:
            if field not in {"name", "seo_title", "seo_description"}:
                self.assertEqual(before[field], after[field], field)
        self.assertEqual(after["name"], "Subaru Forester — ავტონაწილები")
        self.assertEqual(after["seo_title"], "Subaru Forester — ავტონაწილები | FlexDrive")
        self.assertNotIn("Forester-ის", after["seo_description"])
        component = Component.objects.get(page=landing.page, component_type__name="ProductCatalog")
        self.assertEqual(component.title, after["name"])
        Page.objects.filter(pk=landing.page_id).update(name="Custom heading", seo_title="Custom SEO", seo_description="Custom description")
        component.title = "Custom catalog title"
        component.save(update_fields=["title"])
        self.prepare_model_page()
        self.assertEqual(Page.objects.filter(pk=landing.page_id).values("name", "seo_title", "seo_description").get(), {
            "name": "Custom heading", "seo_title": "Custom SEO", "seo_description": "Custom description",
        })
        component.refresh_from_db()
        self.assertEqual(component.title, "Custom catalog title")

    def test_gaps_are_preserved_and_overlapping_fitments_do_not_duplicate_products(self):
        ProductFitment.objects.create(product=self.product, vehicle_model=self.model, year_from=2021, year_to=2023)
        ProductFitment.objects.create(product=self.product, vehicle_model=self.model, year_from=2025, year_to=2025)
        rows, count = vehicle_make_models(self.landing)
        self.assertEqual(rows[0]["years"], [2025, 2023, 2022, 2021, 2020, 2019])
        self.assertEqual(rows[0]["product_count"], 1)
        self.assertEqual(count, 1)

    def test_other_make_and_empty_inactive_models_are_excluded(self):
        other, _ = VehicleMake.objects.get_or_create(slug="toyota", defaults={"name": "Toyota"})
        foreign = VehicleModel.objects.create(make=other, name="Forester", slug="forester")
        ProductFitment.objects.create(product=self.product, vehicle_model=foreign, year_from=2010, year_to=2010)
        VehicleModel.objects.create(make=self.make, name="Empty", slug="empty")
        inactive = VehicleModel.objects.create(make=self.make, name="Inactive", slug="inactive", is_active=False)
        ProductFitment.objects.create(product=self.product, vehicle_model=inactive, year_from=2000, year_to=2000)
        rows, count = vehicle_make_models(self.landing)
        self.assertEqual([r["slug"] for r in rows], ["forester"])
        self.assertEqual(count, 1)

    def test_draft_archived_products_and_inactive_categories_are_not_public(self):
        for status in ("draft", "archived"):
            self.product.status = status
            self.product.save(update_fields=["status"])
            self.assertEqual(self.post().status_code, 404)
        self.product.status = "published"
        self.product.save(update_fields=["status"])
        self.category.is_active = False
        self.category.save(update_fields=["is_active"])
        self.assertEqual(self.post().status_code, 404)

    def test_draft_default_and_noindex_sitemap_gates(self):
        sitemap_url = reverse("sitemap-entries")
        locs = lambda: [x["loc"] for x in self.client.get(sitemap_url).data["entries"]]
        self.assertIn(self.path, locs())
        self.landing.seo_noindex = True
        self.landing.save(update_fields=["seo_noindex"])
        self.assertTrue(self.post().data["seo"]["noindex"])
        self.assertNotIn(self.path, locs())
        self.landing.seo_noindex = False
        self.landing.save(update_fields=["seo_noindex"])
        self.route.seo_noindex = True
        self.route.save(update_fields=["seo_noindex"])
        self.assertTrue(self.post().data["seo"]["noindex"])
        self.assertNotIn(self.path, locs())
        self.landing.is_published = False
        self.landing.save(update_fields=["is_published"])
        self.assertEqual(self.post().status_code, 404)
        self.assertNotIn(self.path, locs())
        self.assertFalse(VehicleMakePage._meta.get_field("is_published").default)
        self.assertTrue(VehicleMakePage._meta.get_field("seo_noindex").default)

    def test_wrong_prefix_and_old_slug_canonical(self):
        for prefix in ("main", "blogs", "vehicle_brand", "vehicles/extra", "invented"):
            self.assertEqual(self.post(slug=prefix).status_code, 404)
        old = self.post(single_slug="old-subaru")
        self.assertEqual(old.status_code, 200)
        self.assertEqual(old.data["canonical_path"], self.path)

    def test_homepage_keeps_existing_card_fields_and_all_brands(self):
        before = list(self.item.content.items.values_list("pk", "slug", "content_type", "singlePageRoute_id"))
        response = self.client.post(self.url, {"slug": "main"}, format="json")
        component = next(x for x in response.data["secondary"].values() if x["conf"]["componentName"] == "VehicleBrandSwiper")
        items = component["data"]["contentData"]["list"]
        subaru = next(x for x in items if x["id"] == self.item.pk)
        self.assertEqual(subaru["vehicle_page"]["url"], self.path)
        self.assertEqual(len(items), len(before))
        self.assertEqual(list(self.item.content.items.values_list("pk", "slug", "content_type", "singlePageRoute_id")), before)

    def test_mismatched_card_is_rejected_and_runtime_guard_handles_later_edits(self):
        self.landing.content_item = ContentItem.objects.get(content__name="vehicle_brand_cards", slug="toyota")
        with self.assertRaises(ValidationError):self.landing.full_clean()
        self.item.slug = "wrong"
        self.item.save(update_fields=["slug"])
        self.assertEqual(self.post().status_code, 404)

    def test_disabled_component_and_inactive_make_are_404(self):
        self.component.enabled = False
        self.component.save(update_fields=["enabled"])
        self.assertEqual(self.post().status_code, 404)
        self.component.enabled = True
        self.component.save(update_fields=["enabled"])
        self.make.is_active = False
        self.make.save(update_fields=["is_active"])
        self.assertEqual(self.post().status_code, 404)

    def test_inactive_engine_fitments_are_excluded(self):
        engine = VehicleEngine.objects.create(model=self.model, name="Test", slug="test", is_active=False)
        self.fitment.engine = engine
        self.fitment.save(update_fields=["engine"])
        self.assertEqual(self.post().status_code, 404)

    def test_model_photo_upload_is_optional_and_exposed_after_admin_save(self):
        from PIL import Image
        from catalog.admin import VehicleModelAdmin
        from pages.admin import VehicleModelImageInline
        from django.contrib import admin
        self.assertIn(VehicleModelImageInline, VehicleModelAdmin(VehicleModel, admin.site).get_inlines(None))
        with TemporaryDirectory() as directory, override_settings(MEDIA_ROOT=directory):
            image = BytesIO()
            Image.new("RGB", (24, 16), "white").save(image, format="PNG")
            photo = VehicleModelImage.objects.create(
                vehicle_model=self.model,
                image=SimpleUploadedFile("model.png", image.getvalue(), content_type="image/png"),
            )
            self.assertTrue(photo.image.name.endswith(".webp"))
            with Image.open(photo.image) as saved:
                self.assertLessEqual(saved.width, 960)
                self.assertLessEqual(saved.height, 640)
            url = self.data(self.post())["data"]["vehicle"]["models"][0]["image_url"]
            self.assertTrue(url.startswith("http://testserver/"))
            self.assertTrue(url.endswith(".webp"))

    @cached_vehicle
    def test_model_photo_metadata_edit_invalidates_landing_cache(self):
        cache.clear()
        self.addCleanup(cache.clear)
        self.post()
        self.assertEqual(self.post().headers["X-Cache-Status"], "HIT")
        with self.captureOnCommitCallbacks(execute=True):
            VehicleModelImage.objects.create(vehicle_model=self.model)
        self.assertEqual(self.post().headers["X-Cache-Status"], "MISS")

    def test_prepare_command_is_idempotent_and_does_not_publish(self):
        self.landing.delete()
        output = StringIO()
        call_command("prepare_vehicle_make_page", "subaru", stdout=output)
        landing = VehicleMakePage.objects.get(vehicle_make=self.make)
        self.assertFalse(landing.is_published)
        self.assertTrue(landing.seo_noindex)
        call_command("prepare_vehicle_make_page", "subaru", stdout=output)
        self.assertEqual(VehicleMakePage.objects.filter(vehicle_make=self.make).count(), 1)
        self.assertEqual(self.post().status_code, 404)

    def test_make_copy_refresh_preserves_editorial_content_and_page_controls(self):
        VehicleMakePage.objects.filter(pk=self.landing.pk).update(
            seo_title="Subaru-ს ავტონაწილები | FlexDrive", seo_description="",
        )
        before = VehicleMakePage.objects.filter(pk=self.landing.pk).values().get()
        card_before = ContentItem.objects.filter(pk=self.item.pk).values().get()
        call_command("prepare_vehicle_make_page", "subaru", stdout=StringIO())
        after = VehicleMakePage.objects.filter(pk=self.landing.pk).values().get()
        self.assertEqual(after["seo_title"], "Subaru — ავტონაწილები | FlexDrive")
        self.assertTrue(after["seo_description"].startswith("Subaru — ავტონაწილები"))
        for field in before:
            if field not in {"seo_title", "seo_description", "updated_at"}:
                self.assertEqual(before[field], after[field], field)
        self.assertEqual(ContentItem.objects.filter(pk=self.item.pk).values().get(), card_before)
        VehicleMakePage.objects.filter(pk=self.landing.pk).update(seo_title="Custom title", seo_description="Custom description")
        call_command("prepare_vehicle_make_page", "subaru", stdout=StringIO())
        seo = self.post().data["seo"]
        self.assertEqual(seo["title"], "Custom title")
        self.assertEqual(seo["description"], "Custom description")

    @override_settings(APP_ENV="production")
    def test_local_prepare_command_rejects_production(self):
        with self.assertRaises(CommandError):
            call_command("prepare_vehicle_make_page", "subaru", stdout=StringIO())

    @cached_vehicle
    def test_cache_separation_invalidation_bulk_sync_and_draft_revalidation(self):
        cache.clear()
        self.addCleanup(cache.clear)
        self.assertEqual(self.post().headers["X-Cache-Status"], "MISS")
        self.assertEqual(self.post().headers["X-Cache-Status"], "HIT")
        toyota, _ = VehicleMake.objects.get_or_create(slug="toyota", defaults={"name": "Toyota"})
        model = VehicleModel.objects.create(make=toyota, name="RAV4", slug="rav4")
        ProductFitment.objects.create(product=self.product, vehicle_model=model, year_from=2020, year_to=2020)
        card = ContentItem.objects.get(content__name="vehicle_brand_cards", slug="toyota")
        VehicleMakePage.objects.create(content_item=card, vehicle_make=toyota, route_page=self.route, is_published=True)
        other = self.post(single_id=card.pk, single_slug="toyota")
        self.assertEqual(self.data(other)["data"]["vehicle"]["make"]["slug"], "toyota")
        self.assertEqual(self.data(self.post())["data"]["vehicle"]["make"]["slug"], "subaru")
        with self.captureOnCommitCallbacks(execute=True):
            self.fitment.year_to = 2022
            self.fitment.save(update_fields=["year_to"])
        response = self.post()
        self.assertEqual(response.headers["X-Cache-Status"], "MISS")
        self.assertEqual(self.data(response)["data"]["vehicle"]["models"][0]["years"][0], 2022)
        # Bulk supplier updates bypass model signals but use this existing hook.
        ProductFitment.objects.filter(pk=self.fitment.pk).update(year_to=2023)
        from catalog.crossmotors_import import _invalidate_import_caches
        _invalidate_import_caches()
        self.assertEqual(self.data(self.post())["data"]["vehicle"]["models"][0]["years"][0], 2023)
        # An old successful response can never expose an unpublished page.
        VehicleMakePage.objects.filter(pk=self.landing.pk).update(is_published=False)
        self.assertEqual(self.post().status_code, 404)
