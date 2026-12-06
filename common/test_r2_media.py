from io import BytesIO, StringIO
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from unittest.mock import Mock, patch

from botocore.exceptions import ClientError
from django.core.exceptions import ImproperlyConfigured, SuspiciousFileOperation
from django.core.files.base import ContentFile
from django.core.management import call_command
from django.db import connection
from django.test import SimpleTestCase, TransactionTestCase, override_settings
from rest_framework.test import APIRequestFactory
from PIL import Image

from common.media_renderers import MediaJSONRenderer
from common.media_transfer import (
    TransferJournal, build_manifest, copy_file, manifest_digest, process_lock, readonly_inventory, run_copy, verify_public_delivery,
)
from common.r2_media import cloudinary_source_url, cloudinary_urls, imported_key, object_key, public_base_url
from common.r2_storage import R2MediaStorage
from common.storage_backends import CloudinaryMediaStorage


R2_SETTINGS = dict(
    CLOUDINARY_CLOUD_NAME="media-test", CLOUDINARY_API_KEY="test", CLOUDINARY_API_SECRET="test",
    CLOUDINARY_SHARED_MEDIA=True, R2_ACCOUNT_ID="a" * 32, R2_BUCKET_NAME="test-media",
    R2_ACCESS_KEY_ID="test", R2_SECRET_ACCESS_KEY="test", R2_PUBLIC_BASE_URL="https://media.example.test",
    R2_MAX_FILE_BYTES=64 * 1024 * 1024,
)


class Body(BytesIO):
    def iter_chunks(self, chunk_size):
        while chunk := self.read(chunk_size):
            yield chunk


class FakeR2:
    def __init__(self):
        self.files = {}
        self.puts = 0
        self.gets = 0
        self.heads = 0

    def head_object(self, *, Bucket, Key):
        self.heads += 1
        if Key not in self.files:
            raise ClientError({"ResponseMetadata": {"HTTPStatusCode": 404}}, "HeadObject")
        item = self.files[Key]
        return {"ContentLength": len(item["data"]), "Metadata": item["metadata"],
                "ContentType": item["content_type"], "ETag": item["etag"]}

    def put_object(self, *, Key, Body, IfNoneMatch, Metadata, ContentType, **kwargs):
        assert IfNoneMatch == "*"
        if Key in self.files:
            raise ClientError({"ResponseMetadata": {"HTTPStatusCode": 412}}, "PutObject")
        data = Body.read()
        assert hashlib.sha256(data).hexdigest() == Metadata["sha256"]
        self.files[Key] = {"data": data, "metadata": Metadata, "content_type": ContentType,
                           "etag": hashlib.md5(data).hexdigest()}
        self.puts += 1

    def get_object(self, *, Bucket, Key):
        self.gets += 1
        return {**self.head_object(Bucket=Bucket, Key=Key), "Body": Body(self.files[Key]["data"])}


class Source:
    def __init__(self, data=b"exact ready cropped webp", status=200, content_type="image/webp"):
        self.data, self.status_code = data, status
        self.headers = {"Content-Type": content_type}

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def iter_content(self, chunk_size):
        yield self.data


def manifest_for(*names):
    entries = [{"key": imported_key(cloudinary_source_url(name)), "source_url": cloudinary_source_url(name), "references": []}
               for name in names]
    manifest = {"version": 1, "cloud_name": "media-test", "entries": entries}
    manifest["digest"] = manifest_digest(manifest)
    return manifest


@override_settings(**R2_SETTINGS)
class R2MediaTests(SimpleTestCase):
    def setUp(self):
        self.remote = FakeR2()
        self.storage = R2MediaStorage()
        self.storage.client = self.remote

    def test_legacy_url_has_exact_same_identity_as_cloudinary_and_text_references(self):
        name = "v1783414000/catalog/original.webp"
        self.assertEqual(cloudinary_source_url(name), CloudinaryMediaStorage().url(name))
        source = cloudinary_source_url(name)
        self.assertEqual(object_key(name), imported_key(source))
        self.assertNotEqual(object_key(name), object_key(name.replace("v1783414000", "v1783414001")))
        self.assertNotEqual(object_key(name), object_key("catalog/original.webp"))

    def test_rich_text_and_cached_payload_rewrite_preserves_other_content(self):
        url = cloudinary_source_url("v1/blog/photo.webp")
        other = url.replace("media-test", "other-cloud")
        payload = {"title": "იგივე ტექსტი", "editor": f'<p>ტექსტი</p><img src="{url}">',
                   "cached": [{"image": {"mobile": url}}], "other": other}
        with override_settings(USE_R2_MEDIA=False):
            self.assertEqual(json.loads(MediaJSONRenderer().render(payload)), payload)
        with override_settings(USE_R2_MEDIA=True):
            result = json.loads(MediaJSONRenderer().render(payload))
        self.assertEqual(result["title"], payload["title"])
        self.assertEqual(result["other"], other)
        self.assertEqual(result["editor"], '<p>ტექსტი</p><img src="https://media.example.test/' + imported_key(url) + '">')
        self.assertEqual(result["cached"][0]["image"]["mobile"], self.storage.url("v1/blog/photo.webp"))
        self.assertEqual(payload["cached"][0]["image"]["mobile"], url)

    def test_transformed_editor_urls_and_html_entities_have_stable_separate_keys(self):
        first = "https://res.cloudinary.com/media-test/image/upload/c_crop,w_400/v1/a.jpg?x=1&y=2"
        escaped = first.replace("&", "&amp;")
        self.assertEqual(imported_key(first), imported_key(escaped))
        self.assertEqual(imported_key(first), imported_key(first.removeprefix("https:")))
        self.assertNotEqual(imported_key(first), object_key("v1/a.jpg"))
        self.assertEqual(list(cloudinary_urls(f'<img src="{escaped}">')), [first])
        with self.assertRaises(ValueError):
            imported_key("https://res.cloudinary.com.evil.test/media-test/image/upload/a.jpg")
        with self.assertRaises(ValueError):
            imported_key("https://res.cloudinary.com/another/image/upload/a.jpg")

    def test_invalid_paths_and_temporary_public_origins_are_rejected(self):
        for name in ("../secret", "/absolute", "images/../secret", "images//photo.webp"):
            with self.subTest(name=name), self.assertRaises(SuspiciousFileOperation):
                object_key(name)
        for url in ("", "http://media.example.test", "https://pub-x.r2.dev", "https://a.r2.cloudflarestorage.com",
                    "https://user:secret@media.example.test", "https://media.example.test/path", "https://media.example.test?x=1"):
            with self.subTest(url=url), self.assertRaises(ImproperlyConfigured):
                public_base_url(url)

    def test_uploads_are_immutable_and_binary_content_and_mime_are_preserved(self):
        first = self.storage.save("catalog/original.webp", ContentFile(b"ready webp"), max_length=100)
        second = self.storage.save("catalog/original.webp", ContentFile(b"ready webp"), max_length=100)
        self.assertNotEqual(first, second)
        self.assertTrue(first.startswith("r2/"))
        self.assertEqual(self.remote.files[first]["data"], b"ready webp")
        self.assertEqual(self.remote.files[first]["content_type"], "image/webp")
        with self.storage.open(first) as file:
            self.assertEqual(file.read(), b"ready webp")
        self.assertTrue(self.storage.exists(first))
        self.assertEqual(self.storage.size(first), 10)
        self.storage.delete(first)
        self.assertTrue(self.storage.exists(first))
        self.assertFalse(self.storage.exists("r2/missing.webp"))

    def test_legacy_cloudinary_rollback_keeps_new_r2_uploads_visible(self):
        storage = CloudinaryMediaStorage()
        name = "r2/abc.webp"
        self.assertEqual(storage.url(name), "https://media.example.test/r2/abc.webp")
        with patch("common.r2_storage.r2_client", return_value=self.remote):
            self.assertFalse(storage.exists(name))
            storage.delete(name)

    def test_upload_limit_fails_before_remote_put_and_permission_errors_are_not_missing(self):
        with override_settings(R2_MAX_FILE_BYTES=2), self.assertRaises(SuspiciousFileOperation):
            self.storage.save("x.webp", ContentFile(b"too large"))
        self.assertEqual(self.remote.puts, 0)
        self.storage.client = Mock()
        self.storage.client.head_object.side_effect = ClientError({"ResponseMetadata": {"HTTPStatusCode": 403}}, "HeadObject")
        with self.assertRaises(ClientError):
            self.storage.exists("r2/a.webp")

    def test_cache_namespace_changes_with_provider(self):
        from common.cache_utils import _cache_key
        with override_settings(CACHE_ENABLED=False, USE_R2_MEDIA=False):
            old = _cache_key("pages:content", "same")
        with override_settings(CACHE_ENABLED=False, USE_R2_MEDIA=True):
            new = _cache_key("pages:content", "same")
        self.assertNotEqual(old, new)


@override_settings(**R2_SETTINGS)
class R2CopyTests(SimpleTestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "progress.sqlite3"
        self.remote = FakeR2()
        self.manifest = manifest_for("v1/a.webp", "v1/b.webp", "v1/c.webp")

    def journal(self):
        journal = TransferJournal(self.path)
        self.addCleanup(journal.close)
        return journal

    def test_partial_batch_resume_skips_verified_and_makes_forward_progress(self):
        with patch("requests.get", side_effect=lambda *a, **k: Source()) as source:
            journal = self.journal()
            first = run_copy(self.manifest, journal, self.remote, workers=1, limit=1)
            self.assertEqual(first["counts"]["verified"], 1)
            second = run_copy(self.manifest, journal, self.remote, workers=1, limit=1)
            self.assertEqual(second["counts"]["verified"], 2)
            third = run_copy(self.manifest, journal, self.remote, workers=1)
            self.assertTrue(third["ready_for_delivery_check"])
            before = (source.call_count, self.remote.puts, self.remote.gets, self.remote.heads)
            self.assertTrue(run_copy(self.manifest, journal, self.remote)["ready_for_delivery_check"])
            self.assertEqual((source.call_count, self.remote.puts, self.remote.gets, self.remote.heads), before)
            self.assertEqual(self.remote.puts, 3)

    def test_resume_after_process_stopped_after_put_before_checkpoint_does_not_overwrite(self):
        entry = self.manifest["entries"][0]
        with patch("requests.get", return_value=Source()):
            first = copy_file(entry, None, self.remote, Event())
            second = copy_file(entry, None, self.remote, Event())
        self.assertEqual(first["sha256"], second["sha256"])
        self.assertEqual(self.remote.puts, 1)

    def test_quota_failure_stops_scheduling_and_can_resume_later(self):
        journal = self.journal()
        with patch("requests.get", return_value=Source(status=429)) as source:
            result = run_copy(self.manifest, journal, self.remote, workers=1)
        self.assertEqual(source.call_count, 1)
        self.assertEqual(result["counts"], {"verified": 0, "pending": 2, "failed": 1})
        with patch("requests.get", return_value=Source()):
            result = run_copy(self.manifest, journal, self.remote, workers=1)
        self.assertTrue(result["ready_for_delivery_check"])

    def test_destination_conflict_fails_without_overwrite_or_deletion(self):
        entry = self.manifest["entries"][0]
        self.remote.files[entry["key"]] = {"data": b"different", "metadata": {}, "content_type": "image/webp", "etag": "x"}
        with patch("requests.get", return_value=Source()):
            result = copy_file(entry, None, self.remote, Event())
        self.assertEqual(result["status"], "failed")
        self.assertEqual(self.remote.puts, 0)
        self.assertEqual(self.remote.files[entry["key"]]["data"], b"different")

    def test_recheck_detects_missing_and_repairs_only_that_file(self):
        journal = self.journal()
        with patch("requests.get", return_value=Source()):
            run_copy(self.manifest, journal, self.remote, workers=1)
            del self.remote.files[self.manifest["entries"][1]["key"]]
            run_copy(self.manifest, journal, self.remote, workers=1, recheck=True)
        self.assertEqual(self.remote.puts, 4)

    def test_unsafe_redirect_and_html_are_not_imported(self):
        for source in (Source(status=302), Source(content_type="text/html")):
            with patch("requests.get", return_value=source):
                self.assertEqual(copy_file(self.manifest["entries"][0], None, self.remote, Event())["status"], "failed")
        self.assertEqual(self.remote.puts, 0)

    def test_modified_manifest_and_wrong_resume_bucket_are_rejected(self):
        journal = self.journal()
        journal.load(self.manifest)
        self.manifest["entries"][0]["source_url"] = "https://127.0.0.1/private"
        with self.assertRaises(ValueError):
            journal.load(self.manifest)
        with override_settings(R2_BUCKET_NAME="different"), self.assertRaises(ValueError):
            TransferJournal(self.path)

    def test_dry_run_has_no_network_state_or_file_uploads(self):
        manifest = Path(self.temp.name) / "inventory.json"
        manifest.write_text(json.dumps(self.manifest))
        with patch("common.management.commands.r2_media.r2_client", side_effect=AssertionError("No remote client")):
            out = StringIO()
            call_command("r2_media", "copy", manifest=manifest, state=self.path, stdout=out)
        self.assertIn("DRY RUN", out.getvalue())
        self.assertFalse(self.path.exists())

    def test_incremental_inventory_keeps_verified_progress_and_copies_only_new_files(self):
        journal = self.journal()
        with patch("requests.get", return_value=Source()) as source:
            run_copy(self.manifest, journal, self.remote, workers=1)
            fresh = manifest_for("v1/a.webp", "v1/b.webp", "v1/c.webp", "v2/new-hero.webp")
            result = run_copy(fresh, journal, self.remote, workers=1)
        self.assertTrue(result["ready_for_delivery_check"])
        self.assertEqual(source.call_count, 4)

    def test_public_delivery_verification_resumes_separately_and_is_bound_to_origin(self):
        journal = self.journal()
        with patch("requests.get", return_value=Source()) as source:
            run_copy(self.manifest, journal, self.remote, workers=1)
            first = verify_public_delivery(self.manifest, journal, limit=1)
            self.assertFalse(first["ready_for_cutover"])
            result = verify_public_delivery(self.manifest, journal)
            self.assertTrue(result["ready_for_cutover"])
            before = source.call_count
            self.assertTrue(verify_public_delivery(self.manifest, journal)["ready_for_cutover"])
            self.assertEqual(source.call_count, before)
            with override_settings(R2_PUBLIC_BASE_URL="https://other.example.test"):
                self.assertEqual(verify_public_delivery(self.manifest, journal, limit=1)["public_verified"], 1)
            with patch("requests.get", return_value=Source(data=b"wrong bytes")):
                self.assertFalse(verify_public_delivery(self.manifest, journal, recheck=True)["ready_for_cutover"])

    def test_public_check_cannot_pass_before_private_copy_is_complete(self):
        journal = self.journal()
        journal.load(self.manifest)
        with self.assertRaises(ValueError):
            verify_public_delivery(self.manifest, journal)

    def test_destination_connection_error_is_checkpointed_and_stops_batch(self):
        from botocore.exceptions import EndpointConnectionError
        journal = self.journal()
        remote = Mock()
        remote.put_object.side_effect = EndpointConnectionError(endpoint_url="https://private.example")
        with patch("requests.get", return_value=Source()):
            result = run_copy(self.manifest, journal, remote, workers=1)
        self.assertEqual(result["counts"], {"verified": 0, "pending": 2, "failed": 1})
        self.assertEqual(journal.get(self.manifest["entries"][0]["key"])["issue"], "EndpointConnectionError")

    def test_process_lock_is_exclusive_and_released(self):
        lock = str(self.path) + ".lock"
        with process_lock(lock):
            with self.assertRaises(OSError):
                with process_lock(lock):
                    self.fail("Second process acquired the same lock")
        with process_lock(lock):
            pass


@override_settings(**R2_SETTINGS)
class R2WebsiteMediaTests(TransactionTestCase):
    def test_inventory_all_file_fields_and_embedded_cms_images_without_saving_or_network(self):
        from catalog.models import Category, Product, ProductImage
        from pages.models import ComponentType, Component, Content, ContentItem, BlogPost, Page, VehicleModelImage
        category = Category.objects.create(name="Media", slug="r2-media-test")
        product = Product.objects.create(name="Part", sku="CM-media", internal_sku="FD-01-0001", price=10, category=category, status="published")
        gallery = ProductImage(product=product, image_original="v1/original.jpg", image_desktop="v1/ready.webp",
                               image_tablet="v1/tablet.webp", image_mobile="v1/mobile.webp",
                               image_ai_background="v1/ai.webp", crop_x="0", crop_y="0", crop_width="0.8", crop_height="0.9")
        ProductImage.objects.bulk_create([gallery])
        kind, _ = ComponentType.objects.get_or_create(name="r2-test-component")
        page = Page.objects.create(name="R2 test", slug="r2-test")
        component = Component.objects.create(page=page, component_type=kind)
        Component.objects.filter(pk=component.pk).update(image_desktop="v1/hero.webp")
        content, _ = Content.objects.get_or_create(name="r2-test-blog")
        inline = "https://res.cloudinary.com/media-test/image/upload/c_crop,w_500/v1/inline.jpg"
        item = ContentItem.objects.create(content=content, title="Body", editor=f'<p>Keep text</p><img src="{inline}">')
        post = BlogPost(content_item=item, cover_image_desktop="v1/cover.webp")
        BlogPost.objects.bulk_create([post])
        before = list(ProductImage.objects.filter(pk=gallery.pk).values())
        with patch("socket.socket.connect", side_effect=AssertionError("No remote")):
            manifest = build_manifest()
        sources = {entry["source_url"] for entry in manifest["entries"]}
        for name in ("v1/original.jpg", "v1/ready.webp", "v1/tablet.webp", "v1/mobile.webp", "v1/ai.webp", "v1/hero.webp", "v1/cover.webp"):
            self.assertIn(cloudinary_source_url(name), sources)
        self.assertIn(inline, sources)
        self.assertIn("pages.Page", manifest["models_scanned"])
        self.assertIn("pages.VehicleModelImage", manifest["models_scanned"])
        self.assertEqual(before, list(ProductImage.objects.filter(pk=gallery.pk).values()))
        self.assertEqual(ContentItem.objects.get(pk=item.pk).editor, item.editor)

    def test_inventory_transaction_rejects_writes_and_restores_sqlite_write_mode(self):
        from pages.models import Content
        with readonly_inventory():
            with self.assertRaises(Exception):
                Content.objects.create(name="forbidden inventory write")
        self.assertFalse(Content.objects.filter(name="forbidden inventory write").exists())
        Content.objects.create(name="write restored")

    def test_real_product_crop_upload_and_detail_api_keep_all_three_r2_variants(self):
        from catalog.models import Category, Product, ProductImage
        from catalog.views import ProductDetailAPIView
        remote = FakeR2()
        category = Category.objects.create(name="Media", slug="r2-crop-test")
        product = Product.objects.create(name="Part", sku="CM-crop", internal_sku="FD-01-0002", price=10, category=category, status="published")
        output = BytesIO()
        image = Image.new("RGB", (80, 60), "white")
        image.paste((30, 80, 140), (10, 10, 70, 50))
        image.save(output, format="PNG")
        with override_settings(USE_R2_MEDIA=True, STORAGES={"default": {"BACKEND": "common.r2_storage.R2MediaStorage"}}), patch("common.r2_storage.r2_client", return_value=remote):
            photo = ProductImage.objects.create(product=product, image_original=ContentFile(output.getvalue(), name="original.png"),
                                                crop_x="0.125", crop_y="0.16667", crop_width="0.75", crop_height="0.66666", image_padding=0, is_primary=True)
            self.assertTrue(photo.image_original.name.startswith("r2/"))
            for field in ("image_desktop", "image_tablet", "image_mobile"):
                name = getattr(photo, field).name
                with Image.open(BytesIO(remote.files[name]["data"])) as ready:
                    self.assertEqual(ready.format, "WEBP")
                    pixel = ready.convert("RGB").getpixel((ready.width // 2, ready.height // 2))
                    self.assertLess(abs(pixel[2] - 140), 8)
            original_name = photo.image_original.name
            old_variant = photo.image_desktop.name
            photo.image_padding = 5
            photo.save(update_fields=["image_padding"])
            self.assertEqual(photo.image_original.name, original_name)
            self.assertNotEqual(photo.image_desktop.name, old_variant)
            self.assertIn(old_variant, remote.files)
            response = ProductDetailAPIView.as_view()(APIRequestFactory().get("/", HTTP_HOST="testserver"), slug=product.public_slug)
            self.assertEqual(response.status_code, 200)
            for url in response.data["images"][0]["image"].values():
                self.assertTrue(url.startswith("https://media.example.test/r2/"))
