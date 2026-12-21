from django.urls import reverse
from django.core.cache import cache
from django.test import override_settings
from datetime import timedelta

from django.utils import timezone
from rest_framework.test import APITestCase

from catalog.models import Category, Product, ProductStatus
from pages.models import BlogPost, Component, ComponentType, Content, ContentItem, FooterSettings, Page


class GetCurrentContentAPITests(APITestCase):
    def test_main_page_includes_seeded_value_proposition_component(self):
        response = self.client.post(
            reverse("get-current-content"),
            {"slug": "main"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        value_component = Component.objects.get(
            page__slug="main",
            component_type__name="ValueProposition",
        )
        order_confidence_component = Component.objects.get(
            page__slug="main",
            component_type__name="OrderConfidence",
        )
        vehicle_brand_component = Component.objects.get(
            page__slug="main",
            component_type__name="VehicleBrandSwiper",
        )
        component_key = f"ValueProposition_{value_component.id}"
        component_payload = response.data["secondary"][component_key]
        items = component_payload["data"]["contentData"]["list"]

        self.assertEqual(vehicle_brand_component.position, 40)
        self.assertEqual(value_component.position, 50)
        self.assertEqual(order_confidence_component.position, 60)
        self.assertEqual(
            component_payload["data"]["title"],
            "ავტონაწილების შერჩევა Flex[[Drive]]-თან ერთად",
        )
        self.assertEqual(
            component_payload["data"]["subtitle"],
            "შეარჩიე საჭირო ავტონაწილები ონლაინ, დაზოგე დრო ძებნაზე და მიიღე შეკვეთა შენთვის მოსახერხებელი პირობებით.",
        )
        self.assertEqual(len(items), 3)
        self.assertEqual(
            [item["title"] for item in items],
            [
                "დაზოგე დრო ძებნაზე",
                "ისარგებლე მოქნილი გადახდით",
                "მიიღე შეკვეთა მისამართზე",
            ],
        )
        self.assertEqual(
            [item["description"] for item in items],
            [
                "შეარჩიე საჭირო ავტონაწილები ონლაინ, სხვადასხვა ადგილზე გადაადგილებისა და ხანგრძლივი ძებნის გარეშე.",
                "პროდუქტის შეძენა შეგიძლია სადებეტო ან საკრედიტო ბარათით.",
                "შეკვეთილ ნაწილებს მიიღებ შენთვის მოსახერხებელ მისამართზე, სწრაფად და ორგანიზებულად.",
            ],
        )
        self.assertEqual(
            [item["content_type"] for item in items],
            [
                "value_proposition_card",
                "value_proposition_card",
                "value_proposition_card",
            ],
        )

    def test_main_page_includes_seeded_vehicle_brand_swiper_component(self):
        response = self.client.post(
            reverse("get-current-content"),
            {"slug": "main"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        component = Component.objects.get(
            page__slug="main",
            component_type__name="VehicleBrandSwiper",
        )
        component_key = f"VehicleBrandSwiper_{component.id}"
        component_payload = response.data["secondary"][component_key]
        content_data = component_payload["data"]["contentData"]
        items = content_data["list"]

        self.assertEqual(component.position, 40)
        self.assertEqual(component_payload["conf"]["componentName"], "VehicleBrandSwiper")
        self.assertEqual(component_payload["data"]["title"], "ნაწილები მარკის მიხედვით")
        self.assertEqual(
            component_payload["data"]["subtitle"],
            "აირჩიე ავტომობილის მარკა და პირდაპირ გადადი შესაბამისი ნაწილების კატალოგში.",
        )
        self.assertEqual(component_payload["data"]["buttonText"], "ყველა მარკის ნახვა")
        self.assertEqual(content_data["name"], "vehicle_brand_cards")
        self.assertEqual(content_data["listcount"], 12)
        self.assertEqual(
            [(item["title"], item["slug"], item["content_type"], item["icon_svg"]) for item in items],
            [
                ("Subaru", "subaru", "vehicle_brand", None),
                ("Volkswagen", "volkswagen", "vehicle_brand", None),
                ("Audi", "audi", "vehicle_brand", None),
                ("Honda", "honda", "vehicle_brand", None),
                ("Toyota", "toyota", "vehicle_brand", None),
                ("Ford", "ford", "vehicle_brand", None),
                ("Lexus", "lexus", "vehicle_brand", None),
                ("Mitsubishi", "mitsubishi", "vehicle_brand", None),
                ("Mazda", "mazda", "vehicle_brand", None),
                ("BMW", "bmw", "vehicle_brand", None),
                ("Mercedes", "mercedes", "vehicle_brand", None),
                ("Tesla", "tesla", "vehicle_brand", None),
            ],
        )

    def test_main_page_includes_seeded_order_confidence_component(self):
        response = self.client.post(
            reverse("get-current-content"),
            {"slug": "main"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        component = Component.objects.get(
            page__slug="main",
            component_type__name="OrderConfidence",
        )
        component_key = f"OrderConfidence_{component.id}"
        component_payload = response.data["secondary"][component_key]
        items = component_payload["data"]["contentData"]["list"]

        self.assertEqual(component.position, 60)
        self.assertEqual(
            component_payload["data"]["title"],
            "შეკვეთა Auto[[Mate]]-ზე წინასწარ გასაგებია",
        )
        self.assertEqual(
            component_payload["data"]["subtitle"],
            "ონლაინ ყიდვისას ყველაზე ხშირად რაც აჩენს ეჭვს, აქ წინასწარ ნათელია: პროცესი, რეგისტრაცია, გადახდა და მიწოდება.",
        )
        self.assertEqual(len(items), 4)
        self.assertEqual(
            [item["title"] for item in items],
            [
                "შეარჩიე საჭირო ნაწილი",
                "შეუკვეთე რეგისტრაციის გარეშე",
                "აირჩიე გადახდის მეთოდი",
                "წინასწარ ნახე მიწოდების პირობები",
            ],
        )
        self.assertEqual(
            [item["description"] for item in items],
            [
                "მოძებნე ავტონაწილი ონლაინ და დაამატე კალათაში.",
                "შეკვეთა შეგიძლია ანგარიშის შექმნის გარეშეც დაასრულო.",
                "გადაიხადე ბარათით, განვადებით ან თანხის გაყოფით.",
                "შეკვეთის დასრულებამდე გაეცანი მიწოდების ღირებულებასა და პირობებს.",
            ],
        )
        self.assertEqual(
            [item["content_type"] for item in items],
            ["trust_card", "trust_card", "trust_card", "trust_card"],
        )
        self.assertTrue(all("<svg" in (item["icon_svg"] or "") for item in items))

    def test_main_page_includes_refreshed_how_it_works_component(self):
        response = self.client.post(
            reverse("get-current-content"),
            {"slug": "main"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        component = Component.objects.get(
            page__slug="main",
            component_type__name="HowItWorks",
        )
        component_key = f"HowItWorks_{component.id}"
        component_payload = response.data["secondary"][component_key]
        items = component_payload["data"]["contentData"]["list"]

        self.assertEqual(component.position, 70)
        self.assertEqual(
            component_payload["data"]["title"],
            "აირჩიე გზა შეკვეთამდე Flex[[Drive]]-ზე",
        )
        self.assertEqual(
            component_payload["data"]["subtitle"],
            "შეუკვეთე როგორც სტუმარმა ან გამოიყენე ანგარიში დამატებითი შესაძლებლობებისთვის.",
        )
        self.assertEqual(len(items), 14)
        self.assertEqual(
            [(item["content_type"], item["title"]) for item in items],
            [
                ("guest_tab", "სტუმრად ყიდვა"),
                ("registered_tab", "ანგარიშით ყიდვა"),
                ("guest_step", "მოძებნე საჭირო ნაწილი"),
                ("guest_step", "აირჩიე ყიდვის გზა"),
                ("guest_step", "შეავსე მონაცემები"),
                ("guest_step", "მიიღე შეკვეთის ნომერი"),
                ("guest_card", "სტუმრად ყიდვა სწრაფია"),
                ("registered_step", "სასურველი ნაწილების შენახვა"),
                ("registered_step", "შენახული მისამართები"),
                ("registered_step", "შეკვეთის სტატუსის კონტროლი"),
                ("registered_step", "შეკვეთების ისტორია"),
                ("registered_card", "ჯერ არ გაქვს ანგარიში?"),
                ("registered_card", "შენახული მისამართები"),
                ("registered_card", "შეკვეთების ისტორია"),
            ],
        )

    def test_privacy_policy_page_includes_seeded_component(self):
        response = self.client.post(
            reverse("get-current-content"),
            {"slug": "privacy-policy"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        component = Component.objects.get(
            page__slug="privacy-policy",
            component_type__name="PrivacyPolicy",
        )
        component_key = f"PrivacyPolicy_{component.id}"
        component_payload = response.data["secondary"][component_key]
        items = component_payload["data"]["contentData"]["list"]

        self.assertEqual(component.position, 10)
        self.assertEqual(
            component_payload["data"]["title"],
            "კონფიდენციალურობის პოლიტიკა",
        )
        self.assertEqual(
            component_payload["data"]["subtitle"],
            "ამ გვერდზე მოკლედ არის აღწერილი რა მონაცემებს ამუშავებს FlexDrive, რისთვის ვიყენებთ მათ, ვის შეიძლება გადაეცეს ინფორმაცია და როგორ შეგიძლიათ თქვენი უფლებებით სარგებლობა.",
        )
        self.assertEqual(component_payload["data"]["contentData"]["listcount"], 5)
        self.assertEqual(
            [item["title"] for item in items],
            [
                "რა მონაცემებს ვამუშავებთ",
                "რისთვის ვიყენებთ მონაცემებს",
                "ქუქები, ანალიტიკა და მარკეტინგი",
                "ვის შეიძლება გადაეცეს ინფორმაცია",
                "შენახვა, უსაფრთხოება და უფლებები",
            ],
        )
        self.assertTrue(all(item["content_type"] == "policy_section" for item in items))
        self.assertTrue(all(item["editor"] for item in items))

    def test_terms_page_includes_seeded_component(self):
        response = self.client.post(
            reverse("get-current-content"),
            {"slug": "terms"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        component = Component.objects.get(
            page__slug="terms",
            component_type__name="Terms",
        )
        component_key = f"Terms_{component.id}"
        component_payload = response.data["secondary"][component_key]
        items = component_payload["data"]["contentData"]["list"]

        self.assertEqual(component.position, 10)
        self.assertEqual(component_payload["data"]["title"], "წესები და პირობები")
        self.assertEqual(
            component_payload["data"]["subtitle"],
            "ეს გვერდი აღწერს FlexDrive-ზე საიტის გამოყენების, ანგარიშის, ავტონაწილების შერჩევის, შეკვეთის, გადახდის, მიწოდებისა და დაბრუნების ძირითად პირობებს. დეტალური ინსტრუქციები შესაბამის გვერდებზეა მოცემული.",
        )
        self.assertEqual(component_payload["data"]["contentData"]["listcount"], 10)
        self.assertEqual(
            [item["title"] for item in items],
            [
                "მოვაჭრის მონაცემები და პირობების მოქმედება",
                "საიტის გამოყენება, ანგარიში და სტუმრის შეკვეთა",
                "პროდუქტის ინფორმაცია და თავსებადობა",
                "ფასი, მარაგი და ტექნიკური შეცდომები",
                "შეკვეთის განთავსება და დადასტურება",
                "გადახდის პირობები",
                "მიწოდების მოკლე პირობები",
                "გაუქმება, დაბრუნება და დამონტაჟებული ნაწილი",
                "იურიდიული პირები და B2B შეკვეთები",
                "კონფიდენციალურობა, უსაფრთხოება და ცვლილებები",
            ],
        )
        self.assertTrue(all(item["content_type"] == "terms_section" for item in items))
        self.assertTrue(all(item["editor"] for item in items))

    def test_delivery_page_includes_seeded_component(self):
        response = self.client.post(
            reverse("get-current-content"),
            {"slug": "delivery"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        component = Component.objects.get(
            page__slug="delivery",
            component_type__name="Delivery",
        )
        component_key = f"Delivery_{component.id}"
        component_payload = response.data["secondary"][component_key]
        items = component_payload["data"]["contentData"]["list"]

        self.assertEqual(component.position, 10)
        self.assertEqual(component_payload["data"]["title"], "მიწოდების პირობები")
        self.assertEqual(
            component_payload["data"]["subtitle"],
            "თბილისში სტანდარტული მიტანა — 1–2 სამუშაო დღეში; სწრაფი — იმავე ან მომდევნო სამუშაო დღეს. რეგიონებში — 3–5 სამუშაო დღეში. მიტანის ფასი ჩანს ჩექაუთში.",
        )
        self.assertEqual(component_payload["data"]["contentData"]["listcount"], 4)
        self.assertEqual(
            [item["title"] for item in items],
            [
                "როდის იწყება მიწოდების ვადა",
                "მიწოდების ვადები",
                "მისამართი და ჩაბარება",
                "შეფერხებები და დახმარება",
            ],
        )
        self.assertTrue(all(item["content_type"] == "delivery_section" for item in items))
        self.assertTrue(all(item["editor"] for item in items))

    def test_page_payload_includes_catalog_category_for_content_items(self):
        page, _ = Page.objects.get_or_create(name="მთავარი", slug="main")
        component_type = ComponentType.objects.create(name="ProblemSolvingTest")
        content = Content.objects.create(name="problem_solving_cards_test")
        category = Category.objects.create(
            name="Interior Test",
            slug="interior-test",
            sort_order=1,
            is_active=True,
        )
        Component.objects.bulk_create(
            [
                Component(
                    page=page,
                    component_type=component_type,
                    content=content,
                    title="რა პრობლემას გიგვარებს AutoMate",
                    subtitle="ავტომობილის ყოველდღიური გამოყენება ბევრ პატარა შეუსაბამობას ქმნის.",
                    enabled=True,
                )
            ]
        )
        component = Component.objects.get(component_type=component_type, content=content)
        ContentItem.objects.bulk_create(
            [
                ContentItem(
                    content=content,
                    title="არეული სალონი",
                    description="ორგანიზატორები და პრაქტიკული აქსესუარები.",
                    content_type="problem_card",
                    position=1,
                    icon_svg="<svg xmlns='http://www.w3.org/2000/svg'></svg>",
                    catalog_category=category,
                )
            ]
        )

        response = self.client.post(
            reverse("get-current-content"),
            {"slug": "main"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        component_key = f"{component_type.name}_{component.id}"
        component_payload = response.data["secondary"][component_key]
        item_payload = component_payload["data"]["contentData"]["list"][0]

        self.assertEqual(item_payload["catalog_category"]["id"], category.id)
        self.assertEqual(item_payload["catalog_category"]["name"], "Interior Test")
        self.assertEqual(item_payload["catalog_category"]["slug"], "interior-test")

    def test_page_payload_orders_components_by_position(self):
        page = Page.objects.create(name="Ordering Page", slug="ordering-page")
        content_a = Content.objects.create(name="ordering_component_a")
        content_b = Content.objects.create(name="ordering_component_b")
        type_a = ComponentType.objects.create(name="OrderingComponentA")
        type_b = ComponentType.objects.create(name="OrderingComponentB")

        Component.objects.bulk_create(
            [
                Component(
                    page=page,
                    component_type=type_a,
                    content=content_a,
                    title="Later component",
                    position=20,
                    enabled=True,
                ),
                Component(
                    page=page,
                    component_type=type_b,
                    content=content_b,
                    title="Earlier component",
                    position=10,
                    enabled=True,
                ),
            ]
        )

        response = self.client.post(
            reverse("get-current-content"),
            {"slug": "ordering-page"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(response.data["secondary"].keys()),
            [
                f"{type_b.name}_{Component.objects.get(component_type=type_b).id}",
                f"{type_a.name}_{Component.objects.get(component_type=type_a).id}",
            ],
        )

    def test_bloglist_payload_keeps_published_filter_and_featured_order(self):
        page = Page.objects.create(name="Blog CMS Page", slug="blog-cms-page")
        component_type = ComponentType.objects.create(name="BlogCMSComponent")
        blog_content, _ = Content.objects.get_or_create(name="bloglist")
        blog_content.items.all().delete()
        component = Component.objects.create(
            page=page,
            component_type=component_type,
            content=blog_content,
            enabled=True,
        )

        older_item = ContentItem.objects.create(
            content=blog_content,
            title="Older published",
            position=1,
        )
        BlogPost.objects.create(
            content_item=older_item,
            status="published",
            published_at=timezone.now() - timedelta(days=2),
        )

        featured_item = ContentItem.objects.create(
            content=blog_content,
            title="Featured published",
            position=2,
        )
        BlogPost.objects.create(
            content_item=featured_item,
            status="published",
            published_at=timezone.now() - timedelta(days=3),
            is_featured=True,
        )

        draft_item = ContentItem.objects.create(
            content=blog_content,
            title="Draft item",
            position=3,
        )
        BlogPost.objects.create(
            content_item=draft_item,
            status="draft",
        )

        response = self.client.post(
            reverse("get-current-content"),
            {"slug": page.slug},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        content_data = response.data["secondary"][
            f"{component_type.name}_{component.id}"
        ]["data"]["contentData"]
        self.assertEqual(content_data["listcount"], 2)
        self.assertEqual(
            [item["title"] for item in content_data["list"]],
            ["Featured published", "Older published"],
        )


@override_settings(CACHE_ENABLED=False)
class CMSPageQueryBudgetTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.page = Page.objects.create(
            name="CMS Query Budget",
            slug="cms-query-budget",
        )
        category = Category.objects.create(
            name="CMS Query Budget Category",
            slug="cms-query-budget-category",
            is_active=True,
        )

        for index in range(12):
            component_type = ComponentType.objects.create(
                name=f"CMSQueryBudgetComponent{index}",
            )
            content = Content.objects.create(
                name=f"cms_query_budget_content_{index}",
            )
            Component.objects.create(
                page=cls.page,
                component_type=component_type,
                content=content,
                position=index,
                enabled=True,
            )
            ContentItem.objects.create(
                content=content,
                title=f"CMS query budget item {index}",
                content_type="query_budget_item",
                catalog_category=category,
                position=index,
            )

        disabled_type = ComponentType.objects.create(
            name="CMSQueryBudgetDisabledComponent",
        )
        disabled_content = Content.objects.create(
            name="cms_query_budget_disabled_content",
        )
        Component.objects.create(
            page=cls.page,
            component_type=disabled_type,
            content=disabled_content,
            position=100,
            enabled=False,
        )

    def test_get_current_content_query_count_is_constant_for_many_components(self):
        with self.assertNumQueries(3):
            response = self.client.post(
                reverse("get-current-content"),
                {"slug": self.page.slug},
                format="json",
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["secondary"]), 12)

    def test_page_detail_query_count_is_constant_for_many_components(self):
        with self.assertNumQueries(3):
            response = self.client.get(
                reverse("page-detail", kwargs={"slug": self.page.slug}),
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["components"]), 12)


class SitemapEntriesAPITests(APITestCase):
    def test_sitemap_endpoint_returns_only_indexable_entries(self):
        page_content = Content.objects.create(name="sitemap_page_content")
        page_component_type = ComponentType.objects.create(name="SitemapPageComponent")

        main_page, _ = Page.objects.update_or_create(
            slug="main",
            defaults={"name": "Main", "seo_noindex": False},
        )
        blogs_page, _ = Page.objects.update_or_create(
            slug="blogs",
            defaults={"name": "Blogs", "seo_noindex": False},
        )
        hidden_page = Page.objects.create(
            name="Hidden Page",
            slug="hidden-page",
            seo_noindex=True,
        )

        Component.objects.create(
            page=main_page,
            component_type=page_component_type,
            content=page_content,
            enabled=True,
        )
        Component.objects.create(
            page=blogs_page,
            component_type=page_component_type,
            content=page_content,
            enabled=True,
        )
        Component.objects.create(
            page=hidden_page,
            component_type=page_component_type,
            content=page_content,
            enabled=True,
        )

        visible_category = Category.objects.create(
            name="Interior Sitemap",
            slug="interior-sitemap",
            is_active=True,
            sort_order=1,
            catalog_translations={
                "en": {"name": "Interior", "published": True},
                "ru": {"name": "Интерьер", "published": True},
            },
        )
        hidden_category = Category.objects.create(
            name="Hidden Sitemap Category",
            slug="hidden-sitemap-category",
            is_active=True,
            sort_order=2,
            seo_noindex=True,
        )

        visible_product = Product.objects.create(
            category=visible_category,
            name="Visible Sitemap Product",
            slug="visible-sitemap-product",
            sku="VISIBLE-SITEMAP-1",
            internal_sku="FD-02-9101",
            short_description="Visible sitemap product",
            description="Visible sitemap product",
            catalog_translations={
                "en": {"name": "Visible product", "published": True},
                "ru": {"name": "Товар", "published": False},
            },
            price="99.00",
            stock_qty=5,
            status=ProductStatus.PUBLISHED,
        )
        Product.objects.create(
            category=visible_category,
            name="Draft Sitemap Product",
            slug="draft-sitemap-product",
            sku="DRAFT-SITEMAP-1",
            internal_sku="FD-02-9102",
            price="79.00",
            stock_qty=5,
            status=ProductStatus.DRAFT,
        )
        hidden_product = Product.objects.create(
            category=visible_category,
            name="Hidden Sitemap Product",
            slug="hidden-sitemap-product",
            sku="HIDDEN-SITEMAP-1",
            internal_sku="FD-02-9103",
            price="109.00",
            stock_qty=5,
            status=ProductStatus.PUBLISHED,
            seo_noindex=True,
        )
        Product.objects.create(
            category=hidden_category,
            name="Hidden Category Product",
            slug="hidden-category-product",
            sku="HIDDEN-CATEGORY-1",
            internal_sku="FD-02-9104",
            price="119.00",
            stock_qty=5,
            status=ProductStatus.PUBLISHED,
        )

        blog_content, _ = Content.objects.get_or_create(name="bloglist")
        visible_blog_item = ContentItem.objects.create(
            content=blog_content,
            title="Visible Sitemap Blog",
            slug="visible-sitemap-blog",
            content_type="blogs",
            singlePageRoute=blogs_page,
            home_translations={
                "en": {"title": "Article", "excerpt": "Summary", "editor": "<p>Article</p>"},
                "ru": {"title": "Статья", "excerpt": "Обзор"},
            },
        )
        BlogPost.objects.create(
            content_item=visible_blog_item,
            status="published",
            published_at=timezone.now(),
        )

        hidden_blog_item = ContentItem.objects.create(
            content=blog_content,
            title="Hidden Sitemap Blog",
            slug="hidden-sitemap-blog",
            content_type="blogs",
            singlePageRoute=blogs_page,
        )
        BlogPost.objects.create(
            content_item=hidden_blog_item,
            status="published",
            published_at=timezone.now(),
            seo_noindex=True,
        )

        response = self.client.get(reverse("sitemap-entries"))

        self.assertEqual(response.status_code, 200)
        entries = {entry["loc"]: entry for entry in response.data["entries"]}
        locs = set(entries)

        self.assertIn("/", locs)
        self.assertIn("/blogs", locs)
        self.assertNotIn("/hidden-page", locs)

        self.assertIn("/catalog/category/interior-sitemap", locs)
        self.assertNotIn("/catalog/category/hidden-sitemap-category", locs)

        self.assertIn("/catalog/visible-sitemap-product-fd-02-9101", locs)
        self.assertNotIn(f"/catalog/{visible_product.slug}", locs)
        self.assertNotIn(f"/catalog/{hidden_product.public_slug}", locs)
        self.assertNotIn("/catalog/draft-sitemap-product", locs)

        self.assertIn(f"/blogs/{visible_blog_item.id}-visible-sitemap-blog", locs)
        self.assertNotIn(f"/blogs/{hidden_blog_item.id}-hidden-sitemap-blog", locs)
        self.assertEqual(entries["/catalog/category/interior-sitemap"]["locales"], ["en"])
        self.assertEqual(entries[f"/catalog/{visible_product.public_slug}"]["locales"], ["en"])
        self.assertEqual(entries[f"/blogs/{visible_blog_item.id}-visible-sitemap-blog"]["locales"], ["en"])


class FooterAPITests(APITestCase):
    def test_tiktok_is_optional_and_uses_the_saved_admin_url(self):
        settings, _ = FooterSettings.objects.update_or_create(
            pk=1, defaults={"tiktok_url": "https://www.tiktok.com/@flexdrive-test"},
        )
        response = self.client.get(reverse("footer"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [item for item in response.data["socials"] if item["type"] == "tiktok"],
            [{"type": "tiktok", "label": "TikTok", "url": settings.tiktok_url}],
        )
        for empty_value in (None, ""):
            settings.tiktok_url = empty_value
            settings.save(update_fields=["tiktok_url"])
            response = self.client.get(reverse("footer"))
            self.assertEqual(response.status_code, 200)
            self.assertFalse(any(item["type"] == "tiktok" for item in response.data["socials"]))

    def test_linkedin_is_optional_and_uses_the_saved_admin_url(self):
        settings, _ = FooterSettings.objects.update_or_create(
            pk=1, defaults={"linkedin_url": "https://www.linkedin.com/company/flexdrive-test/"},
        )
        response = self.client.get(reverse("footer"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [item for item in response.data["socials"] if item["type"] == "linkedin"],
            [{"type": "linkedin", "label": "LinkedIn", "url": settings.linkedin_url}],
        )
        for empty_value in (None, ""):
            settings.linkedin_url = empty_value
            settings.save(update_fields=["linkedin_url"])
            response = self.client.get(reverse("footer"))
            self.assertEqual(response.status_code, 200)
            self.assertFalse(any(item["type"] == "linkedin" for item in response.data["socials"]))

    def test_footer_endpoint_returns_grouped_links_and_settings(self):
        FooterSettings.objects.update_or_create(
            pk=1,
            defaults={
                "brand_name": "AutoMate",
                "brand_description": "აქსესუარების მარტივი არჩევანი ერთ სივრცეში.",
                "trust_item_1": "მარტივი შეკვეთა",
                "trust_item_2": "სწრაფი მიწოდება",
                "trust_item_3": "უსაფრთხო გადახდა",
                "phone": "+995 500 00 00 00",
                "email": "support@automate.ge",
                "working_hours": "ორშ-პარ, 10:00 - 19:00",
                "city": "თბილისი, საქართველო",
                "instagram_url": "https://instagram.com/automate",
                "facebook_url": "https://facebook.com/automate",
                "copyright_text": "© 2026 AutoMate. ყველა უფლება დაცულია.",
            },
        )

        Page.objects.update_or_create(
            slug="main",
            defaults={
                "name": "მთავარი",
                "show_in_footer": True,
                "footer_group": Page.FooterGroup.NAVIGATION,
                "footer_order": 20,
            },
        )
        Page.objects.update_or_create(
            slug="catalog",
            defaults={
                "name": "კატალოგი",
                "show_in_footer": True,
                "footer_group": Page.FooterGroup.NAVIGATION,
                "footer_order": 10,
            },
        )
        Page.objects.update_or_create(
            slug="delivery",
            defaults={
                "name": "მიწოდება",
                "show_in_footer": True,
                "footer_group": Page.FooterGroup.HELP,
                "footer_order": 10,
            },
        )
        Page.objects.update_or_create(
            slug="privacy-policy",
            defaults={
                "name": "კონფიდენციალურობა",
                "show_in_footer": True,
                "footer_group": Page.FooterGroup.LEGAL,
                "footer_order": 10,
                "footer_label": "კონფიდენციალურობა",
            },
        )

        Page.objects.update_or_create(
            slug="terms",
            defaults={
                "name": "წესები და პირობები",
                "show_in_footer": True,
                "footer_group": Page.FooterGroup.LEGAL,
                "footer_order": 20,
                "footer_label": "წესები და პირობები",
            },
        )

        response = self.client.get(reverse("footer"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["brand"]["name"], "AutoMate")
        self.assertEqual(
            response.data["trust_items"],
            ["მარტივი შეკვეთა", "სწრაფი მიწოდება", "უსაფრთხო გადახდა"],
        )
        self.assertEqual(response.data["contact"]["email"], "support@automate.ge")
        self.assertEqual(
            [item["slug"] for item in response.data["groups"]["navigation"][:2]],
            ["catalog", "main"],
        )
        self.assertEqual(
            response.data["groups"]["navigation"][1]["url"],
            "/",
        )
        self.assertEqual(
            response.data["groups"]["help"][0]["slug"],
            "delivery",
        )
        self.assertEqual(
            [item["slug"] for item in response.data["groups"]["legal"][:2]],
            ["privacy-policy", "terms"],
        )
        self.assertEqual(
            [item["label"] for item in response.data["groups"]["legal"][:2]],
            ["კონფიდენციალურობა", "წესები და პირობები"],
        )
        self.assertEqual(
            [item["type"] for item in response.data["socials"]],
            ["email", "instagram", "facebook"],
        )


@override_settings(
    CACHE_ENABLED=True,
    CACHES={
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": "pages-cache-tests",
            "TIMEOUT": None,
        }
    },
)
class PublicPagesCacheTests(APITestCase):
    def setUp(self):
        cache.clear()
        BlogPost.objects.all().delete()
        Component.objects.all().delete()
        ContentItem.objects.all().delete()
        Content.objects.all().delete()
        ComponentType.objects.all().delete()
        FooterSettings.objects.all().delete()
        Page.objects.all().delete()

    def tearDown(self):
        cache.clear()

    def test_footer_cache_invalidates_when_tiktok_url_is_saved(self):
        settings = FooterSettings.objects.create()
        first_response = self.client.get(reverse("footer"))
        cached_response = self.client.get(reverse("footer"))
        self.assertEqual(first_response.status_code, 200)
        self.assertEqual(first_response.headers["X-Cache-Status"], "MISS")
        self.assertEqual(cached_response.headers["X-Cache-Status"], "HIT")
        self.assertFalse(any(item["type"] == "tiktok" for item in cached_response.data["socials"]))

        settings.tiktok_url = "https://www.tiktok.com/@flexdrive-test"
        with self.captureOnCommitCallbacks(execute=True):
            settings.save(update_fields=["tiktok_url"])

        response = self.client.get(reverse("footer"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["X-Cache-Status"], "MISS")
        self.assertEqual(
            [item for item in response.data["socials"] if item["type"] == "tiktok"],
            [{"type": "tiktok", "label": "TikTok", "url": settings.tiktok_url}],
        )

    def test_menu_endpoint_returns_miss_then_hit_and_invalidates_on_page_save(self):
        page = Page.objects.create(
            name="Catalog",
            slug="catalog",
            show_in_menu=True,
            order=1,
            menu_name_ru="Каталог",
        )

        first_response = self.client.get(reverse("menu"))
        second_response = self.client.get(reverse("menu"))

        page.name = "Updated Catalog"
        page.menu_name_en = "Parts Catalog"
        with self.captureOnCommitCallbacks(execute=True):
            page.save()

        third_response = self.client.get(reverse("menu"))

        self.assertEqual(first_response.status_code, 200)
        self.assertEqual(first_response.headers["X-Cache-Status"], "MISS")
        self.assertEqual(second_response.headers["X-Cache-Status"], "HIT")
        self.assertEqual(second_response.data[0]["localized_names"], {"ru": "Каталог"})
        self.assertEqual(third_response.headers["X-Cache-Status"], "MISS")
        self.assertEqual(third_response.data[0]["name"], "Updated Catalog")
        self.assertEqual(third_response.data[0]["localized_names"], {"en": "Parts Catalog", "ru": "Каталог"})

    def test_get_current_content_returns_miss_then_hit_and_invalidates_on_content_item_save(self):
        page = Page.objects.create(name="Main", slug="main")
        component_type = ComponentType.objects.create(name="CacheCards")
        content = Content.objects.create(name="cache_cards")
        component = Component.objects.create(
            page=page,
            component_type=component_type,
            content=content,
            title="Cached cards",
            enabled=True,
            position=1,
        )
        item = ContentItem.objects.create(
            content=content,
            title="First item",
            content_type="card",
            position=1,
        )

        first_response = self.client.post(
            reverse("get-current-content"),
            {"slug": "main"},
            format="json",
        )
        second_response = self.client.post(
            reverse("get-current-content"),
            {"slug": "main"},
            format="json",
        )

        item.title = "Updated item"
        with self.captureOnCommitCallbacks(execute=True):
            item.save()

        third_response = self.client.post(
            reverse("get-current-content"),
            {"slug": "main"},
            format="json",
        )

        component_key = f"{component_type.name}_{component.id}"
        third_item_title = third_response.data["secondary"][component_key]["data"]["contentData"]["list"][0]["title"]

        self.assertEqual(first_response.status_code, 200)
        self.assertEqual(first_response.headers["X-Cache-Status"], "MISS")
        self.assertEqual(second_response.headers["X-Cache-Status"], "HIT")
        self.assertEqual(third_response.headers["X-Cache-Status"], "MISS")
        self.assertEqual(third_item_title, "Updated item")



