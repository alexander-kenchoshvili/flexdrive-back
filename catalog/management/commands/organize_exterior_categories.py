"""Preview first; apply only the exact reviewed category-only plan."""
import hashlib
import json
from collections import Counter

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from catalog.category_classification import BODY_ROOT, EXTERIOR_CHILDREN, EXTERIOR_ROOT, suggest_exterior_category
from catalog.models import Category, Product, ProductStatus
from catalog.category_tree import CategoryTree
from common.cache_utils import CACHE_GROUP_CATALOG_CATEGORIES, CACHE_GROUP_PAGES_CONTENT, CACHE_GROUP_VEHICLE_PAGES, invalidate_groups


class Command(BaseCommand):
    help = "Dry-run exterior categories and assignments; --commit requires the reviewed --expect-digest."
    root_slug = EXTERIOR_ROOT
    children_specs = EXTERIOR_CHILDREN
    external_target_slugs = (
        "dzaris-samagrebi-da-breketebi", "kapotis-anjamebi-da-saketebi",
        "padkrilnikebi-da-shida-safarebi", "balkebi",
    )
    external_target_parents = dict.fromkeys(external_target_slugs, BODY_ROOT)

    def suggest_target(self, product):
        return suggest_exterior_category(product.name)

    def child_metadata_updates(self, category, name, description):
        return {}

    def add_arguments(self, parser):
        parser.add_argument("--commit", action="store_true")
        parser.add_argument("--expect-digest")
        parser.add_argument("--allow-nonlocal", action="store_true")
        parser.add_argument("--product-id", nargs="+", type=int, help="Optional explicit reviewed product scope.")

    def handle(self, *args, **options):
        if options["commit"] and (settings.DATABASES["default"]["ENGINE"] != "django.db.backends.sqlite3"
                                  or settings.APP_ENV != "development") and not options["allow_nonlocal"]:
            raise CommandError("Nonlocal writes require separate explicit --allow-nonlocal authorization.")
        def locked(queryset):
            return queryset.select_for_update() if options["commit"] else queryset

        with transaction.atomic():
            root = locked(Category.objects).filter(slug=self.root_slug, parent__isnull=True).first()
            if root is None or not root.is_active:
                raise CommandError("Expected active category root not found; nothing changed.")
            specs = {slug: (name, description) for slug, name, description in self.children_specs}
            occupied = {row.slug: row for row in locked(Category.objects).filter(slug__in=specs)}
            if any(row.parent_id != root.pk for row in occupied.values()):
                raise CommandError("A proposed child slug is owned by another category; nothing changed.")
            if any(not row.is_active for row in occupied.values()):
                raise CommandError("An existing child is disabled; review before continuing.")
            metadata_changes = [{"slug": slug, "fields": changes} for slug, category in occupied.items()
                                if (changes := self.child_metadata_updates(category, *specs[slug]))]
            products = list(locked(Product.objects).filter(
                category=root, status__in=[ProductStatus.DRAFT, ProductStatus.PUBLISHED],
                **({"pk__in": options["product_id"]} if options["product_id"] else {}),
            ).select_related("category").order_by("pk"))
            # The owner confirmed production root assignments are authoritative.
            # Never infer cross-root moves from a differently classified local DB.
            rows = [{"id": row.pk, "sku": row.internal_sku, "status": row.status, "name": row.name,
                     "old_category": row.category.slug, "new_category": self.suggest_target(row),
                     "oem": row.manufacturer_part_number,
                     "namespace": row.collection_namespace} for row in products]
            payload = {"root": root.pk, "children": list(self.children_specs), "metadata": metadata_changes, "products": rows}
            digest = hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
            result = {"committed": False, "digest": digest, "counts": dict(Counter(row["new_category"] or "review" for row in rows)),
                      "products": rows, "metadata_changes": metadata_changes}
            if any(row["new_category"] is not None and row["new_category"] not in
                   set(specs) | set(self.external_target_slugs) for row in rows):
                raise CommandError("Unapproved category destination; nothing changed.")
            required_external = {row["new_category"] for row in rows} & set(self.external_target_slugs)
            tree = CategoryTree()
            external = {row.slug: row for row in locked(Category.objects).filter(
                slug__in=required_external, pk__in=tree.active_ids,
            )}
            if set(external) != required_external:
                raise CommandError("An approved external destination is missing or inactive; nothing changed.")
            for slug, category in external.items():
                expected_parent = self.external_target_parents.get(slug)
                actual_parent = tree.rows[category.parent_id]["slug"] if category.parent_id else None
                if actual_parent != expected_parent:
                    raise CommandError("External destination belongs to another family; nothing changed.")
            if options["commit"]:
                if options["expect_digest"] != digest:
                    raise CommandError("Plan changed or no reviewed digest supplied; nothing changed. Run dry-run again.")
                if any(row.status == ProductStatus.PUBLISHED and not row.collection_namespace for row in products):
                    raise CommandError("Apply catalog0034 before moving published products; nothing changed.")
                children = dict(external)
                for order, (slug, (name, description)) in enumerate(specs.items(), 1):
                    children[slug], _ = Category.objects.get_or_create(slug=slug, defaults={
                        "parent": root, "name": name, "sort_order": order, "is_active": True,
                        "seo_title": f"{name} — ავტონაწილები | FlexDrive", "seo_description": description,
                    })
                for change in metadata_changes:
                    category = children[change["slug"]]
                    for field, value in change["fields"].items():
                        setattr(category, field, value)
                    category.save(update_fields=[*change["fields"], "updated_at"])
                changed = []
                for product, planned in zip(products, rows):
                    if planned["new_category"]:
                        product.category_id = children[planned["new_category"]].pk
                        changed.append(product)
                # No Product.save() side effects: prices/SKUs/stock/fitments/timestamps stay intact.
                Product.objects.bulk_update(changed, ["category"], batch_size=200)
                transaction.on_commit(lambda: invalidate_groups(
                    CACHE_GROUP_CATALOG_CATEGORIES, CACHE_GROUP_PAGES_CONTENT, CACHE_GROUP_VEHICLE_PAGES,
                ))
                result["committed"] = True
            self.stdout.write(json.dumps(result, ensure_ascii=False, indent=2))
