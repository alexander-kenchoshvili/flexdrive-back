import json
from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from catalog.category_classification import BODY_ROOT, COOLING_ROOT, suggest_cooling_category
from catalog.models import Category, Product


@override_settings(CACHE_ENABLED=False)
class CoolingCategoryTests(TestCase):
    def setUp(self):
        self.root, _ = Category.objects.get_or_create(slug=COOLING_ROOT, defaults={"name": "Cooling"})
        self.body, _ = Category.objects.get_or_create(slug=BODY_ROOT, defaults={"name": "Body"})
        self.mount, _ = Category.objects.get_or_create(slug="dzaris-samagrebi-da-breketebi",
                                                     defaults={"name": "Mounts", "parent": self.body})

    def test_washer_coolant_fan_shutter_and_mount_boundaries(self):
        for name, oem, expected in [
            ("წყლის რადიატორი", "", "radiatorebi"),
            ("კონდინციონერის რადიატორი (ძველი)", "", "radiatorebi"),
            ("ზეთის რაიდიატორი (გოჭი)", "03C145749B", "radiatorebi"),
            ("რადიატორი (ტურბო) 1.8", "1K0145803BP", "radiatorebi"),
            ("წყლის ავზი ( ზბორი )", "86631AN00APFM", "minis-saretskhi-sistema"),
            ("წყლის ავზი", "5G0 955 453J", "minis-saretskhi-sistema"),
            ("წყლის ავზის მატორჩიკი უკანა", "86611SG000", "minis-saretskhi-sistema"),
            ("რაშირიწელი", "45150SG001", "gafartoebis-avzebi"),
            ("რაშირიტელი", "", "gafartoebis-avzebi"),
            ("დიფუზორის ჩარჩო (9 ფრთა)", "", "ventilatorebi-da-difuzorebi"),
            ("ვინტილიატორის ზბორი", "", "ventilatorebi-da-difuzorebi"),
            ("ჰაერის შემკრების ჟალუზი მატორჩიკით", "", "radiatoris-zhaluzebi"),
            ("რადიატორის დამჭერი რეზინა", "", self.mount.slug),
            ("რადიატორის ზედა სამაგრი რკინა", "", self.mount.slug),
            ("წყლის ავზის სამაგრი", "", self.mount.slug),
            ("წყლის პომპის ზბორი  1,4", "", "tsylis-pompebi-da-milebi"),
            ("წყლის მილი", "5C0 122 291 C", "tsylis-pompebi-da-milebi"),
            ("წყლის ავზი", "UNKNOWN", None),
            ("წყლის მილი", "5C0145770A", None),
            ("წყლის მილი", "04E145673", None),
            ("უკანა ბამპერის დიფუზორი", "", None),
        ]:
            with self.subTest(name=name, oem=oem):
                self.assertEqual(suggest_cooling_category(name, oem), expected)

    def test_category_only_commit_preserves_data_manual_children_and_other_roots(self):
        manual = Category.objects.create(name="Owner custom", slug="cooling-test-manual", parent=self.root)
        cases = [("წყლის რადიატორი", "", self.root, "published"),
                 ("წყლის ავზი", "86631AN00A", self.root, "published"),
                 ("რადიატორის დამჭერი რეზინა", "1K0121367", self.root, "published"),
                 ("რაშირიწელი", "", self.root, "draft"),
                 ("წყლის ავზი", "UNKNOWN", self.root, "published"),
                 ("წყლის რადიატორი", "", self.root, "archived"),
                 ("წყლის რადიატორი", "", manual, "published"),
                 ("წყლის რადიატორი", "", self.body, "published")]
        products = []
        for i, (name, oem, category, status) in enumerate(cases):
            products.append(Product.objects.create(name=name, category=category, manufacturer_part_number=oem,
                            status=status, price=75, stock_qty=3, sku=f"COOL-{i}", internal_sku=f"FD-99-COOL-{i}",
                            slug=f"cooling-test-{i}"))
        before = list(Product.objects.order_by("pk").values())
        out = StringIO()
        call_command("organize_cooling_categories", stdout=out)
        plan = json.loads(out.getvalue())
        with self.assertRaises(CommandError):
            call_command("organize_cooling_categories", commit=True, expect_digest="stale", stdout=StringIO())
        self.assertEqual(before, list(Product.objects.order_by("pk").values()))
        call_command("organize_cooling_categories", commit=True, expect_digest=plan["digest"], stdout=StringIO())
        changed = set()
        for a, b in zip(before, Product.objects.order_by("pk").values()):
            self.assertEqual({k: v for k, v in a.items() if k != "category_id"},
                             {k: v for k, v in b.items() if k != "category_id"})
            if a["category_id"] != b["category_id"]:
                changed.add(a["id"])
        self.assertEqual(changed, {p.pk for p in products[:4]})
        self.assertEqual(Product.objects.get(pk=products[2].pk).category_id, self.mount.pk)
        washer = Category.objects.get(slug="minis-saretskhi-sistema")
        self.assertEqual(washer.parent_id, self.root.pk)
        again = StringIO()
        call_command("organize_cooling_categories", stdout=again)
        self.assertEqual(json.loads(again.getvalue())["counts"], {"review": 1})

    def test_wrong_family_mount_destination_aborts_without_writes(self):
        self.mount.parent = self.root
        self.mount.save()
        Product.objects.create(name="რადიატორის სამაგრი", category=self.root, status="published", price=50,
                               sku="COOL-GUARD", internal_sku="FD-99-COOL-GUARD", slug="cooling-guard")
        before = list(Category.objects.values())
        with self.assertRaises(CommandError):
            call_command("organize_cooling_categories", stdout=StringIO())
        self.assertEqual(before, list(Category.objects.values()))
