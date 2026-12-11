from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.db import connection
from django.test import TestCase
from rest_framework.test import APIClient

from .models import ContentItem

copy = import_module("pages.migrations.0098_order_confidence_concise_copy")


class OrderConfidenceCopyTests(TestCase):
    def setUp(self):
        self.items = ContentItem.objects.filter(content__name="order_confidence_cards").order_by("position", "id")

    def apply_copy(self):
        copy.update_cards(apps, SimpleNamespace(connection=connection))

    def test_exact_approved_api_copy_and_idempotence(self):
        for position, old_title, old_description, _, _ in copy.CARDS:
            self.items.filter(position=position).update(title=old_title, description=old_description)
        before = list(self.items.values())
        self.apply_copy()
        expected = [{**row, "title": card[3], "description": card[4]}
                    for row, card in zip(before, copy.CARDS)]
        self.assertEqual(list(self.items.values()), expected)
        self.apply_copy()
        self.assertEqual(list(self.items.values()), expected)
        response = APIClient().post("/api/pages/getCurrentContent/", {"slug": "main"}, format="json")
        self.assertEqual(response.status_code, 200)
        component = next(c for c in response.data["secondary"].values() if c["conf"]["componentName"] == "OrderConfidence")
        self.assertEqual([(i["title"], i["description"]) for i in component["data"]["contentData"]["list"]],
                         [(card[3], card[4]) for card in copy.CARDS])

    def test_custom_editorial_fields_are_preserved(self):
        self.items.update(title="საკუთარი სათაური", description="საკუთარი აღწერა")
        before = list(self.items.values())
        self.apply_copy()
        self.assertEqual(list(self.items.values()), before)

    def test_duplicate_last_position_does_not_partially_update_earlier_cards(self):
        first = self.items.get(position=1)
        self.items.filter(pk=first.pk).update(title=copy.CARDS[0][1], description=copy.CARDS[0][2])
        ContentItem.objects.create(content=first.content, position=4, title="Duplicate")
        before = list(self.items.values())
        with self.assertRaises(RuntimeError):
            self.apply_copy()
        self.assertEqual(list(self.items.values()), before)
