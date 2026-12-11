from unittest.mock import patch

from django.core.exceptions import ValidationError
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
