import json
from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from catalog.category_classification import BODY_ROOT, EXTERIOR_ROOT, suggest_exterior_category
from catalog.models import Category, Product


@override_settings(CACHE_ENABLED=False)
class ExteriorCompletionTests(TestCase):
    def setUp(self):
        self.root, _ = Category.objects.get_or_create(slug=EXTERIOR_ROOT, defaults={"name": "Exterior"})
        self.body, _ = Category.objects.get_or_create(slug=BODY_ROOT, defaults={"name": "Body"})
        self.mount, _ = Category.objects.get_or_create(slug="dzaris-samagrebi-da-breketebi",
                                                     defaults={"name": "Mounts", "parent": self.body})

    def preview(self):
        out = StringIO()
        call_command("organize_exterior_categories", stdout=out)
        return json.loads(out.getvalue())

    def product(self, suffix, name):
        # Deliberately incorrect SKU family must have no effect on destination.
        return Product.objects.create(name=name, category=self.root, status="published", price=70,
                                      stock_qty=3, sku=f"EXT-{suffix}", internal_sku=f"FD-99-EXT-{suffix}",
                                      slug=f"exterior-complete-{suffix}")

    def test_approved_accessory_and_complete_assembly_boundaries(self):
        for name, target in {
            "წინა ბამპერის კომპლექტი სანისლე ფარებით": "bamperebi",
            "წინა ქვედა ბამპერი უპარკინგო - Hybrid": "bamperebi",
            "სანისლე ბუდის სამაგრი": self.mount.slug,
            "წინა ფარის სალასკა": self.mount.slug,
            "აკუმულიატორის სადგამი": self.mount.slug,
            "სანისლე ბუდის წარბი (RH)": "sanisle-faris-charchoebi",
            "ნიკელიანი ბუდე (LH) Sport": "sanisle-faris-charchoebi",
            "უკანა საბუქსირე ხუფი": "bamperis-detalebi",
            "საწმენდი დაფა (LH)": "padkrilnikebi-da-shida-safarebi",
            "კაპტის პეტლი (RH)": "kapotis-anjamebi-da-saketebi",
            "წინა ბალკის ფეხი": "balkebi",
            "ლაბავოის სამკუთხედი": "moldingebi-da-dekoratiuli-detalebi",
            "ემბლემა (დისტორნიკით)": "moldingebi-da-dekoratiuli-detalebi",
            "წინა კარი (LH)": "karebi-da-sabarguli",
            "საბარგული": "karebi-da-sabarguli",
            "უცნობი დეტალი": None,
        }.items():
            with self.subTest(name=name):
                self.assertEqual(suggest_exterior_category(name), target)

    def test_cross_root_commit_preserves_every_other_product_field_and_existing_categories(self):
        mount = self.product("mount", "წინა ფარის სალასკა")
        door = self.product("door", "წინა კარი (LH)")
        before = list(Product.objects.filter(pk__in=[mount.pk, door.pk]).order_by("pk").values())
        categories = list(Category.objects.order_by("pk").values())
        plan = self.preview()
        call_command("organize_exterior_categories", commit=True, expect_digest=plan["digest"], stdout=StringIO())
        after = list(Product.objects.filter(pk__in=[mount.pk, door.pk]).order_by("pk").values())
        for old, new in zip(before, after):
            self.assertEqual({k: v for k, v in old.items() if k != "category_id"},
                             {k: v for k, v in new.items() if k != "category_id"})
        self.assertEqual(Product.objects.get(pk=mount.pk).category_id, self.mount.pk)
        child = Category.objects.get(slug="karebi-da-sabarguli")
        self.assertEqual(child.parent_id, self.root.pk)
        self.assertEqual(Product.objects.get(pk=door.pk).category_id, child.pk)
        self.assertEqual(list(Category.objects.filter(pk__in=[c["id"] for c in categories]).order_by("pk").values()), categories)
        self.assertEqual(self.preview()["products"], [])

    def test_missing_inactive_or_wrong_family_external_destination_aborts_without_writes(self):
        self.product("mount", "წინა ფარის სალასკა")
        for change in ({"is_active": False}, {"is_active": True, "parent": self.root}):
            for field, value in change.items():
                setattr(self.mount, field, value)
            self.mount.save()
            before = list(Product.objects.values())
            with self.assertRaises(CommandError):
                self.preview()
            self.assertEqual(list(Product.objects.values()), before)
        self.mount.delete()
        with self.assertRaises(CommandError):
            self.preview()
