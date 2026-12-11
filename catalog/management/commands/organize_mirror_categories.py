"""Preview and apply the approved two-child mirror taxonomy."""
from catalog.category_classification import MIRRORS_CHILDREN, MIRRORS_ROOT, suggest_mirror_category
from .organize_exterior_categories import Command as CategoryOrganizer


class Command(CategoryOrganizer):
    help = "Preview side mirrors and mirror covers; commit only the reviewed digest."
    root_slug = MIRRORS_ROOT
    children_specs = MIRRORS_CHILDREN
    external_target_slugs = ()
    external_target_parents = {}

    def suggest_target(self, product):
        return suggest_mirror_category(product.name)
