from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.db import connection
from django.test import TestCase
from rest_framework.test import APIClient

from .models import ContentItem

copy = import_module("pages.migrations.0101_registered_account_benefits")


class RegisteredBenefitsCopyTests(TestCase):
    def setUp(self):
        self.items = ContentItem.objects.filter(content__name="how_it_works_main").order_by("position", "id")

    def apply_copy(self):
        copy.update_registered_benefits(apps, SimpleNamespace(connection=connection))

    def test_only_four_registered_titles_and_descriptions_change_and_api_matches(self):
        for position, old_titles, old_description, _, _ in copy.CARDS:
            self.items.filter(content_type="registered_step", position=position).update(title=sorted(old_titles)[0], description=old_description)
        before = list(self.items.values())
        expected = []
        definitions = {card[0]: card for card in copy.CARDS}
        for row in before:
            if row["content_type"] == "registered_step":
                card = definitions[row["position"]]
                row = {**row, "title": card[3], "description": card[4]}
            expected.append(row)
        self.apply_copy()
        self.assertEqual(list(self.items.values()), expected)
        self.apply_copy()
        self.assertEqual(list(self.items.values()), expected)
        response = APIClient().post("/api/pages/getCurrentContent/", {"slug": "main"}, format="json")
        self.assertEqual(response.status_code, 200)
        data = next(c["data"] for c in response.data["secondary"].values() if c["conf"]["componentName"] == "HowItWorks")
        self.assertEqual([(c["title"], c["description"]) for c in data["contentData"]["list"] if c["content_type"] == "registered_step"],
                         [(card[3], card[4]) for card in copy.CARDS])
        self.assertEqual(len([c for c in data["contentData"]["list"] if c["content_type"] == "registered_card"]), 3)
        note = next(c for c in data["contentData"]["list"] if c["content_type"] == "registered_card")
        self.assertEqual(note["title"], "ჯერ არ გაქვს ანგარიში?")
        self.assertEqual(note["description"], "[[დარეგისტრირდი]] და გამოიყენე ანგარიშის ყველა უპირატესობა.")

    def test_custom_editorial_copy_is_preserved(self):
        self.items.filter(content_type="registered_step").update(title="საკუთარი სათაური", description="საკუთარი აღწერა")
        before = list(self.items.values())
        self.apply_copy()
        self.assertEqual(list(self.items.values()), before)

    def test_duplicate_last_position_fails_before_partial_update(self):
        first = self.items.get(content_type="registered_step", position=500)
        self.items.filter(pk=first.pk).update(title="შედი ანგარიშში")
        ContentItem.objects.create(content=first.content, content_type="registered_step", position=503, title="Duplicate")
        before = list(self.items.values())
        with self.assertRaises(RuntimeError):
            self.apply_copy()
        self.assertEqual(list(self.items.values()), before)
