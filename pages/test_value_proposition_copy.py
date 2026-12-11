from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.db import connection
from django.test import TestCase

from .models import ContentItem

migration = import_module("pages.migrations.0097_value_proposition_payment_methods")


class ValuePropositionCopyTests(TestCase):
    def setUp(self):
        self.cards = ContentItem.objects.filter(content__name="value_proposition_cards").order_by("position", "id")
        self.payment = self.cards.get(position=2)

    def apply_copy(self):
        migration.update_payment_card(apps, SimpleNamespace(connection=connection))

    def test_only_payment_description_changes_and_repeat_is_identical(self):
        ContentItem.objects.filter(pk=self.payment.pk).update(
            description="პროდუქტის შეძენა შეგიძლია სადებეტო ან საკრედიტო ბარათით.")
        before = list(self.cards.values())
        self.apply_copy()
        expected = [{**row, **({"description": migration.PAYMENT_DESCRIPTION} if row["id"] == self.payment.pk else {})}
                    for row in before]
        self.assertEqual(list(self.cards.values()), expected)
        self.apply_copy()
        self.assertEqual(list(self.cards.values()), expected)

    def test_custom_editorial_copy_is_preserved(self):
        ContentItem.objects.filter(pk=self.payment.pk).update(description="რედაქტორის საკუთარი ტექსტი")
        before = list(self.cards.values())
        self.apply_copy()
        self.assertEqual(list(self.cards.values()), before)

    def test_ambiguous_payment_cards_fail_without_changes(self):
        ContentItem.objects.create(content=self.payment.content, title=self.payment.title, position=2,
                                   description="პროდუქტის შეძენა შეგიძლია სადებეტო ან საკრედიტო ბარათით.")
        before = list(self.cards.values())
        with self.assertRaises(RuntimeError):
            self.apply_copy()
        self.assertEqual(list(self.cards.values()), before)
