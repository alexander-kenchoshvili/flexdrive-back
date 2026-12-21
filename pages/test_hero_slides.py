from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import TestCase, RequestFactory

from .hero import is_internal_hero_url
from .models import Component, ComponentType, HeroSlide, Page
from .querysets import page_serialization_queryset
from .serializers import ComponentSerializer, SmartComponentSerializer


class HeroSlideTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.page = Page.objects.create(name="Hero Test", slug="hero-test")
        cls.hero = Component.objects.create(page=cls.page,
            component_type=ComponentType.objects.get_or_create(name="HeroSection")[0],
            title="არსებული განვადება", subtitle="არსებული აღწერა", button_text="კატალოგი",
            image_mobile="components/old.webp")

    def payload(self, component=None):
        return SmartComponentSerializer(component or self.hero,
            context={"request": RequestFactory().get("/")}).data["data"]

    def slide(self, **kwargs):
        return HeroSlide.objects.create(component=self.hero, title="ახალი სლაიდი",
            image_mobile="hero_slides/mobile.webp", **kwargs)

    def test_legacy_first_banner_keeps_all_its_fields(self):
        before = self.payload()
        self.slide()
        after = self.payload()
        self.assertEqual({k: v for k, v in before.items() if k != "slides"},
                         {k: v for k, v in after.items() if k != "slides"})
        self.assertEqual(len(after["slides"]), 1)
        self.assertEqual(after["slides"][0]["buttonUrl"], "/catalog")
        self.assertEqual(after["slides"][0]["image"]["mobile"], "http://testserver/media/hero_slides/mobile.webp")

    def test_only_enabled_slides_are_sent_in_editor_order(self):
        later = self.slide(position=5)
        first = self.slide(position=1)
        self.slide(enabled=False)
        self.assertEqual([s["id"] for s in self.payload()["slides"]], [first.pk, later.pk])

    def test_page_detail_and_smart_component_agree_on_additional_slides(self):
        self.slide()
        detail = ComponentSerializer(self.hero, context={"request": RequestFactory().get("/")}).data
        self.assertEqual(detail["slides"], self.payload()["slides"])

    def test_unsafe_urls_rejected_and_bulk_invalid_rows_not_published(self):
        for url in ("//evil.test", "/%2Fevil.test", "/\\evil.test", "javascript:alert(1)",
                    "https://evil.test", "/\nevil", "/%5cevil.test"):
            self.assertFalse(is_internal_hero_url(url))
            with self.assertRaises(ValidationError):
                self.slide(button_url=url)
        row = self.slide()
        HeroSlide.objects.filter(pk=row.pk).update(button_url="//evil.test")
        self.assertEqual(self.payload()["slides"], [])
        self.assertTrue(is_internal_hero_url("/catalog?category=lights"))

    def test_enabled_requires_image_and_non_hero_parent_rejected(self):
        with self.assertRaises(ValidationError):
            HeroSlide.objects.create(component=self.hero, title="No image")
        other = Component.objects.create(page=self.page,
            component_type=ComponentType.objects.create(name="Other"))
        with self.assertRaises(ValidationError):
            HeroSlide.objects.create(component=other, title="Wrong parent", enabled=False)
        self.assertNotIn("slides", self.payload(other))

    def test_prefetch_avoids_per_component_slide_queries(self):
        self.slide()
        page = page_serialization_queryset().get(pk=self.page.pk)
        with self.assertNumQueries(0):
            self.assertEqual(len(self.payload(page.enabled_components[0])["slides"]), 1)

    def test_slide_save_and_delete_invalidate_existing_page_cache(self):
        with patch("pages.signals.invalidate_groups") as invalidate:
            with self.captureOnCommitCallbacks(execute=True):
                slide = self.slide()
            self.assertTrue(invalidate.called)
            invalidate.reset_mock()
            with self.captureOnCommitCallbacks(execute=True):
                slide.delete()
            self.assertTrue(invalidate.called)

    def test_admin_manages_copy_and_home_only_exposes_complete_published_language(self):
        self.page.slug = "main"
        # The seeded main page may already exist in a migrated test database.
        Page.objects.filter(slug="main").exclude(pk=self.page.pk).update(slug="original-main-test")
        self.page.save(update_fields=["slug"])
        self.hero.page = self.page
        request = RequestFactory().get("/")
        request.user = get_user_model()(is_staff=True, is_superuser=True)
        component_admin = admin.site._registry[Component]
        form_type = component_admin.get_form(request, self.hero)
        data = {"page": self.page.pk, "component_type": self.hero.component_type_id,
                "position": 0, "enabled": True, "title": self.hero.title,
                "subtitle": self.hero.subtitle, "button_text": self.hero.button_text,
                "ru_title": "Заголовок", "ru_subtitle": "Описание", "ru_published": True,
                "en_title": "Draft"}
        invalid = form_type(data, instance=self.hero)
        self.assertIn("ru_button_text", invalid.errors)
        form = form_type({**data, "ru_button_text": "Каталог"}, instance=self.hero)
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        self.assertEqual(self.payload()["translations"]["ru"]["title"], "Заголовок")
        self.assertNotIn("en", self.payload()["translations"])
        slide = self.slide()
        self.assertNotIn("translations", self.payload())
        slide.hero_translations = {"ru": {"title": "Второй слайд", "button_text": "Каталог", "published": True}}
        slide.save(update_fields=["hero_translations"])
        self.assertEqual(self.payload()["slides"][0]["translations"]["ru"]["title"], "Второй слайд")
