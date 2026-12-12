from unittest.mock import patch

from django.db import connection
from django.test import SimpleTestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import Category, Product, ProductFitment, ProductStatus, VehicleMake, VehicleModel
from .test_vin import VIN, provider_response
from .variant_hints import extract_mentions, parse_variant_query, variant_hint, variant_keys
from .vin import _read_provider, resolve_vehicle


class MentionParserTests(SimpleTestCase):
    def test_observed_supplier_names_and_alternative_versions(self):
        self.assertEqual(extract_mentions("ცხაურა GLI")[0], {"gli"})
        self.assertEqual(extract_mentions("წინა ბამპერი - Limited / Sport")[0], {"sport", "limited"})
        self.assertEqual(extract_mentions("სანისლე ბუდე სპორტი")[0], {"sport"})
        self.assertEqual(extract_mentions("ჰიბრიდის ფარი")[0], {"hybrid"})
        self.assertEqual(extract_mentions("M Sport", "EX-V6")[0], {"m_sport", "ex_v6"})

    def test_whole_words_and_body_feature_names_are_not_versions(self):
        for text in ("Sportage", "Sportback", "Sport Utility Vehicle", "Base plate LED SELENIUM", "Sportline",
                     "სალასკა ჰიბრიდულიანი", "GLI look", "Premium quality", "Sport mode", "limited-slip differential",
                     "სპორტული ბამპერი"):
            with self.subTest(text=text):
                self.assertEqual(extract_mentions(text), (set(), set()))

    def test_explicit_exclusion_is_different_but_conflicts_are_unverified(self):
        for text in ("not GLI", "except GLI", "GLI-ს გარდა", "GLI-ის გარდა", "GLI არ ერგება", "GLI not compatible", "გარდა GLI"):
            with self.subTest(text=text):
                self.assertEqual(variant_hint(["gli"], text), {"status": "different", "labels": []})
        self.assertEqual(variant_hint(["gli"], "GLI / not GLI"), {"status": "unverified", "labels": []})
        self.assertEqual(variant_hint(["gli"], "GLI", ["GTI"]), {"status": "unverified", "labels": []})
        self.assertEqual(variant_hint(["gli"], "ბამპერი", ["GLI", "GLI-ს გარდა"])["status"], "unverified")

    def test_no_mention_does_not_mean_all_versions_and_different_is_not_incompatible(self):
        for text in ("წინა ბამპერი", "ბამპერი GLI look"):
            self.assertEqual(variant_hint(["gli"], text), {"status": "unverified", "labels": []})
        self.assertEqual(variant_hint(["gli"], "ბამპერი GTI"), {"status": "different", "labels": ["GTI"]})
        self.assertEqual(variant_hint(["gli"], "ბამპერი GLI / GTI"), {"status": "mentioned", "labels": ["GLI"]})
        self.assertEqual(variant_hint(["base"], "ბამპერი Base / Premium")["status"], "mentioned")
        self.assertEqual(variant_hint(["gli", "gti"], "GLI"), {"status": "unverified", "labels": []})
        self.assertEqual(variant_hint(["unspecified"], "GLI"), {"status": "unverified", "labels": []})

    def test_forester_provider_scoping_exact_parse_and_disagreement(self):
        forester = {"make": "SUBARU", "model": "Forester", "year": 2023}
        for fields, key in (
            (("Wilderness ES, SMART", "Sport Utility Vehicle"), "wilderness"),
            (("Base Plus", ""), "base"),
            (("Sport Base", "Sport"), "sport"),
            (("", "Limited"), "limited"),
            (("Touring, NAVI(H/K)",), "touring"),
        ):
            self.assertEqual(variant_keys(*fields, **forester), [key])
        for fields in (("Wilderness", "Sport"), ("Touring / Sport",), ("Sport appearance package",), ("Premium quality",)):
            self.assertEqual(variant_keys(*fields, **forester), [])
        self.assertEqual(variant_keys("Wilderness", **{**forester, "year": 2021}), [])
        self.assertEqual(variant_keys("Wilderness", **{**forester, "make": "Toyota"}), [])
        self.assertEqual(variant_keys("Premium Hybrid", **forester), [])
        self.assertEqual(variant_keys("Hybrid Premium, NAVI", **{**forester, "year": 2025}), ["premium_hybrid"])

    def test_query_is_bounded_known_ids_only(self):
        self.assertEqual(parse_variant_query("gli,gli,sport"), ("gli", "sport"))
        for value in ("GLI", "free text", "gli,", "unspecified,gli", "gli,gti,gte,gtd,sport", "x" * 101):
            with self.assertRaises(ValueError):
                parse_variant_query(value)

    @patch("catalog.vin.requests.get")
    def test_decoder_preserves_optional_provider_versions_without_changing_identity(self, get):
        get.return_value = provider_response(Trim="EX-V6", Series="Sport Utility Vehicle", Trim2=None, Series2="x" * 121)
        result = _read_provider(VIN)
        self.assertEqual(result["vehicle"]["trim"], "EX-V6")
        self.assertEqual(result["vehicle"]["model"], "Accord")
        self.assertNotIn("series2", result["vehicle"])
        self.assertEqual(variant_keys(
            result["vehicle"]["trim"], result["vehicle"]["series"], make="Honda", model="Accord", year=2003,
        ), ["ex_v6"])


class VariantCatalogTests(APITestCase):
    def setUp(self):
        self.make = VehicleMake.objects.create(name="Volkswagen", slug="vw")
        self.model = VehicleModel.objects.create(make=self.make, name="Jetta", slug="jetta")
        self.category = Category.objects.create(name="Bumpers", slug="bumpers")
        self.unknown = self.product("წინა ბამპერი სტანდარტი", price=90)
        self.gti = self.product("წინა ბამპერი GTI", price=110)
        self.gli = self.product("წინა ბამპერი GLI", price=150)
        self.negative = self.product("წინა ბამპერი GLI-ს გარდა", price=130)
        self.filters = {"make": "vw", "model": "jetta", "year": 2017}

    def product(self, name, price=100, stock=20):
        n = Product.objects.count() + 1
        p = Product.objects.create(
            category=self.category, name=name, slug=f"variant-{n}", sku=f"V-{n}",
            internal_sku=f"FD-01-{n:04d}", price=price, stock_qty=stock, status=ProductStatus.PUBLISHED,
        )
        ProductFitment.objects.create(product=p, vehicle_model=self.model, year_from=2015, year_to=2018)
        return p

    def rows(self, **params):
        result = self.client.get(reverse("catalog-product-list"), {**self.filters, **params})
        self.assertEqual(result.status_code, 200, result.data)
        return result.data

    def test_version_changes_priority_and_metadata_but_never_result_membership(self):
        original = self.rows()
        selected = self.rows(variant="gli")
        self.assertEqual(original["count"], selected["count"])
        self.assertEqual(selected["vehicle_variant_label"], "GLI")
        self.assertEqual({p["id"] for p in original["results"]}, {p["id"] for p in selected["results"]})
        self.assertEqual(selected["results"][0]["id"], self.gli.pk)
        hints = {p["id"]: p["compatibility"]["variant"] for p in selected["results"]}
        self.assertEqual(hints[self.gli.pk], {"status": "mentioned", "labels": ["GLI"]})
        self.assertEqual(hints[self.unknown.pk], {"status": "unverified", "labels": []})
        self.assertEqual(hints[self.gti.pk], {"status": "different", "labels": ["GTI"]})
        self.assertEqual(hints[self.negative.pk], {"status": "different", "labels": []})
        self.assertEqual([p["id"] for p in selected["results"]][:2], [self.gli.pk, self.unknown.pk])
        self.assertNotIn("variant", original["results"][0]["compatibility"])

    def test_unavailable_versions_and_unspecified_keep_every_product(self):
        for variant in ("amg", "unspecified"):
            result = self.rows(variant=variant)
            self.assertEqual(result["count"], 4)
            self.assertTrue(all(p["compatibility"]["variant"]["status"] == "unverified" for p in result["results"]))

    def test_recommended_tiers_and_explicit_sort_orders(self):
        self.assertEqual(self.rows(variant="gli", ordering="price_asc")["results"][0]["id"], self.unknown.pk)
        name_order = [p["id"] for p in self.rows(ordering="name_asc")["results"]]
        self.assertEqual([p["id"] for p in self.rows(variant="gli", ordering="name_asc")["results"]], name_order)
        self.gli.stock_qty = 0
        self.gli.save(update_fields=["stock_qty"])
        self.assertEqual(self.rows(variant="gli")["results"][0]["id"], self.gli.pk)
        ordered = self.rows(variant="gli", ordering="price_asc")["results"]
        self.assertEqual([p["id"] for p in ordered], [self.unknown.pk, self.gti.pk, self.negative.pk, self.gli.pk])

    def test_part_query_and_suggestions_keep_context_without_excluding_other_versions(self):
        result = self.rows(variant="gli", q="წინა ბამპერი")
        self.assertEqual(result["count"], 4)
        self.assertEqual(result["results"][0]["id"], self.gli.pk)
        response = self.client.get(reverse("catalog-product-suggestions"), {**self.filters, "variant": "gli", "q": "წინა ბამპერი"})
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data[0]["id"], self.gli.pk)
        self.assertEqual(len(response.data), 4)
        self.assertEqual(self.rows(variant="gli", q=self.gti.internal_sku)["results"][0]["id"], self.gti.pk)

    def test_recommended_vin_uses_two_batched_reads_for_ranking(self):
        with CaptureQueriesContext(connection) as ordinary:
            self.rows(q="ბამპერი")
        with CaptureQueriesContext(connection) as personalized:
            self.rows(q="ბამპერი", variant="gli")
        self.assertEqual(len(personalized) - len(ordinary), 2)

    def test_only_notes_for_the_selected_vehicle_and_year_affect_priority(self):
        another = VehicleModel.objects.create(make=self.make, name="Golf", slug="golf")
        ProductFitment.objects.create(product=self.unknown, vehicle_model=another, year_from=2015, year_to=2018, notes="GLI")
        ProductFitment.objects.create(product=self.gti, vehicle_model=self.model, year_from=2020, year_to=2022, notes="GLI")
        result = self.rows(variant="gli")
        hints = {p["id"]: p["compatibility"]["variant"]["status"] for p in result["results"]}
        self.assertEqual(hints[self.unknown.pk], "unverified")
        self.assertEqual(hints[self.gti.pk], "different")
        own = self.unknown.fitments.get(vehicle_model=self.model)
        own.notes = "Jetta GLI 15-18"
        own.save()
        updated = self.rows(variant="gli")
        self.assertEqual(next(p for p in updated["results"] if p["id"] == self.unknown.pk)["compatibility"]["variant"]["status"], "mentioned")

    def test_pagination_is_stable_complete_and_deduplicated(self):
        for n in range(17):
            self.product("წინა ბამპერი " + ("GLI" if n % 2 else "სხვა"))
        pages = [self.rows(variant="gli", page=page, page_size=15) for page in (1, 2)]
        ids = [p["id"] for page in pages for p in page["results"]]
        self.assertEqual(len(ids), 21)
        self.assertEqual(len(set(ids)), 21)
        self.assertEqual([p["id"] for p in pages[0]["results"]], [p["id"] for p in self.rows(variant="gli", page=1, page_size=15)["results"]])

    def test_invalid_context_is_rejected_and_vin_supplies_version_context(self):
        for params in ({"variant": "unknown"}, {"variant": "gli", "year": ""}, {"variant": "gli", "model": ""}):
            response = self.client.get(reverse("catalog-product-list"), {**self.filters, **params})
            self.assertEqual(response.status_code, 400)
        matched = resolve_vehicle({"make": "Volkswagen", "model": "Jetta", "year": 2017, "trim": "GLI"})
        self.assertEqual(matched["filters"]["variant"], "gli")
        self.assertEqual(matched["vehicle"]["trim"], "GLI")
        self.assertEqual(matched["vehicle"]["variant_label"], "GLI")

    def test_list_and_detail_share_assessment_and_skip_universal_or_manual(self):
        multi = self.product("ბამპერი GLI / GTI")
        universal = self.product("უნივერსალური ბამპერი GLI")
        universal.is_universal_fitment = True
        universal.save(update_fields=["is_universal_fitment"])
        rows = {p["id"]: p["compatibility"] for p in self.rows(variant="gli")["results"]}
        self.assertEqual(rows[multi.pk]["variant"], {"status": "mentioned", "labels": ["GLI"]})
        self.assertNotIn("variant", rows[universal.pk])
        for item in [self.unknown, self.gli, self.gti, self.negative, multi, universal]:
            url = reverse("catalog-product-detail", kwargs={"slug": item.slug})
            detail = self.client.get(url, {**self.filters, "variant": "gli"})
            self.assertEqual(detail.status_code, 200)
            self.assertEqual(detail.data["compatibility"], rows[item.pk])
            manual = self.client.get(url, self.filters)
            self.assertNotIn("variant", manual.data["compatibility"])
        stale = self.client.get(url, {**self.filters, "model": "old-model", "variant": "gli"})
        self.assertEqual(stale.status_code, 200)
        self.assertIsNone(stale.data["compatibility"])

    @patch("catalog.vin.requests.get")
    def test_vin_returns_a_single_forester_trim_from_secondary_fields(self, get):
        subaru = VehicleMake.objects.create(name="Subaru", slug="subaru")
        forester = VehicleModel.objects.create(make=subaru, name="Forester", slug="forester")
        ProductFitment.objects.create(product=self.gli, vehicle_model=forester, year_from=2023, year_to=2023)
        get.return_value = provider_response(
            Make="SUBARU", Model="FORESTER", ModelYear="2023", Trim2="Wilderness ES, SMART", Series2="Wilderness",
        )
        response = self.client.post(reverse("catalog-vehicle-vin"), {"vin": VIN}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["vehicle"]["variant_label"], "Wilderness")
        self.assertEqual(response.data["filters"]["variant"], "wilderness")
        conflict = resolve_vehicle({
            "make": "Subaru", "model": "Forester", "year": 2023, "trim2": "Wilderness", "series2": "Sport",
        })
        self.assertEqual(conflict["filters"]["variant"], "unspecified")
        self.assertNotIn("variant_label", conflict["vehicle"])
