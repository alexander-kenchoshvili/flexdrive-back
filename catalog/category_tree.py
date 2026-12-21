"""One category hierarchy for public filtering, counts, breadcrumbs and SEO."""
from collections import defaultdict

from django.db.models import Count, Max

from .models import Category, Product, ProductStatus
from .localization import catalog_translation


class CategoryTree:
    def __init__(self):
        self.rows = {row["id"]: row for row in Category.objects.values(
            "id", "parent_id", "name", "slug", "is_active", "sort_order", "seo_noindex", "catalog_translations",
        )}
        self.paths = {}
        for pk in self.rows:
            path, seen, current = [], set(), pk
            while current is not None:
                row = self.rows.get(current)
                if row is None or current in seen or not row["is_active"]:
                    path = []  # Missing, inactive or cyclic ancestry fails closed.
                    break
                seen.add(current)
                path.append(row)
                current = row["parent_id"]
            if path:
                self.paths[pk] = list(reversed(path))
        self.descendants = defaultdict(set)
        for pk, path in self.paths.items():
            for ancestor in path:
                self.descendants[ancestor["id"]].add(pk)

    @property
    def active_ids(self):
        return set(self.paths)

    def ids_for(self, value):
        row = next((row for row in self.rows.values()
                    if str(row["id"]) == str(value) or row["slug"] == str(value)), None)
        return self.descendants.get(row["id"], set()) if row else set()

    def references(self, pk, include_self=True, locale=None):
        path = self.paths.get(pk, [])
        if not include_self:
            path = path[:-1]
        return [{"id": row["id"], "name": catalog_translation(row["catalog_translations"], locale).get("name") or row["name"], "slug": row["slug"],
                 "url": f"/catalog/category/{row['slug']}"} for row in path]

    def noindex(self, pk):
        return any(row["seo_noindex"] for row in self.paths.get(pk, [])) or pk not in self.paths

    def totals(self, queryset=None):
        queryset = queryset if queryset is not None else Product.objects.filter(status=ProductStatus.PUBLISHED)
        counts, lastmods = defaultdict(int), {}
        for row in queryset.filter(category_id__in=self.active_ids).order_by().values("category_id").annotate(
            count=Count("pk", distinct=True), lastmod=Max("updated_at"),
        ):
            for ancestor in self.paths[row["category_id"]]:
                pk = ancestor["id"]
                counts[pk] += row["count"]
                if row["lastmod"]:
                    lastmods[pk] = max(lastmods.get(pk, row["lastmod"]), row["lastmod"])
        return counts, lastmods


def category_namespace(category):
    """New SEO families use the root; an already stored identity never changes."""
    seen = set()
    while category.parent_id:
        if category.pk in seen:
            raise ValueError("Cyclic category hierarchy")
        seen.add(category.pk)
        category = category.parent
    return category.slug
