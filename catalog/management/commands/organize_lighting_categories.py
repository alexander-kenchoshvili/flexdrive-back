"""Reuse the guarded category-only organizer for the approved lighting taxonomy."""
from catalog.category_classification import (
    BODY_ROOT, EXTERIOR_ROOT, LIGHTING_CHILDREN, LIGHTING_ROOT, suggest_lighting_category,
)
from .organize_exterior_categories import Command as CategoryOrganizer


class Command(CategoryOrganizer):
    help = "Preview four lighting children and approved trim/mount corrections; commit only the reviewed digest."
    root_slug = LIGHTING_ROOT
    children_specs = LIGHTING_CHILDREN
    external_target_slugs = ("dzaris-samagrebi-da-breketebi", "bamperis-detalebi", "sanisle-faris-charchoebi")
    external_target_parents = {
        "dzaris-samagrebi-da-breketebi": BODY_ROOT,
        "bamperis-detalebi": EXTERIOR_ROOT,
        "sanisle-faris-charchoebi": EXTERIOR_ROOT,
    }

    def suggest_target(self, product):
        return suggest_lighting_category(product.name)
