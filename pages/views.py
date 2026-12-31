from urllib.parse import urlsplit, urlunsplit

from django.db.models import Count, Max, Q
from django.db.models.functions import Lower
from rest_framework import generics, status
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

from catalog.models import Category, Product, ProductStatus
from catalog.category_tree import CategoryTree
from catalog.collection_pages import collection_sitemap_entries, resolve_landing
from catalog.localization import LANGUAGES, translated_catalog_products
from common.cache_utils import (
    CACHE_GROUP_PAGES_BLOG_LIST,
    CACHE_GROUP_PAGES_CONTENT,
    CACHE_GROUP_PAGES_FOOTER,
    CACHE_GROUP_PAGES_MENU,
    CACHE_GROUP_PAGES_SITE_SETTINGS,
    CACHE_GROUP_VEHICLE_PAGES,
    cache_api_response,
)
from .models import (
    BlogPost,
    BlogStatus,
    Page,
    Component,
    ContentItem,
    FooterSettings,
    SiteSettings,
    VehicleMakePage,
)
from .querysets import page_serialization_queryset
from .serializers import (
    PageSerializer,
    MenuSerializer,
    SmartComponentSerializer,
    ContentItemSerializer,
    FooterLinkSerializer,
    FooterSettingsSerializer,
    SiteSettingsSerializer,
    SitemapEntrySerializer,
)
from .inner_components import INNER_COMPONENT_MAP
from .hero import add_hero_translations, hero_slide_payloads
from .vehicle_pages import (
    get_vehicle_make_page, vehicle_make_page_is_public, vehicle_make_path,
    vehicle_make_payload, vehicle_make_lastmod,
    vehicle_make_seo_copy,
    get_vehicle_model_page, vehicle_model_page_is_public, vehicle_model_payload, vehicle_model_lastmod,
)


def _to_absolute_url(request, value):
    if not value:
        return None

    # Django FieldFile (ImageField/FileField)
    if hasattr(value, "url"):
        return request.build_absolute_uri(value.url)

    value_str = str(value)
    if value_str.startswith("http://") or value_str.startswith("https://"):
        return value_str
    return request.build_absolute_uri(value_str)


def _normalize_text(value):
    normalized = str(value or "").strip()
    return normalized or None


def _resolve_page_for_seo(page_slug=None, content_item=None):
    if page_slug:
        page = Page.objects.filter(slug=page_slug).first()
        if page:
            return page

    if content_item and content_item.singlePageRoute_id:
        return content_item.singlePageRoute

    return None


def _content_item_route_slug(content_item):
    landing = get_vehicle_make_page(content_item)
    if landing:
        return landing.route_page.slug
    return (
        (getattr(content_item, "content_type", "") or "").strip().strip("/")
        or (getattr(content_item.singlePageRoute, "slug", "") or "").strip().strip("/")
    )


def _build_content_item_canonical_path(content_item):
    content_slug = (getattr(content_item, "slug", "") or "").strip().strip("/")
    content_id = getattr(content_item, "id", None)
    base_slug = _content_item_route_slug(content_item)

    if not base_slug or not content_slug or not content_id:
        return None

    return f"/{base_slug}/{content_id}-{content_slug}"


def _normalize_sitemap_loc(value):
    raw_value = str(value or "").strip()
    if not raw_value:
        return None

    parsed = urlsplit(raw_value)

    if parsed.scheme or parsed.netloc:
        normalized_path = (parsed.path or "/").rstrip("/") or "/"
        return urlunsplit(
            (parsed.scheme, parsed.netloc, normalized_path, parsed.query, "")
        )

    normalized_path = f"/{parsed.path.lstrip('/')}" if parsed.path else "/"
    normalized_path = normalized_path.rstrip("/") or "/"

    if parsed.query:
        return f"{normalized_path}?{parsed.query}"

    return normalized_path


def _build_page_sitemap_loc(page):
    if page.slug == "main":
        return "/"

    if page.url:
        return page.url

    return f"/{page.slug}"


def _build_blog_sitemap_loc(content_item):
    return _build_content_item_canonical_path(content_item)


def _build_page_seo_payload(request, page):
    if not page:
        return {}

    return {
        "title": _normalize_text(page.seo_title) or page.name,
        **({"listing_seo": page.listing_seo()} if page.slug in {
            "main", "catalog", "installments", "payment-methods",
        } else {}),
        "description": _normalize_text(page.seo_description),
        "image": _to_absolute_url(request, page.seo_image),
        "noindex": bool(page.seo_noindex),
        "canonical": _normalize_text(page.seo_canonical_url),
    }


def _build_single_view_seo_payload(request, page, content_item):
    page_payload = _build_page_seo_payload(request, page)

    landing = get_vehicle_make_page(content_item)
    if landing:
        return {
            "title": landing.seo_title.strip() or vehicle_make_seo_copy(landing.vehicle_make)["title"],
            "description": landing.seo_description.strip() or vehicle_make_seo_copy(landing.vehicle_make)["description"],
            "image": _to_absolute_url(request, content_item.image_desktop),
            "noindex": bool(landing.seo_noindex or landing.route_page.seo_noindex),
            "canonical": vehicle_make_path(landing),
        }

    if not _is_blog_item(content_item):
        return page_payload

    try:
        blog_meta = content_item.blog_post
    except BlogPost.DoesNotExist:
        return page_payload

    canonical_path = _build_content_item_canonical_path(content_item)
    return {
        "title": _normalize_text(blog_meta.seo_title)
        or _normalize_text(content_item.title)
        or page_payload.get("title"),
        "description": _normalize_text(blog_meta.seo_description)
        or _normalize_text(blog_meta.excerpt)
        or _normalize_text(content_item.description)
        or page_payload.get("description"),
        "image": _to_absolute_url(request, blog_meta.seo_image)
        or _to_absolute_url(request, blog_meta.cover_image_desktop)
        or _to_absolute_url(request, blog_meta.cover_image_tablet)
        or _to_absolute_url(request, blog_meta.cover_image_mobile)
        or _to_absolute_url(request, blog_meta.teaser_image_desktop)
        or _to_absolute_url(request, blog_meta.teaser_image_tablet)
        or _to_absolute_url(request, blog_meta.teaser_image_mobile)
        or page_payload.get("image"),
        "noindex": bool(blog_meta.seo_noindex or page_payload.get("noindex")),
        "canonical": _normalize_text(blog_meta.seo_canonical_url)
        or canonical_path
        or page_payload.get("canonical"),
    }


def _is_blog_item(content_item):
    return (getattr(content_item.content, "name", "") or "").lower() == "bloglist"


def _serialize_related_blog_posts(request, content_item, limit=3):
    try:
        current_meta = content_item.blog_post
    except BlogPost.DoesNotExist:
        return []

    base_queryset = (
        ContentItem.objects
        .select_related("content", "blog_post", "catalog_category")
        .filter(
            content_id=content_item.content_id,
            blog_post__status=BlogStatus.PUBLISHED,
        )
        .exclude(id=content_item.id)
        .order_by("-blog_post__is_featured", "-blog_post__published_at", "-id")
    )

    related_items = []
    if (current_meta.category or "").strip():
        by_category = list(base_queryset.filter(blog_post__category=current_meta.category)[:limit])
        related_items.extend(by_category)
        if len(related_items) < limit:
            remaining = limit - len(related_items)
            excluded_ids = [item.id for item in related_items]
            fallback = list(base_queryset.exclude(id__in=excluded_ids)[:remaining])
            related_items.extend(fallback)
    else:
        related_items = list(base_queryset[:limit])

    return ContentItemSerializer(
        related_items, many=True, context={"request": request, "include_home_translations": True}
    ).data


def _get_blog_list_placement(request):
    placement = (request.query_params.get("placement") or "list").strip().lower()
    if placement not in {"home", "list"}:
        return "list"
    return placement


def _normalize_blog_list_ordering(raw_value, placement):
    allowed_values = {"newest", "oldest", "read_time_asc", "read_time_desc"}
    normalized = (raw_value or "").strip().lower()

    if normalized in allowed_values:
        return normalized

    if placement == "home":
        return "featured"

    return "newest"


def _apply_blog_post_ordering(queryset, ordering):
    if ordering == "featured":
        return queryset.order_by(
            "-blog_post__is_featured",
            "-blog_post__published_at",
            "-id",
        )

    if ordering == "oldest":
        return queryset.order_by(
            "blog_post__published_at",
            "id",
        )

    if ordering == "read_time_asc":
        return queryset.order_by(
            "blog_post__read_time_minutes",
            "-blog_post__published_at",
            "-id",
        )

    if ordering == "read_time_desc":
        return queryset.order_by(
            "-blog_post__read_time_minutes",
            "-blog_post__published_at",
            "-id",
        )

    return queryset.order_by(
        "-blog_post__published_at",
        "-id",
    )



class BlogPostPagination(PageNumberPagination):
    page_size = 9
    page_query_param = "page"

    def get_page_size(self, request):
        placement = _get_blog_list_placement(request)
        if placement == "home":
            return 5
        return 9

    def get_paginated_response(self, data):
        placement = _get_blog_list_placement(self.request)

        return Response(
            {
                "count": self.page.paginator.count,
                "next": self.get_next_link(),
                "previous": self.get_previous_link(),
                "current_page": self.page.number,
                "total_pages": self.page.paginator.num_pages,
                "page_size": self.get_page_size(self.request),
                "placement": placement,
                "results": data,
            }
        )


class PageDetailAPIView(generics.RetrieveAPIView):
    queryset = page_serialization_queryset()
    serializer_class = PageSerializer
    lookup_field = 'slug'


class MenuListAPIView(generics.ListAPIView):
    queryset = Page.objects.filter(show_in_menu=True).order_by('order')
    serializer_class = MenuSerializer

    @cache_api_response(CACHE_GROUP_PAGES_MENU, "CACHE_TTL_MENU")
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)


class SiteSettingsAPIView(APIView):
    @cache_api_response(CACHE_GROUP_PAGES_SITE_SETTINGS, "CACHE_TTL_SITE_SETTINGS")
    def get(self, request):
        site_settings = SiteSettings.objects.first() or SiteSettings(site_name="FlexDrive")
        serializer = SiteSettingsSerializer(site_settings, context={"request": request})
        return Response(serializer.data)


class SitemapEntriesAPIView(APIView):
    def get(self, request):
        entries = []
        static_localized_pages = {
            "catalog", "blogs", "vehicles", "about-us", "contact", "delivery",
            "payment-methods", "returns", "installments", "privacy-policy", "terms",
        }
        home_hero = Component.objects.select_related("page", "component_type").filter(
            page__slug="main", component_type__name="HeroSection", enabled=True,
        ).order_by("position", "id").first()
        home_data = {"slides": hero_slide_payloads(home_hero, request, include_translations=True)} if home_hero else {}
        if home_hero:
            add_hero_translations(home_data, home_hero)

        page_queryset = (
            Page.objects.filter(seo_noindex=False, components__enabled=True)
            .annotate(last_component_update=Max("components__updated_at"))
            .distinct()
            .order_by("slug", "id")
        )
        for page in page_queryset:
            model_landing = get_vehicle_model_page(page)
            if model_landing and not vehicle_model_page_is_public(model_landing):
                continue
            loc = _normalize_sitemap_loc(
                page.seo_canonical_url or _build_page_sitemap_loc(page)
            )
            if not loc:
                continue

            entries.append(
                {
                    "loc": loc,
                    "lastmod": max(filter(None, (page.last_component_update, vehicle_model_lastmod(model_landing)))) if model_landing else page.last_component_update,
                    "locales": list(home_data.get("translations", {})) if page.slug == "main"
                    else list(LANGUAGES) if model_landing or page.slug in static_localized_pages else [],
                }
            )

        category_tree = CategoryTree()
        category_counts, category_lastmods = category_tree.totals()
        published = Product.objects.filter(status=ProductStatus.PUBLISHED)
        localized_counts = {
            locale: category_tree.totals(translated_catalog_products(published, locale))[0]
            for locale in LANGUAGES
        }
        for category in Category.objects.filter(pk__in=category_counts).order_by("slug", "id"):
            if category_tree.noindex(category.pk):
                continue
            loc = _normalize_sitemap_loc(category.seo_canonical_url or f"/catalog/category/{category.slug}")
            if loc:
                entries.append({
                    "loc": loc, "lastmod": max(category.updated_at, category_lastmods.get(category.pk, category.updated_at)),
                    "locales": [locale for locale in LANGUAGES if localized_counts[locale].get(category.pk)
                                and category.catalog_translations.get(locale, {}).get("published")],
                })

        product_queryset = (
            Product.objects.filter(
                status=ProductStatus.PUBLISHED,
                category_id__in=CategoryTree().active_ids,
                seo_noindex=False,
            )
            .select_related("category")
            .order_by("slug", "id")
        )
        for product in product_queryset:
            loc = _normalize_sitemap_loc(
                product.public_canonical_url
            )
            if not loc:
                continue

            entries.append(
                {
                    "loc": loc,
                    "lastmod": product.updated_at,
                    "locales": [locale for locale in LANGUAGES if product.catalog_translations.get(locale, {}).get("published")],
                }
            )

        blog_queryset = (
            ContentItem.objects.select_related("content", "blog_post", "singlePageRoute")
            .filter(
                content__name__iexact="bloglist",
                blog_post__status=BlogStatus.PUBLISHED,
            )
            .exclude(blog_post__seo_noindex=True)
            .exclude(singlePageRoute__seo_noindex=True)
            .order_by("blog_post__published_at", "id")
        )
        for content_item in blog_queryset:
            try:
                blog_meta = content_item.blog_post
            except BlogPost.DoesNotExist:
                continue

            loc = _normalize_sitemap_loc(
                blog_meta.seo_canonical_url or _build_blog_sitemap_loc(content_item)
            )
            if not loc:
                continue

            entries.append(
                {
                    "loc": loc,
                    "lastmod": content_item.effective_updated_at,
                    "locales": [locale for locale in LANGUAGES
                                if all((content_item.home_translations.get(locale, {}).get(field) or "").strip()
                                       for field in ("title", "excerpt", "editor"))],
                }
            )

        for landing in VehicleMakePage.objects.filter(
            is_published=True, seo_noindex=False, route_page__seo_noindex=False,
            vehicle_make__is_active=True,
        ).select_related("content_item__content", "route_page", "vehicle_make"):
            if vehicle_make_page_is_public(landing):
                entries.append({
                    "loc": vehicle_make_path(landing),
                    "lastmod": vehicle_make_lastmod(landing),
                    "locales": list(LANGUAGES),
                })

        entries.extend(collection_sitemap_entries())
        serializer = SitemapEntrySerializer({"entries": entries})
        return Response(serializer.data)


class FooterAPIView(APIView):
    @cache_api_response(CACHE_GROUP_PAGES_FOOTER, "CACHE_TTL_FOOTER")
    def get(self, request):
        footer_settings = FooterSettings.objects.get(pk=1)
        settings_payload = FooterSettingsSerializer(footer_settings).data

        def _group_payload(group_name):
            queryset = (
                Page.objects
                .filter(show_in_footer=True, footer_group=group_name)
                .order_by("footer_order", "order", "id")
            )
            return FooterLinkSerializer(queryset, many=True).data

        return Response(
            {
                **settings_payload,
                "groups": {
                    "navigation": _group_payload(Page.FooterGroup.NAVIGATION),
                    "help": _group_payload(Page.FooterGroup.HELP),
                    "legal": _group_payload(Page.FooterGroup.LEGAL),
                },
            }
        )


class BlogPostListAPIView(generics.ListAPIView):
    serializer_class = ContentItemSerializer
    pagination_class = BlogPostPagination

    def get_serializer_context(self):
        return {**super().get_serializer_context(),
                "include_home_translations": self._locale() is not None or _get_blog_list_placement(self.request) == "home"}

    def _locale(self):
        language = self.request.query_params.get("locale")
        return language if language in ("en", "ru") else None

    def _base_queryset(self):
        queryset = (
            ContentItem.objects
            .select_related("content", "blog_post", "catalog_category")
            .filter(
                content__name__iexact="bloglist",
                blog_post__status=BlogStatus.PUBLISHED,
            )
        )
        language = self._locale()
        if language:
            for field in ("title", "editor", "excerpt"):
                key = f"home_translations__{language}__{field}"
                queryset = queryset.filter(**{f"{key}__isnull": False}).exclude(**{key: ""})
        return queryset

    def _apply_search_and_tag_filters(self, queryset):
        search = (self.request.query_params.get("search") or "").strip()
        if search:
            language = self._locale()
            if language:
                base = f"home_translations__{language}"
                queryset = queryset.filter(
                    Q(**{f"{base}__title__icontains": search})
                    | Q(**{f"{base}__excerpt__icontains": search})
                    | Q(**{f"{base}__editor__icontains": search})
                    | Q(**{f"{base}__category__icontains": search})
                    | Q(blog_post__author_name__icontains=search)
                )
            else:
                queryset = queryset.filter(
                    Q(title__icontains=search)
                    | Q(description__icontains=search)
                    | Q(editor__icontains=search)
                    | Q(blog_post__excerpt__icontains=search)
                    | Q(blog_post__author_name__icontains=search)
                    | Q(blog_post__category__icontains=search)
                    | Q(blog_post__tags__icontains=search)
                )

        tag = (self.request.query_params.get("tag") or "").strip()
        if tag:
            queryset = queryset.filter(blog_post__tags__icontains=tag)

        return queryset

    def _with_optional_category_filter(self, queryset, include_category=True):
        if not include_category:
            return queryset

        category = (self.request.query_params.get("category") or "").strip()
        if category:
            queryset = queryset.filter(blog_post__category__iexact=category)

        return queryset

    def _filtered_queryset(self, include_category=True):
        queryset = self._base_queryset()
        queryset = self._apply_search_and_tag_filters(queryset)
        queryset = self._with_optional_category_filter(queryset, include_category=include_category)
        return queryset

    def _category_facets(self):
        filtered = (
            self._filtered_queryset(include_category=False)
            .exclude(blog_post__category__isnull=True)
            .exclude(blog_post__category__exact="")
        )
        queryset = (
            filtered
            .values("blog_post__category")
            .annotate(count=Count("id"))
            .order_by(Lower("blog_post__category"))
        )

        language = self._locale()
        labels = {}
        if language:
            translated = filtered.order_by("id").values_list("blog_post__category", f"home_translations__{language}__category")
            for category, label in translated:
                if isinstance(label, str) and label.strip():
                    labels.setdefault(category, label.strip())
        return [
            {
                "name": item["blog_post__category"],
                **({"label": labels[item["blog_post__category"]]} if item["blog_post__category"] in labels else {}),
                "count": item["count"],
            }
            for item in queryset
        ]

    def get_queryset(self):
        placement = _get_blog_list_placement(self.request)
        ordering = _normalize_blog_list_ordering(
            self.request.query_params.get("ordering"),
            placement,
        )
        queryset = self._filtered_queryset(include_category=True)
        return _apply_blog_post_ordering(queryset, ordering)

    @cache_api_response(CACHE_GROUP_PAGES_BLOG_LIST, "CACHE_TTL_BLOG_LIST")
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        placement = _get_blog_list_placement(request)

        response.data["ordering"] = _normalize_blog_list_ordering(
            request.query_params.get("ordering"),
            placement,
        )
        response.data["filters"] = {
            "category": (request.query_params.get("category") or "").strip() or None,
            "search": (request.query_params.get("search") or "").strip() or None,
            "tag": (request.query_params.get("tag") or "").strip() or None,
        }
        response.data["facets"] = {
            "categories": self._category_facets(),
        }
        return response


class GetCurrentContentAPIView(APIView):
    def post(self, request):
        if "catalog_path" in request.data:
            # The same CMS/SmartComponent contract, with validated derived data.
            # Resolve publication and fitment existence before returning any page.
            return Response(resolve_landing(request.data["catalog_path"]))
        # Validate before the response cache: older cached alias responses must
        # not bypass the authoritative route check after deployment.
        single_id = request.data.get("single_id")
        if not single_id:
            model_page = Page.objects.select_related("vehicle_model_page__vehicle_model__make").filter(
                slug=request.data.get("slug"), vehicle_model_page__isnull=False,
            ).first()
            if model_page:
                if not vehicle_model_page_is_public(model_page.vehicle_model_page):
                    return Response({"error": "Page not found"}, status=status.HTTP_404_NOT_FOUND)
                return self._vehicle_content_response(request)
        if single_id:
            try:
                content_item = ContentItem.objects.select_related(
                    "content", "blog_post", "catalog_category", "singlePageRoute",
                    "vehicle_make_page__vehicle_make", "vehicle_make_page__route_page",
                ).get(id=single_id)
            except (ContentItem.DoesNotExist, ValueError, TypeError, OverflowError):
                return Response({"error": "ContentItem not found"}, status=status.HTTP_404_NOT_FOUND)

            route_slug = _content_item_route_slug(content_item)
            if not route_slug or request.data.get("slug") != route_slug:
                return Response({"error": "ContentItem not found"}, status=status.HTTP_404_NOT_FOUND)
            landing = get_vehicle_make_page(content_item)
            if (content_item.content.name == "vehicle_brand_cards"
                    and not vehicle_make_page_is_public(landing)):
                return Response({"error": "ContentItem not found"}, status=status.HTTP_404_NOT_FOUND)
            request.canonical_content_item = content_item
            if landing:
                return self._vehicle_content_response(request)
        return self._content_response(request)

    @cache_api_response(CACHE_GROUP_PAGES_CONTENT, "CACHE_TTL_PAGE_CONTENT", include_body=True)
    def _content_response(self, request):
        return self._build_content_response(request)

    @cache_api_response(CACHE_GROUP_VEHICLE_PAGES, "CACHE_TTL_PAGE_CONTENT", include_body=True)
    def _vehicle_content_response(self, request):
        return self._build_content_response(request)

    def _build_content_response(self, request):

        single_id = request.data.get("single_id", None)
        single_slug = request.data.get("single_slug", None)
        page_slug = request.data.get("slug", None)

        secondary_data = {}

        if single_id:
            # SINGLE VIEW
            content_item = request.canonical_content_item

            if _is_blog_item(content_item):
                try:
                    blog_meta = content_item.blog_post
                except BlogPost.DoesNotExist:
                    return Response(
                        {"error": "Blog post metadata not found"},
                        status=status.HTTP_404_NOT_FOUND,
                    )
                if blog_meta.status != BlogStatus.PUBLISHED:
                    return Response(
                        {"error": "ContentItem not found"},
                        status=status.HTTP_404_NOT_FOUND,
                    )

            content = content_item.content
            landing = get_vehicle_make_page(content_item)
            components = Component.objects.filter(content=content, enabled=True)
            if landing:
                components = components.filter(page_id=landing.route_page_id)
            component = (
                components
                .select_related("component_type")
                .order_by("position", "id")
                .first()
            )

            if not component:
                return Response(
                    {"error": "Component not found for this ContentItem"},
                    status=status.HTTP_404_NOT_FOUND
                )

            unic_id = f"{component.component_type.name}_{component.id}"

            # Serialize ContentItem
            content_item_serializer = ContentItemSerializer(content_item, context={
                "request": request, "include_home_translations": _is_blog_item(content_item) or bool(landing),
            })

            # Only the conf payload is used for single views. Serializing the full
            # component here would also query and serialize every sibling item.
            component_serializer = SmartComponentSerializer(component, context={"request": request})
            conf_data = component_serializer.get_conf(component)

            content_name = getattr(content_item.content, "name", None)


            if content_name in INNER_COMPONENT_MAP:
                conf_data["componentName"] = INNER_COMPONENT_MAP[content_name]
            else:
                conf_data["componentName"] = component.component_type.name


            # ავაწყოთ იგივე სტრუქტურა, რაც NORMAL PAGE-ზე:
            payload_data = dict(content_item_serializer.data)
            if landing:
                payload_data["vehicle"] = vehicle_make_payload(landing, request=request)
            if _is_blog_item(content_item):
                payload_data["related_posts"] = _serialize_related_blog_posts(request, content_item)

            secondary_data[unic_id] = {
                "conf": conf_data,
                "data": payload_data
            }

            seo_page = _resolve_page_for_seo(page_slug=page_slug, content_item=content_item)
            actual_slug = (getattr(content_item, "slug", "") or "").strip().strip("/")
            requested_slug = (single_slug or "").strip().strip("/")
            canonical_path = _build_content_item_canonical_path(content_item)
            if requested_slug and requested_slug == actual_slug:
                canonical_path = None

            return Response({
                "secondary": secondary_data,
                "seo": _build_single_view_seo_payload(
                    request,
                    seo_page,
                    content_item,
                ),
                "canonical_path": canonical_path,
            })


        else:
            # NORMAL PAGE
            if page_slug is None:
                return Response({"error": "slug is required"}, status=status.HTTP_400_BAD_REQUEST)

            try:
                page = page_serialization_queryset().get(slug=page_slug)
            except Page.DoesNotExist:
                return Response({"error": "Page not found"}, status=status.HTTP_404_NOT_FOUND)

            model_landing = get_vehicle_model_page(page)
            context = {
                "request": request,
                "include_home_translations": page.slug in {
                    "main", "login", "register", "about-us", "delivery", "order-status",
                    "payment-methods", "installments", "returns", "contact", "privacy-policy", "terms",
                    "vehicles", "blogs",
                } or bool(model_landing),
            }
            for comp in page.enabled_components:
                unic_id = f"{comp.component_type.name}_{comp.id}"
                serializer = SmartComponentSerializer(comp, context=context)
                secondary_data[unic_id] = serializer.data
                if page.slug == "catalog" and comp.component_type.name == "ProductCatalog":
                    secondary_data[unic_id]["data"]["listing_seo"] = page.listing_seo()
                if model_landing and comp.component_type.name == "ProductCatalog":
                    secondary_data[unic_id]["data"]["vehicle_model"] = vehicle_model_payload(model_landing)

            return Response({
                "secondary": secondary_data,
                "seo": _build_page_seo_payload(request, page),
                "canonical_path": None,
            })
