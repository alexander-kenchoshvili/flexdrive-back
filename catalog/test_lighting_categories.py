import json
from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from catalog.category_classification import BODY_ROOT, EXTERIOR_ROOT, LIGHTING_ROOT, suggest_lighting_category
from catalog.models import Category, Product


@override_settings(CACHE_ENABLED=False)
class LightingCategoryTests(TestCase):
    def setUp(self):
        self.root, _ = Category.objects.get_or_create(slug=LIGHTING_ROOT, defaults={"name": "ფარები და განათება"})
        self.body, _ = Category.objects.get_or_create(slug=BODY_ROOT, defaults={"name": "Body"})
        self.exterior, _ = Category.objects.get_or_create(slug=EXTERIOR_ROOT, defaults={"name": "Exterior"})
        self.mount, _ = Category.objects.get_or_create(slug="dzaris-samagrebi-da-breketebi",
                                                     defaults={"name": "Mounts", "parent": self.body})
        for slug in ("bamperis-detalebi", "sanisle-faris-charchoebi"):
            Category.objects.get_or_create(slug=slug, defaults={"name": slug, "parent": self.exterior})

    def product(self, suffix, name, **overrides):
        values = dict(name=name, category=self.root, status="published", price=150, stock_qty=4,
                      sku=f"LIGHT-{suffix}", internal_sku=f"FD-99-LIGHT-{suffix}", slug=f"lighting-test-{suffix}")
        values.update(overrides)
        return Product.objects.create(**values)

    def preview(self):
        out = StringIO()
        call_command("organize_lighting_categories", stdout=out)
        return json.loads(out.getvalue())

    def test_lamp_trim_mount_and_rear_fog_boundaries(self):
        cases = {
            "წინა ფარი Full ლედი (RH)": "tsina-farebi", "წინა ფარები (MODIFIED)": "tsina-farebi",
            "წინა ფარის პლასმასი LH": "tsina-farebi", "ბაგაჟის უკანა სტოპი (LH)": "ukana-farebi-da-stopebi",
            "საბარაგულის სტოპი (RH)": "ukana-farebi-da-stopebi", "უკანა ფარი საბარგულის (LH)": "ukana-farebi-da-stopebi",
            "ლედ ტუმანიკი ყვითელი (RH)": "sanisle-farebi", "სანისლე უკანა სტოპი": "sanisle-farebi",
            "უკანა ბაბმპერის ამრეკლი (LH)": "amreklebi", "უკანა ამრეკლის კომპლექტი": "amreklebi",
            "უკანა ამრეკლის ბუდე (RH)": "bamperis-detalebi",
            "სანისლეს ფარის მოლდინგი (LH)": "sanisle-faris-charchoebi",
            "სანისლე ფარის ჩარჩო (RH)": "sanisle-faris-charchoebi",
            "ტუმანიკის სამაგრი (RH)": self.mount.slug, "წინა ფარის სალასკა": self.mount.slug,
            "უცნობი დეტალი": None,
        }
        for name, target in cases.items():
            with self.subTest(name=name):
                self.assertEqual(suggest_lighting_category(name), target)

    def test_guarded_commit_changes_only_categories_and_preserves_manual_archived_other_roots(self):
        moved = [self.product("front", "წინა ფარი (LH)"), self.product("rear", "უკანა სტოპი (RH)"),
                 self.product("fog", "სანისლე უკანა სტოპი"), self.product("reflector", "უკანა ამრეკლი (RH)"),
                 self.product("mount", "ტუმანიკის სამაგრი (RH)"), self.product("trim", "სანისლე ფარის ჩარჩო (RH)"),
                 self.product("housing", "უკანა ამრეკლის ბუდე (RH)")]
        draft = self.product("draft", "წინა ფარი (RH)", status="draft")
        archived = self.product("archived", "წინა ფარი (RH)", status="archived")
        other = self.product("other", "წინა ფარი (RH)", category=self.exterior)
        manual_category = Category.objects.create(name="Manual", slug="lighting-manual", parent=self.root)
        manual = self.product("manual", "წინა ფარი (RH)", category=manual_category)
        unknown = self.product("unknown", "უცნობი დეტალი")
        before = list(Product.objects.order_by("pk").values())
        plan = self.preview()
        with self.assertRaises(CommandError):
            call_command("organize_lighting_categories", commit=True, expect_digest="stale", stdout=StringIO())
        self.assertEqual(list(Product.objects.order_by("pk").values()), before)
        call_command("organize_lighting_categories", commit=True, expect_digest=plan["digest"], stdout=StringIO())
        after = list(Product.objects.order_by("pk").values())
        changed = set()
        for old, new in zip(before, after):
            self.assertEqual({k: v for k, v in old.items() if k != "category_id"},
                             {k: v for k, v in new.items() if k != "category_id"})
            if old["category_id"] != new["category_id"]:
                changed.add(old["id"])
        self.assertEqual(changed, {p.pk for p in [*moved, draft]})
        self.assertTrue({archived.pk, other.pk, manual.pk, unknown.pk}.isdisjoint(changed))
        self.assertEqual(Category.objects.get(slug="tsina-farebi").name, "წინა ფარები")
        self.assertEqual(self.preview()["counts"], {"review": 1})

    def test_wrong_family_external_destination_is_rejected(self):
        self.product("mount", "ტუმანიკის სამაგრი (RH)")
        self.mount.parent = self.exterior
        self.mount.save()
        before = list(Category.objects.values())
        with self.assertRaises(CommandError):
            self.preview()
        self.assertEqual(list(Category.objects.values()), before)
