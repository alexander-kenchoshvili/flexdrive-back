import importlib
import json
from io import StringIO
from django.contrib.admin.sites import AdminSite
from django.test import RequestFactory

from django.apps import apps
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APITestCase

from catalog.category_classification import suggest_exterior_category
from catalog.admin import ProductAdmin
from catalog.category_tree import CategoryTree
from catalog.collection_pages import collection_sitemap_entries, landing_path, part_key, resolve_landing
from catalog.internal_skus import assign_admin_sku
from catalog.models import Category, Product, ProductFitment, SkuSequence, VehicleMake, VehicleModel
from pages.models import Page, Component, ComponentType


@override_settings(CACHE_ENABLED=False, SECURE_SSL_REDIRECT=False)
class CategoryHierarchyTests(APITestCase):
    def setUp(self):
        self.root, _ = Category.objects.get_or_create(slug="bamperebi-da-tskhaurebi", defaults={"name": "ვიზუალის ნაწილები"})
        self.child = Category.objects.create(parent=self.root, name="Test bumpers", slug="tree-bumpers")
        self.grandchild = Category.objects.create(parent=self.child, name="Test nested", slug="tree-nested")
        self.other = Category.objects.create(name="Other", slug="tree-other")
        self.a = self.product("A", self.root)
        self.b = self.product("B", self.child)
        self.c = self.product("C", self.grandchild)
        self.draft = self.product("D", self.child, status="draft")

    def product(self, suffix, category, status="published", name="წინა ბამპერი"):
        return Product.objects.create(category=category, name=name, sku=f"TREE-{suffix}",
                                      internal_sku=f"FD-04-TREE-{suffix}", slug=f"tree-{suffix.lower()}",
                                      status=status, price=100, stock_qty=7)

    def listing(self, **query):
        response = self.client.get(reverse("catalog-product-list"), query)
        self.assertEqual(response.status_code, 200, response.data)
        return response.data

    def test_parent_child_multi_selection_and_intersection_deduplicate(self):
        self.assertEqual(self.listing(category=self.root.slug)["count"], 3)
        self.assertEqual(self.listing(category=self.child.pk)["count"], 2)
        self.assertEqual(self.listing(categories=f"{self.root.slug},{self.child.slug}")["count"], 3)
        self.assertEqual(self.listing(category=self.root.slug, categories=self.grandchild.slug)["count"], 1)
        self.assertEqual(self.listing(category=self.root.slug, q=self.b.internal_sku)["count"], 1)
        self.assertEqual(self.listing(category=self.root.slug, min_price=101)["count"], 0)
        suggestions = self.client.get(reverse("catalog-product-suggestions"), {"q": "ბამპერი", "categories": self.root.slug})
        self.assertEqual(suggestions.status_code, 200)

    def test_category_seo_is_independent_of_catalog_subtitle(self):
        item = self.child
        item.catalog_subtitle = "Visible"
        item.seo_description = "Search only"
        item.seo_title_en = "English SEO"
        item.catalog_translations = {"en": {"name": "Body", "published": True, "description": "Body parts"}}
        item.save()
        path = reverse("catalog-category-detail", args=[item.slug])
        ka = self.client.get(path).data
        en = self.client.get(path, {"locale": "en"}).data
        self.assertEqual(ka["catalog_subtitle"], "Visible")
        self.assertEqual(ka["listing_seo"]["ka"]["description"], "Search only")
        self.assertEqual(en["seo"]["title"], "English SEO")
        self.assertEqual(en["catalog_subtitle"], "Body parts")
        self.assertEqual(en["name"], "Body")

    def test_aggregate_counts_ancestors_facets_and_sitemap(self):
        counts, _ = CategoryTree().totals()
        self.assertEqual(counts[self.root.pk], 3)
        data = self.client.get(reverse("catalog-category-detail", args=[self.grandchild.slug])).data
        self.assertEqual([row["id"] for row in data["ancestors"]], [self.root.pk, self.child.pk])
        self.assertEqual(data["product_count"], 1)
        self.a.delete()  # Root must stay listed/indexable when it has only child products.
        rows = self.client.get(reverse("catalog-category-list")).data
        self.assertEqual(next(row for row in rows if row["id"] == self.root.pk)["product_count"], 2)
        facets = self.listing(category=self.root.slug)["facets"]["categories"]
        self.assertEqual(next(row for row in facets if row["id"] == self.root.pk)["count"], 2)
        sitemap = self.client.get(reverse("sitemap-entries")).data
        self.assertIn(f"/catalog/category/{self.root.slug}", {row["loc"] for row in sitemap["entries"]})

    def test_inactive_parent_hides_descendants_and_cycles_are_rejected(self):
        self.root.is_active = False
        self.root.save()
        self.assertEqual(self.listing(category=self.child.slug)["count"], 0)
        self.assertEqual(self.client.get(reverse("catalog-category-detail", args=[self.child.slug])).status_code, 404)
        self.assertEqual(self.client.get(reverse("catalog-product-detail", args=[self.b.public_slug])).status_code, 404)
        self.root.parent = self.grandchild
        with self.assertRaises(ValidationError):
            self.root.save()

    def test_product_url_namespace_sku_and_other_fields_survive_move_and_stale_save(self):
        make = VehicleMake.objects.create(name="Tree Subaru", slug="tree-subaru")
        model = VehicleModel.objects.create(name="Tree Forester", slug="tree-forester", make=make)
        ProductFitment.objects.create(product=self.a, vehicle_model=model, year_from=2008, year_to=2012)
        page, _ = Page.objects.get_or_create(slug="catalog", defaults={"name": "Catalog"})
        page.seo_noindex = False
        page.save()
        kind, _ = ComponentType.objects.get_or_create(name="ProductCatalog")
        Component.objects.get_or_create(page=page, component_type=kind, defaults={"enabled": True})
        path = landing_path(make.slug, model.slug, part_key(self.root.slug, self.a.name), 2010)
        self.assertEqual(resolve_landing(path)["seo"]["canonical"], path)
        before = (self.a.public_canonical_url, self.a.internal_sku, self.a.price, self.a.stock_qty, self.a.collection_namespace)
        self.a.category = self.other  # Even a cross-root move must not retire the old SEO key.
        self.a.collection_namespace = "attempted-change"
        self.a.save()
        self.a.refresh_from_db()
        self.assertEqual(before, (self.a.public_canonical_url, self.a.internal_sku, self.a.price, self.a.stock_qty, self.a.collection_namespace))
        self.assertEqual(resolve_landing(path)["seo"]["canonical"], path)
        self.assertIn(path, {row["loc"] for row in collection_sitemap_entries()})
        part = part_key(self.root.slug, self.a.name)
        self.assertEqual(self.listing(make=make.slug, model=model.slug, year=2010, part=part)["count"], 1)

    def test_draft_namespace_freezes_on_publication_and_child_sku_uses_root(self):
        sequence = SkuSequence.objects.get(pk="04")
        root = Category.objects.filter(sku_sequence=sequence).first()
        if root is None:
            self.root.sku_sequence = sequence
            self.root.save()
            root = self.root
        child = Category.objects.create(name="SKU child", slug="tree-sku-child", parent=root)
        product = Product.objects.create(name="New", sku="TREE-NEW", slug="tree-new", category=child, price=30)
        self.assertEqual(product.collection_namespace, "")
        code = assign_admin_sku(product)
        self.assertTrue(code.startswith("FD-04-"))
        product.status = "published"
        product.save()
        self.assertEqual(product.collection_namespace, root.slug)

    def test_bulk_publication_freezes_identity_before_a_later_category_move(self):
        self.assertEqual(self.draft.collection_namespace, "")
        ProductAdmin(Product, AdminSite()).action_publish(
            RequestFactory().post("/"), Product.objects.filter(pk=self.draft.pk),
        )
        self.draft.refresh_from_db()
        self.assertEqual(self.draft.status, "published")
        self.assertEqual(self.draft.collection_namespace, self.root.slug)
        self.draft.category = self.other
        self.draft.save()
        self.assertEqual(self.draft.collection_namespace, self.root.slug)

    def test_parent_noindex_is_inherited_but_does_not_hide_public_products(self):
        self.root.seo_noindex = True
        self.root.save()
        detail = self.client.get(reverse("catalog-category-detail", args=[self.child.slug]))
        self.assertTrue(detail.data["seo"]["noindex"])
        self.assertEqual(self.listing(category=self.child.slug)["count"], 2)
        locs = {row["loc"] for row in self.client.get(reverse("sitemap-entries")).data["entries"]}
        self.assertNotIn(f"/catalog/category/{self.child.slug}", locs)

    def test_preview_commit_is_category_only_and_rerun_preserves_manual_choices(self):
        output = StringIO()
        call_command("organize_exterior_categories", stdout=output)
        plan = json.loads(output.getvalue())
        before = list(Product.objects.order_by("pk").values())
        with self.assertRaises(CommandError):
            call_command("organize_exterior_categories", commit=True, expect_digest="wrong", stdout=StringIO())
        call_command("organize_exterior_categories", commit=True, expect_digest=plan["digest"], stdout=StringIO())
        after = list(Product.objects.order_by("pk").values())
        for old, new in zip(before, after):
            self.assertEqual({k: v for k, v in old.items() if k != "category_id"},
                             {k: v for k, v in new.items() if k != "category_id"})
        self.assertNotEqual(after[0]["category_id"], self.root.pk)
        self.assertEqual(Product.objects.get(pk=self.b.pk).category_id, self.child.pk)
        output = StringIO()
        call_command("organize_exterior_categories", stdout=output)
        self.assertEqual(json.loads(output.getvalue())["products"], [])

    def test_classifier_distinguishes_assemblies_from_accessories_and_unknowns(self):
        cases = {"წინა ბამპერი (LH)": "bamperebi", "წინა ბამპერის საბუქსირე": "bamperis-detalebi",
                 "კრილო": "frtebi", "კაპოტი (ალუმინი)": "kapotebi", "კაპოტის პეტლი": "kapotis-anjamebi-da-saketebi",
                 "წინა ფარის სალასკა": "dzaris-samagrebi-da-breketebi", "კრილოს სალასკა": "dzaris-samagrebi-da-breketebi", "სანისლე ფარი": None,
                 "სანისლე ბუდე": "sanisle-faris-charchoebi", "წინა ბამპერის ქვედა ბადე": "tskhaurebi-da-badeebi"}
        for name, expected in cases.items():
            self.assertEqual(suggest_exterior_category(name), expected, name)

    def test_existing_other_root_assignments_are_never_overridden(self):
        body, _ = Category.objects.get_or_create(slug="dzaris-natsilebi", defaults={"name": "Body"})
        hood = self.product("HOOD", body, name="კაპოტი (ალუმინი)")
        bracket = self.product("BRACKET", body, name="კაპოტის პეტლი")
        output = StringIO()
        call_command("organize_exterior_categories", stdout=output)
        rows = {row["id"]: row for row in json.loads(output.getvalue())["products"]}
        self.assertNotIn(hood.pk, rows)
        self.assertNotIn(bracket.pk, rows)

    def test_migration_seeds_exact_old_namespace_without_other_product_changes(self):
        Product.objects.filter(pk=self.b.pk).update(collection_namespace="")
        old = Product.objects.get(pk=self.b.pk)
        importlib.import_module("catalog.migrations.0034_product_collection_namespace").preserve_existing_keys(
            apps, type("Schema", (), {"connection": type("Connection", (), {"alias": "default"})()})(),
        )
        new = Product.objects.get(pk=self.b.pk)
        self.assertEqual(new.collection_namespace, self.child.slug)
        self.assertEqual(old.updated_at, new.updated_at)
        self.assertEqual(old.price, new.price)
