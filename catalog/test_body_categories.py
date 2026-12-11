import json
from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APITestCase

from catalog.category_classification import BODY_CHILDREN, BODY_ROOT, COOLING_ROOT, ENGINE_ROOT, EXTERIOR_ROOT, suggest_body_category
from catalog.collection_pages import collection_sitemap_entries, landing_path, part_key, resolve_landing
from catalog.models import Category, Product, ProductFitment, VehicleMake, VehicleModel
from pages.models import Page, Component, ComponentType


@override_settings(CACHE_ENABLED=False, SECURE_SSL_REDIRECT=False)
class BodyCategoryTests(APITestCase):
    def setUp(self):
        self.body, _ = Category.objects.get_or_create(slug=BODY_ROOT, defaults={"name": "ძარის ნაწილები"})
        self.cooling, _ = Category.objects.get_or_create(slug=COOLING_ROOT, defaults={"name": "რადიატორები და გაგრილება"})
        self.engine, _ = Category.objects.get_or_create(slug=ENGINE_ROOT, defaults={"name": "ძრავები და ფილტრები"})
        exterior, _ = Category.objects.get_or_create(slug=EXTERIOR_ROOT, defaults={"name": "ვიზუალის ნაწილები"})
        self.bumper_details, _ = Category.objects.get_or_create(slug="bamperis-detalebi", defaults={"name": "ბამპერის დეტალები", "parent": exterior})
        self.other = Category.objects.create(name="Other family", slug="body-test-other")

    def product(self, suffix, name, **overrides):
        values = {"category": self.body, "sku": f"BODY-{suffix}", "internal_sku": f"FD-99-BODY-{suffix}",
                  "slug": f"body-test-{suffix.lower()}", "name": name, "status": "published", "price": 60,
                  "stock_qty": 9, "manufacturer_part_number": ""}
        values.update(overrides)
        return Product.objects.create(**values)

    def preview(self):
        output = StringIO()
        call_command("organize_body_categories", stdout=output)
        return json.loads(output.getvalue())

    def test_every_approved_family_and_assembly_accessory_boundaries(self):
        cases = {
            "კაპოტის პეტლი (LH)": "kapotis-anjamebi-da-saketebi",
            "კაპოტის ჯოხის თავი": "kapotis-anjamebi-da-saketebi",
            "კაპოტის საკეტი ენა": "kapotis-anjamebi-da-saketebi",
            "პადკრილნიკი (RH)": "padkrilnikebi-da-shida-safarebi",
            "წინა კრილოს სალასკა": "dzaris-samagrebi-da-breketebi",
            "წინა ბამპერის სენსორის შიდა სამაგრი": "dzaris-samagrebi-da-breketebi",
            "ეკრანის ქვედა ბრეკეტი": "ekranebi-da-mati-detalebi",
            "ზედა ეკრანი": "ekranebi-da-mati-detalebi",
            "წინა ბალკა - OEM ალუმინი": "balkebi",
            "მატორის დამცავი უკანა": "dzravis-damtsavebi",
            "წინა ძრავის დამცავი": "dzravis-damtsavebi",
            "ჰაერის შუა შემშვები": "haeris-mimmartvelebi-da-shemkrebi",
            "ჰაერის მიმმართველი": "haeris-mimmartvelebi-da-shemkrebi",
            "აირბეგის ხუფი": "salonisa-da-sabargulis-detalebi", "საბარგულის ყუთი": "salonisa-da-sabargulis-detalebi",
            "ჰაერის ფილტრის წინა ხუფი": ENGINE_ROOT,
            "უცნობი დეტალი": None,
        }
        for name, expected in cases.items():
            with self.subTest(name=name):
                self.assertEqual(suggest_body_category(name), expected)

    def test_cooling_parts_are_excluded_without_guessing_decorative_diffusers(self):
        cases = [("წყლის ავზი", ""), ("ჟალუზი", "52811FN10A"),
                 ("ჰაერის შემკრების ჟალუზი მატორჩიკით", "1076732-00-H"),
                 ("დიფუზორი (11 ფრთა)", ""), ("დიფუზორის ჩარჩო (9 ფრთა)", ""),
                 ("დიფუზორის ჩარჩო", "1077084-00-D")]
        for name, oem in cases:
            self.assertEqual(suggest_body_category(name, oem), COOLING_ROOT)
        self.assertIsNone(suggest_body_category("უკანა ბამპერის დიფუზორი"))
        self.assertEqual(suggest_body_category("წყლის შემკრები საქარე მინის"), "padkrilnikebi-da-shida-safarebi")

    def test_category_only_commit_preserves_sku_and_drafts_and_is_idempotent(self):
        hood = self.product("HINGE", "კაპოტის პეტლი", internal_sku="FD-01-WRONG-OLD-SERIES")
        draft = self.product("DRAFT", "პადკრილნიკი", status="draft")
        water = self.product("WATER", "წყლის ავზი")
        fan = self.product("FAN", "დიფუზორი (11 ფრთა)")
        unknown = self.product("REVIEW", "უცნობი დეტალი")
        archived = self.product("OLD", "წინა ბალკა", status="archived")
        other = self.product("OTHER", "კაპოტის პეტლი", category=self.other)
        manual_category = Category.objects.create(name="Editorial child", slug="body-test-editorial", parent=self.body)
        manual = self.product("MANUAL", "წინა ბალკა", category=manual_category)
        before = list(Product.objects.order_by("pk").values())
        plan = self.preview()
        self.assertEqual(list(Product.objects.order_by("pk").values()), before)
        self.assertEqual(next(row for row in plan["products"] if row["id"] == hood.pk)["new_category"], "kapotis-anjamebi-da-saketebi")
        call_command("organize_body_categories", commit=True, expect_digest=plan["digest"], stdout=StringIO())
        after = list(Product.objects.order_by("pk").values())
        for a, b in zip(before, after):
            self.assertEqual({k: v for k, v in a.items() if k != "category_id"},
                             {k: v for k, v in b.items() if k != "category_id"})
        self.assertEqual(Category.objects.filter(parent=self.body).count(), len(BODY_CHILDREN) + 1)
        for product in (water, fan):
            product.refresh_from_db()
            self.assertEqual(product.category_id, self.cooling.pk)
        for product, category in ((unknown, self.body), (archived, self.body), (other, self.other), (manual, manual_category)):
            product.refresh_from_db()
            self.assertEqual(product.category_id, category.pk)
        draft.refresh_from_db()
        self.assertEqual(draft.status, "draft")
        remaining = self.preview()
        self.assertEqual(remaining["counts"], {"review": 1})
        call_command("organize_body_categories", commit=True, expect_digest=remaining["digest"], stdout=StringIO())
        self.assertEqual(list(Product.objects.order_by("pk").values()), after)

    def test_digest_changes_abort_before_creating_any_child(self):
        p = self.product("CHANGE", "წინა ბალკა")
        plan = self.preview()
        p.name = "კაპოტის პეტლი"
        p.save()
        count = Category.objects.count()
        with self.assertRaises(CommandError):
            call_command("organize_body_categories", commit=True, expect_digest=plan["digest"], stdout=StringIO())
        self.assertEqual(Category.objects.count(), count)
        p.refresh_from_db()
        self.assertEqual(p.category_id, self.body.pk)

    def test_remaining_parts_use_confirmed_destinations_without_renaming_product_or_urls(self):
        parts = [
            self.product("FILTER", "ჰაერის ფილტრის უკანა ხუფი"),
            self.product("FRONT", "წინა ბამპერის დამცავი", manufacturer_part_number="1084174-00-D"),
            self.product("REAR", "უკანა ბამპერის დამცავი", manufacturer_part_number="1135410-00-A"),
            self.product("HOOK", "წინა საბარგული ჩამკეტი", manufacturer_part_number="1116003-00-C"),
            self.product("COVER", "საბარგულის ხუფი", manufacturer_part_number="1095858-00-D"),
            self.product("AIRBAG", "აირბეგის ხუფი"),
            self.product("MUD", "ბრიზგავიკი (LH)"),
            self.product("COWL", "წყლის შემკრები საქარე მინის", manufacturer_part_number="1081675-00-B"),
        ]
        old_urls = [p.public_canonical_url for p in parts]
        old_fields = [(p.name, p.internal_sku, p.price, p.collection_namespace) for p in parts]
        plan = self.preview()
        call_command("organize_body_categories", commit=True, expect_digest=plan["digest"], stdout=StringIO())
        for p in parts:
            p.refresh_from_db()
        self.assertEqual([p.public_canonical_url for p in parts], old_urls)
        self.assertEqual([(p.name, p.internal_sku, p.price, p.collection_namespace) for p in parts], old_fields)
        self.assertEqual([p.category.slug for p in parts], [ENGINE_ROOT, "bamperis-detalebi", "bamperis-detalebi",
                         "salonisa-da-sabargulis-detalebi", "salonisa-da-sabargulis-detalebi", "salonisa-da-sabargulis-detalebi",
                         "padkrilnikebi-da-shida-safarebi", "padkrilnikebi-da-shida-safarebi"])
        self.assertEqual(self.preview()["products"], [])

    def test_existing_cover_category_is_renamed_in_place_and_custom_seo_survives(self):
        category = Category.objects.create(parent=self.body, slug="padkrilnikebi-da-shida-safarebi",
                                          name="პადკრილნიკები და შიდა საფარები",
                                          seo_title="Custom editorial SEO title", seo_description="Custom editorial description")
        original_pk = category.pk
        self.product("MUD", "ბრიზგავიკი")
        plan = self.preview()
        self.assertEqual(plan["metadata_changes"][0]["fields"], {"name": "ძარის საფარები და დამცავები"})
        call_command("organize_body_categories", commit=True, expect_digest=plan["digest"], stdout=StringIO())
        category.refresh_from_db()
        self.assertEqual(category.pk, original_pk)
        self.assertEqual(category.slug, "padkrilnikebi-da-shida-safarebi")
        self.assertEqual(category.name, "ძარის საფარები და დამცავები")
        self.assertEqual(category.seo_title, "Custom editorial SEO title")
        self.assertEqual(category.seo_description, "Custom editorial description")
        self.assertEqual(self.preview()["metadata_changes"], [])

    def test_missing_cooling_destination_aborts_everything(self):
        self.product("TANK", "წყლის ავზი")
        self.cooling.delete()
        with self.assertRaises(CommandError):
            self.preview()
        self.assertEqual(Category.objects.filter(parent=self.body).count(), 0)

    def test_part_urls_and_real_year_filters_survive_body_and_cooling_moves(self):
        hinge = self.product("URL", "კაპოტის პეტლი")
        water = self.product("URL-WATER", "წყლის ავზი")
        make = VehicleMake.objects.create(name="Body test make", slug="body-test-make")
        model = VehicleModel.objects.create(name="Body test model", slug="body-test-model", make=make)
        for product in (hinge, water):
            ProductFitment.objects.create(product=product, vehicle_model=model, year_from=2010, year_to=2012)
        page, _ = Page.objects.get_or_create(slug="catalog", defaults={"name": "Catalog"})
        page.seo_noindex = False
        page.save()
        kind, _ = ComponentType.objects.get_or_create(name="ProductCatalog")
        Component.objects.get_or_create(page=page, component_type=kind, defaults={"enabled": True})
        paths = [landing_path(make.slug, model.slug, part_key(self.body.slug, p.name), 2010) for p in (hinge, water)]
        plan = self.preview()
        call_command("organize_body_categories", commit=True, expect_digest=plan["digest"], stdout=StringIO())
        for path in paths:
            self.assertEqual(resolve_landing(path)["seo"]["canonical"], path)
            self.assertIn(path, {row["loc"] for row in collection_sitemap_entries()})
        child = Category.objects.get(slug="kapotis-anjamebi-da-saketebi")
        detail = self.client.get(reverse("catalog-category-detail", args=[child.slug]))
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.data["product_count"], 1)
        self.assertEqual(detail.data["ancestors"][-1]["slug"], self.body.slug)
        result = self.client.get(reverse("catalog-product-list"), {"category": self.body.slug, "make": make.slug, "model": model.slug, "year": 2010})
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.data["count"], 1)
        self.assertEqual(result.data["results"][0]["id"], hinge.pk)
