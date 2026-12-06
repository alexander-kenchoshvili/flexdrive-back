"""Local-only exact-file R2 preview; all other media retain their existing storage."""
import json
from pathlib import Path
from functools import cached_property
import re

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from django.utils.module_loading import import_string


class R2PilotStorage(Storage):
    def __init__(self, *, manifest_path, fallback):
        if settings.APP_ENV != "development":
            raise ImproperlyConfigured("The R2 media pilot is restricted to local development.")
        path = Path(manifest_path).resolve()
        if not path.is_relative_to(Path(settings.BASE_DIR).resolve()):
            raise ImproperlyConfigured("The R2 pilot manifest must be inside the local workspace.")
        manifest = json.loads(path.read_text(encoding="utf-8"))
        self.bucket = manifest["bucket"]
        if self.bucket != "flexdrive-media" or not 4 <= len(manifest["files"]) <= 5:
            raise ImproperlyConfigured("Unexpected R2 pilot manifest scope.")
        self.files = {}
        for item in manifest["files"]:
            source, key = item["source_name"], item["key"]
            if source.startswith(("/", "http:" , "https:")) or ".." in source.split("/") or not key.startswith("pilot/"):
                raise ImproperlyConfigured("Invalid R2 pilot file mapping.")
            if source in self.files:
                raise ImproperlyConfigured("Duplicate R2 pilot source.")
            self.files[source] = item
        if fallback["BACKEND"] == "common.r2_pilot_storage.R2PilotStorage":
            raise ImproperlyConfigured("Recursive R2 pilot fallback.")
        self.fallback = import_string(fallback["BACKEND"])(**fallback.get("OPTIONS", {}))

    @cached_property
    def client(self):
        import boto3
        from botocore.config import Config
        import os

        account = os.getenv("R2_ACCOUNT_ID", "").strip()
        access = os.getenv("R2_ACCESS_KEY_ID", "").strip()
        secret = os.getenv("R2_SECRET_ACCESS_KEY", "").strip()
        if not re.fullmatch(r"[a-fA-F0-9]{32}", account) or not access or not secret:
            raise ImproperlyConfigured("R2 pilot credentials are missing or invalid.")
        if os.getenv("R2_BUCKET_NAME", "").strip() != self.bucket:
            raise ImproperlyConfigured("R2 pilot bucket configuration does not match.")
        return boto3.client(
            "s3", endpoint_url=f"https://{account}.r2.cloudflarestorage.com",
            aws_access_key_id=access, aws_secret_access_key=secret, region_name="auto",
            config=Config(signature_version="s3v4", connect_timeout=10, read_timeout=20,
                          retries={"total_max_attempts": 2},
                          request_checksum_calculation="when_required", response_checksum_validation="when_required"),
        )

    def url(self, name):
        item = self.files.get(name)
        if not item:
            return self.fallback.url(name)
        # Temporary signed reads keep the bucket private throughout the local pilot.
        return self.client.generate_presigned_url(
            "get_object", Params={"Bucket": self.bucket, "Key": item["key"]}, ExpiresIn=86400,
        )

    def _open(self, name, mode="rb"):
        item = self.files.get(name)
        if not item:
            return self.fallback.open(name, mode)
        if mode not in ("r", "rb"):
            raise ValueError("R2 pilot source files are read-only.")
        response = self.client.get_object(Bucket=self.bucket, Key=item["key"])
        try:
            return ContentFile(response["Body"].read(), name=Path(name).name)
        finally:
            response["Body"].close()

    def save(self, name, content, max_length=None):
        # Admin edits keep the existing upload behavior. New variants no longer
        # match the pilot manifest and automatically use the original storage.
        return self.fallback.save(name, content, max_length=max_length)

    def _save(self, name, content):
        return self.fallback.save(name, content)

    def delete(self, name):
        if name not in self.files:
            self.fallback.delete(name)

    def exists(self, name):
        if name not in self.files:
            return self.fallback.exists(name)
        from botocore.exceptions import ClientError
        try:
            self.client.head_object(Bucket=self.bucket, Key=self.files[name]["key"])
            return True
        except ClientError as error:
            if error.response.get("ResponseMetadata", {}).get("HTTPStatusCode") == 404:
                return False
            raise

    def size(self, name):
        return self.files[name]["bytes"] if name in self.files else self.fallback.size(name)

    def path(self, name):
        if name in self.files:
            raise NotImplementedError("R2 pilot objects have no local storage path.")
        return self.fallback.path(name)
