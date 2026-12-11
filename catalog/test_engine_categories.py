import json
from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from catalog.category_classification import COOLING_ROOT, ELECTRICAL_ROOT, ENGINE_ROOT, suggest_engine_category
from catalog.models import Category, Product


@override_settings(CACHE_ENABLED=False)
class EngineCategoryTests(TestCase):
    def setUp(self):
        self.root, _ = Category.objects.get_or_create(slug=ENGINE_ROOT, defaults={"name": "Engine"})
        for slug in (COOLING_ROOT, ELECTRICAL_ROOT):
            Category.objects.get_or_create(slug=slug, defaults={"name": slug})

    def test_part_type_and_verified_oem_conflicts(self):
        for name, oem, expected in [
            ("ჰაერის ფილტრი", "", "filtrebi"), ("სალონის ფილტრი", "", "filtrebi"),
            ("ჰაერის ფილტრის წინა ხუფი", "", "haeris-filtris-korpusebi-da-khufebi"),
            ("ჰაერის ფილტრის ყუთი 1,8L", "", "haeris-filtris-korpusebi-da-khufebi"),
            ("კარობკის კარტერი", "04E 103 600", "dzravis-detalebi"),
            ("წყლის მილი", "5C0145770A", "dzravis-detalebi"),
            ("წყლის მილი", "04E 145 673", "dzravis-detalebi"),
            ("ხორთუმი", "5C0129618C", "dzravis-detalebi"),
            ("წყლის მილი", "5C0 122 291 C", COOLING_ROOT),
            ("ძრავის წყლის მილი", "06j121065fd", COOLING_ROOT),
            ("წყლის პომპა 1.8/2.0 ტურბო", "06L21012A", COOLING_ROOT),
            ("ზეთის რაიდიატორი (გოჭი)", "03C145749B", COOLING_ROOT),
            ("ტემპერატურის დაჩიკი", "1J0919379", ELECTRICAL_ROOT),
            ("მატორის პრაკლადკა", "09G321370", "gadacemis-kolofis-natsilebi"),
            ("კარობკის კარტერი", "09G321359", "gadacemis-kolofis-natsilebi"),
            ("კარობკის კარტერი ნახვრეტის გარეშე", "", "gadacemis-kolofis-natsilebi"),
            ("საქშენი 1.5 ტურბო", "", "dzravis-detalebi"), ("უცნობი", "", None),
        ]:
            with self.subTest(name=name, oem=oem):
                self.assertEqual(suggest_engine_category(name, oem), expected)

    def test_category_only_commit_includes_gearbox_and_preserves_manual_scope(self):
        cases = [("ჰაერის ფილტრი", "", self.root, "published"),
                 ("წყლის მილი", "5C0145770A", self.root, "published"),
                 ("ტემპერატურის დაჩიკი", "1J0919379", self.root, "published"),
                 ("წყლის პომპა", "", self.root, "draft"),
                 ("მატორის პრაკლადკა", "09G321370", self.root, "published"),
                 ("კარობკის კარტერი", "09G321359", self.root, "published"),
                 ("ჰაერის ფილტრი", "", self.root, "archived")]
        manual = Category.objects.create(name="Manual filter", slug="engine-test-manual", parent=self.root)
        cases.append(("ჰაერის ფილტრი", "", manual, "published"))
        cases.append(("ჰაერის ფილტრი", "", Category.objects.get(slug=COOLING_ROOT), "published"))
        products = []
        for i, (name, oem, category, status) in enumerate(cases):
            products.append(Product.objects.create(name=name, manufacturer_part_number=oem, category=category,
                            status=status, price=60, stock_qty=8, sku=f"ENG-{i}", internal_sku=f"FD-99-ENG-{i}",
                            slug=f"engine-test-{i}"))
        before = list(Product.objects.order_by("pk").values())
        out = StringIO()
        call_command("organize_engine_categories", stdout=out)
        plan = json.loads(out.getvalue())
        with self.assertRaises(CommandError):
            call_command("organize_engine_categories", commit=True, expect_digest="stale", stdout=StringIO())
        self.assertEqual(list(Product.objects.order_by("pk").values()), before)
        call_command("organize_engine_categories", commit=True, expect_digest=plan["digest"], stdout=StringIO())
        changed = set()
        for old, new in zip(before, Product.objects.order_by("pk").values()):
            self.assertEqual({k: v for k, v in old.items() if k != "category_id"},
                             {k: v for k, v in new.items() if k != "category_id"})
            if old["category_id"] != new["category_id"]:
                changed.add(old["id"])
        self.assertEqual(changed, {p.pk for p in products[:6]})
        again = StringIO()
        call_command("organize_engine_categories", stdout=again)
        self.assertEqual(json.loads(again.getvalue())["products"], [])
        gearbox = Category.objects.get(slug="gadacemis-kolofis-natsilebi")
        self.assertEqual(gearbox.name, "გადაცემათა კოლოფის ნაწილები")
        self.assertEqual(gearbox.parent_id, self.root.pk)
        self.assertFalse(Category.objects.filter(slug="transmisiis-natsilebi").exists())

    def test_wrong_parent_cooling_target_fails_without_writes(self):
        cooling = Category.objects.get(slug=COOLING_ROOT)
        cooling.parent = self.root
        cooling.save()
        Product.objects.create(name="წყლის პომპა", category=self.root, price=50, status="published",
                               sku="ENG-GUARD", internal_sku="FD-99-ENG-GUARD", slug="engine-guard")
        before = list(Category.objects.values())
        with self.assertRaises(CommandError):
            call_command("organize_engine_categories", stdout=StringIO())
        self.assertEqual(list(Category.objects.values()), before)
