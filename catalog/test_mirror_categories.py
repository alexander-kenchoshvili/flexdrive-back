import json
from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from catalog.category_classification import MIRRORS_ROOT, suggest_mirror_category
from catalog.models import Category, Product


@override_settings(CACHE_ENABLED=False)
class MirrorCategoryTests(TestCase):
    def test_assembly_cover_and_unknown_boundaries(self):
        for name, target in {
            "სარკე BSD უპავაროდნიკო (LH)": "gverditi-sarkeebi",
            "სარკე - Full -RH": "gverditi-sarkeebi",
            "სარკე გათბობით, ციმციმით და BSD სენსორით(LH)": "gverditi-sarkeebi",
            "სარკის ზედა ხუფი, უპავაროდნიკო - LH": "sarkis-khufebi",
            "სარკის ქვედა ხუფი (RH)": "sarkis-khufebi",
            "სარკის ხუფი (LH)": "sarkis-khufebi",
            "სარკის მინა": None, "სარკის სამაგრი": None, "უცნობი": None,
        }.items():
            with self.subTest(name=name):
                self.assertEqual(suggest_mirror_category(name), target)

    def test_category_only_commit_preserves_scope_editorial_names_and_identity(self):
        root, _ = Category.objects.get_or_create(slug=MIRRORS_ROOT, defaults={"name": "სარკეები"})
        child = Category.objects.create(name="Custom cover name", slug="sarkis-khufebi", parent=root)
        other = Category.objects.create(name="Other", slug="mirror-test-other")
        products = []
        for index, (name, category, status) in enumerate([
            ("სარკე (LH)", root, "published"), ("სარკის ხუფი (RH)", root, "published"),
            ("სარკე (RH)", root, "draft"), ("სარკე (RH)", root, "archived"),
            ("სარკის ზედა ხუფი (LH)", child, "published"), ("სარკე (LH)", other, "published"),
        ]):
            products.append(Product.objects.create(name=name, category=category, status=status, price=90, stock_qty=5,
                            sku=f"MIRROR-{index}", internal_sku=f"FD-99-MIRROR-{index}", slug=f"mirror-test-{index}"))
        before = list(Product.objects.order_by("pk").values())
        output = StringIO()
        call_command("organize_mirror_categories", stdout=output)
        plan = json.loads(output.getvalue())
        self.assertEqual(plan["counts"], {"gverditi-sarkeebi": 2, "sarkis-khufebi": 1})
        with self.assertRaises(CommandError):
            call_command("organize_mirror_categories", commit=True, expect_digest="wrong", stdout=StringIO())
        self.assertEqual(list(Product.objects.order_by("pk").values()), before)
        call_command("organize_mirror_categories", commit=True, expect_digest=plan["digest"], stdout=StringIO())
        changed = set()
        for old, new in zip(before, Product.objects.order_by("pk").values()):
            self.assertEqual({k: v for k, v in old.items() if k != "category_id"},
                             {k: v for k, v in new.items() if k != "category_id"})
            if old["category_id"] != new["category_id"]:
                changed.add(old["id"])
        self.assertEqual(changed, {p.pk for p in products[:3]})
        child.refresh_from_db()
        self.assertEqual(child.name, "Custom cover name")
        again = StringIO()
        call_command("organize_mirror_categories", stdout=again)
        self.assertEqual(json.loads(again.getvalue())["products"], [])
