from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock

from django.core.exceptions import ImproperlyConfigured
from django.core.files.base import ContentFile
from django.test import SimpleTestCase, override_settings

from common.r2_pilot_storage import R2PilotStorage


class R2PilotStorageTests(SimpleTestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.manifest = self.root / "manifest.json"
        self.manifest.write_text(json.dumps({"bucket": "flexdrive-media", "files": [
            {"source_name": f"photos/{name}.webp", "key": f"pilot/example/{name}.webp", "bytes": 4}
            for name in ("original", "desktop", "tablet", "mobile")
        ]}), encoding="utf-8")
        self.override = override_settings(APP_ENV="development", BASE_DIR=self.root)
        self.override.enable()
        self.addCleanup(self.override.disable)

    def storage(self):
        storage = R2PilotStorage(manifest_path=self.manifest, fallback={
            "BACKEND": "django.core.files.storage.FileSystemStorage",
            "OPTIONS": {"location": self.root, "base_url": "/media/"},
        })
        storage.client = Mock()
        return storage

    def test_only_explicit_copied_files_receive_private_signed_r2_urls(self):
        storage = self.storage()
        storage.client.generate_presigned_url.return_value = "https://example.r2.cloudflarestorage.com/signed"
        self.assertEqual(storage.url("photos/desktop.webp"), "https://example.r2.cloudflarestorage.com/signed")
        storage.client.generate_presigned_url.assert_called_once_with(
            "get_object", Params={"Bucket": "flexdrive-media", "Key": "pilot/example/desktop.webp"}, ExpiresIn=86400,
        )
        self.assertEqual(storage.url("other/product.webp"), "/media/other/product.webp")

    def test_crop_source_reads_r2_and_closes_remote_body(self):
        storage = self.storage()
        body = BytesIO(b"same original bytes")
        storage.client.get_object.return_value = {"Body": body}
        self.assertEqual(storage.open("photos/original.webp").read(), b"same original bytes")
        self.assertTrue(body.closed)

    def test_existing_admin_upload_and_unrelated_delete_behavior_is_preserved(self):
        storage = self.storage()
        name = storage.save("new.webp", ContentFile(b"new variant"))
        self.assertEqual(storage.url(name), "/media/new.webp")
        self.assertEqual(storage.open(name).read(), b"new variant")
        storage.delete("photos/original.webp")
        storage.client.delete_object.assert_not_called()
        storage.delete(name)
        self.assertFalse(storage.exists(name))

    def test_production_cannot_enable_the_pilot(self):
        with override_settings(APP_ENV="production"), self.assertRaises(ImproperlyConfigured):
            self.storage()

    def test_unbounded_mapping_is_rejected(self):
        data = json.loads(self.manifest.read_text())
        data["files"][0]["key"] = "outside-pilot/original.webp"
        self.manifest.write_text(json.dumps(data))
        with self.assertRaises(ImproperlyConfigured):
            self.storage()
