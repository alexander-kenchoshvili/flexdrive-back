from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.db import connection
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Component, ContentItem

copy = import_module("pages.migrations.0099_how_it_works_guest_copy")


class HowItWorksCopyTests(TestCase):
    def setUp(self):
        self.component = Component.objects.get(page__slug="main", component_type__name="HowItWorks")
        self.items = ContentItem.objects.filter(content__name="how_it_works_main").order_by("position", "id")

    def apply_copy(self):
        copy.update_guest_copy(apps, SimpleNamespace(connection=connection))

    def test_only_guest_copy_and_subtitle_change_and_api_returns_exact_copy(self):
        for position, old_titles, old_descriptions, _, _ in copy.STEPS:
            self.items.filter(content_type="guest_step", position=position).update(
                title=sorted(old_titles)[0], description=sorted(old_descriptions)[0])
        Component.objects.filter(pk=self.component.pk).update(subtitle=copy.OLD_SUBTITLE)
        before = list(self.items.values())
        before_component = Component.objects.values().get(pk=self.component.pk)
        expected = []
        steps = {s[0]: s for s in copy.STEPS}
        for row in before:
            if row["content_type"] == "guest_step":
                row = {**row, "title": steps[row["position"]][3], "description": steps[row["position"]][4]}
            expected.append(row)
        self.apply_copy()
        self.assertEqual(list(self.items.values()), expected)
        self.assertEqual(Component.objects.values().get(pk=self.component.pk), {**before_component, "subtitle": copy.SUBTITLE})
        self.apply_copy()
        self.assertEqual(list(self.items.values()), expected)
        response = APIClient().post("/api/pages/getCurrentContent/", {"slug": "main"}, format="json")
        self.assertEqual(response.status_code, 200)
        data = next(c["data"] for c in response.data["secondary"].values() if c["conf"]["componentName"] == "HowItWorks")
        self.assertEqual(data["subtitle"], copy.SUBTITLE)
        note = next(item for item in data["contentData"]["list"] if item["content_type"] == "guest_card")
        self.assertEqual(note["title"], "სტუმრად ყიდვა სწრაფია")
        self.assertEqual(note["description"], "[[დარეგისტრირდი]], თუ გინდა შეკვეთების ისტორია და Wishlist შეინახო.")
        self.assertEqual([(s["title"], s["description"]) for s in data["contentData"]["list"] if s["content_type"] == "guest_step"],
                         [(s[3], s[4]) for s in copy.STEPS])

    def test_custom_copy_is_preserved(self):
        self.items.filter(content_type="guest_step").update(title="საკუთარი სათაური", description="საკუთარი აღწერა")
        Component.objects.filter(pk=self.component.pk).update(subtitle="საკუთარი ქვესათაური")
        before = list(self.items.values())
        self.apply_copy()
        self.assertEqual(list(self.items.values()), before)
        self.component.refresh_from_db()
        self.assertEqual(self.component.subtitle, "საკუთარი ქვესათაური")

    def test_duplicate_last_step_fails_before_partial_updates(self):
        self.items.filter(content_type="guest_step", position=100).update(title="იპოვე საჭირო ნაწილი")
        ContentItem.objects.create(content=self.component.content, content_type="guest_step", position=103, title="Duplicate")
        before = list(self.items.values())
        with self.assertRaises(RuntimeError):
            self.apply_copy()
        self.assertEqual(list(self.items.values()), before)
