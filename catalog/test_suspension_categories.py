import json
from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from catalog.category_classification import ENGINE_ROOT, SUSPENSION_ROOT, suggest_suspension_category
from catalog.models import Category, Product


@override_settings(CACHE_ENABLED=False)
class SuspensionCategoryTests(TestCase):
    def setUp(self):
        self.root, _ = Category.objects.get_or_create(slug=SUSPENSION_ROOT, defaults={"name": "Suspension"})
        self.engine, _ = Category.objects.get_or_create(slug=ENGINE_ROOT, defaults={"name": "Engine"})
        for slug in ("dzravis-detalebi", "gadacemis-kolofis-natsilebi"):
            Category.objects.get_or_create(slug=slug, defaults={"name": slug, "parent": self.engine})

    def test_approved_types_brakes_and_verified_rear_links(self):
        for name, oem, target in [
            ("უკანა უდარნი ნაკანეჩნიკი", "20250FG021", "gitarebi-da-berketebi"),
            ("უკანა უდარნი ნაკანეჩნიკი", "20250FL010", "gitarebi-da-berketebi"),
            ("უკანა ბერკეტი", "20250FL010", "gitarebi-da-berketebi"),
            ("უკანა უდარნი ნაკანეჩნიკი", "", None),
            ("ხუნდები", "26296FJ020", "samukhruche-natsilebi"),
            ("წინა სამუხრუჭე ხუნდები", "", "samukhruche-natsilebi"),
            ("ამორტიზატორის ჩაშკა Tribeca", "", "amortizatorebi-da-saqrdenebi"),
            ("ჩაშკის პაჩებნიკი", "", "amortizatorebi-da-saqrdenebi"),
            ("წინა გიტარა (LH)", "", "gitarebi-da-berketebi"),
            ("უკანა ნახევარმთვარე (RH)", "", "gitarebi-da-berketebi"),
            ("წინა წიაგა ნაკანეჩნიკი", "", "sharavoebi-da-sachis-detalebi"),
            ("შარავოი", "", "sharavoebi-da-sachis-detalebi"),
            ("სტერჟინი", "", "stabilizatoris-detalebi"),
            ("წინა სტერჟინა", "", "stabilizatoris-detalebi"),
            ("უკანა ჭრიჭინა ტულკა", "", "tulkebi-da-rezinebi"),
            ("წინა სუხოი რეზინა", "", "tulkebi-da-rezinebi"),
            ("წერო (RH)", "5Q0407256Q", "tsabkebi-da-borblis-detalebi"),
            ("წინა ცაბკის შპილკები", "", "tsabkebi-da-borblis-detalebi"),
            ("დისკის ბოლტი", "", "tsabkebi-da-borblis-detalebi"),
            ("წინა ყუმბარა (ზბორი) - არარესტი", "", "qumbarebi-da-nakhevargherdzebi"),
            ("პადმატორნი დიდი", "", "dzravis-detalebi"),
            ("პადკარობაჩნი", "", "gadacemis-kolofis-natsilebi"),
            ("უცნობი", "", None),
        ]:
            with self.subTest(name=name, oem=oem):
                self.assertEqual(suggest_suspension_category(name, oem), target)

    def test_moves_only_approved_root_rows_preserving_every_other_product_field(self):
        manual = Category.objects.create(name="Custom", slug="suspension-test-manual", parent=self.root)
        cases = [("წინა გიტარა (LH)", "", self.root, "published"),
                 ("პადმატორნი პატარა", "", self.root, "published"),
                 ("პადკარობაჩნი", "", self.root, "published"),
                 ("ამორტიზატორი", "", self.root, "draft"),
                 ("უკანა უდარნი ნაკანეჩნიკი", "20250FG021", self.root, "published"),
                 ("უკანა უდარნი ნაკანეჩნიკი", "20250FL010", self.root, "published"),
                 ("ხუნდები", "26296FJ020", self.root, "published"),
                 ("ამორტიზატორი", "", self.root, "archived"),
                 ("ამორტიზატორი", "", manual, "published"),
                 ("ამორტიზატორი", "", self.engine, "published")]
        products = []
        for i, (name, oem, category, status) in enumerate(cases):
            products.append(Product.objects.create(name=name, category=category, manufacturer_part_number=oem,
                            status=status, price=90, stock_qty=4, sku=f"SUSP-{i}", internal_sku=f"FD-99-SUSP-{i}",
                            slug=f"suspension-test-{i}"))
        before = list(Product.objects.order_by("pk").values())
        out = StringIO()
        call_command("organize_suspension_categories", stdout=out)
        plan = json.loads(out.getvalue())
        with self.assertRaises(CommandError):
            call_command("organize_suspension_categories", commit=True, expect_digest="wrong", stdout=StringIO())
        self.assertEqual(before, list(Product.objects.order_by("pk").values()))
        call_command("organize_suspension_categories", commit=True, expect_digest=plan["digest"], stdout=StringIO())
        changed = set()
        for a, b in zip(before, Product.objects.order_by("pk").values()):
            self.assertEqual({k: v for k, v in a.items() if k != "category_id"},
                             {k: v for k, v in b.items() if k != "category_id"})
            if a["category_id"] != b["category_id"]:
                changed.add(a["id"])
        self.assertEqual(changed, {p.pk for p in products[:7]})
        brakes = Category.objects.get(slug="samukhruche-natsilebi")
        self.assertEqual(brakes.name, "სამუხრუჭე ნაწილები")
        self.assertEqual(brakes.parent_id, self.root.pk)
        again = StringIO()
        call_command("organize_suspension_categories", stdout=again)
        self.assertEqual(json.loads(again.getvalue())["products"], [])

    def test_wrong_family_engine_destination_rejects_without_writes(self):
        target = Category.objects.get(slug="dzravis-detalebi")
        target.parent = self.root
        target.save()
        Product.objects.create(name="პადმატორნი დიდი", category=self.root, status="published", price=40,
                               sku="SUSP-GUARD", internal_sku="FD-99-SUSP-GUARD", slug="suspension-guard")
        before = list(Category.objects.values())
        with self.assertRaises(CommandError):
            call_command("organize_suspension_categories", stdout=StringIO())
        self.assertEqual(before, list(Category.objects.values()))
