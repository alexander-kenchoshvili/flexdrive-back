"""R2 storage: immutable new uploads, stable legacy references, no remote deletes."""
import base64
import hashlib
import mimetypes
from functools import cached_property
from pathlib import PurePosixPath
from uuid import uuid4

from django.conf import settings
from django.core.exceptions import SuspiciousFileOperation
from django.core.files.base import File
from django.core.files.storage import Storage
from tempfile import SpooledTemporaryFile

from .r2_media import clean_name, object_key, public_base_url, public_url, r2_client


class R2ReadFile(File):
    """Image processing reopens the same FieldFile for crop and each variant."""
    def __init__(self, storage, name, body):
        self.storage = storage
        self.storage_name = name
        super().__init__(body, name=PurePosixPath(str(name)).name)

    def open(self, mode=None, *args, **kwargs):
        if mode not in (None, "r", "rb"):
            raise ValueError("R2 sources are read-only.")
        if self.closed:
            self.file = self.storage._download(self.storage_name)
        else:
            self.seek(0)
        return self


class R2MediaStorage(Storage):
    def __init__(self):
        public_base_url()
        self.bucket = settings.R2_BUCKET_NAME

    @cached_property
    def client(self):
        return r2_client()

    def get_available_name(self, name, max_length=None):
        name = clean_name(name)
        suffix = PurePosixPath(name).suffix.lower()
        if not suffix or len(suffix) > 12:
            suffix = ".bin"
        # Flat immutable IDs fit every current ImageField max_length, including
        # generated variants from a previous R2 original. Never overwrite sources.
        result = f"r2/{uuid4().hex}{suffix}"
        if max_length is not None and len(result) > max_length:
            raise SuspiciousFileOperation("R2 upload name exceeds max_length.")
        return result

    def _save(self, name, content):
        name = clean_name(name)
        if not name.startswith("r2/"):
            raise SuspiciousFileOperation("New uploads must use a fresh R2 key.")
        with SpooledTemporaryFile(max_size=2 * 1024 * 1024) as body:
            sha, md5, length = hashlib.sha256(), hashlib.md5(), 0
            for chunk in content.chunks():
                length += len(chunk)
                if length > settings.R2_MAX_FILE_BYTES:
                    raise SuspiciousFileOperation("Image exceeds the configured R2 file limit.")
                sha.update(chunk)
                md5.update(chunk)
                body.write(chunk)
            body.seek(0)
            self.client.put_object(
                Bucket=self.bucket, Key=name, Body=body, ContentLength=length,
                ContentMD5=base64.b64encode(md5.digest()).decode(), IfNoneMatch="*",
                ContentType=mimetypes.guess_type(name)[0] or "application/octet-stream",
                CacheControl="public, max-age=31536000, immutable", Metadata={"sha256": sha.hexdigest()},
            )
        return name

    def _open(self, name, mode="rb"):
        if mode not in ("r", "rb"):
            raise ValueError("R2 files are read-only; save a fresh image instead.")
        return R2ReadFile(self, name, self._download(name))

    def _download(self, name):
        response = self.client.get_object(Bucket=self.bucket, Key=object_key(name))
        body = SpooledTemporaryFile(max_size=2 * 1024 * 1024)
        try:
            length = 0
            for chunk in response["Body"].iter_chunks(chunk_size=64 * 1024):
                length += len(chunk)
                if length > settings.R2_MAX_FILE_BYTES:
                    raise SuspiciousFileOperation("Image exceeds the configured R2 file limit.")
                body.write(chunk)
            body.seek(0)
            return body
        except BaseException:
            body.close()
            raise
        finally:
            response["Body"].close()

    def url(self, name):
        return public_url(object_key(name))

    def exists(self, name):
        from botocore.exceptions import ClientError
        try:
            self.client.head_object(Bucket=self.bucket, Key=object_key(name))
            return True
        except ClientError as error:
            if error.response.get("ResponseMetadata", {}).get("HTTPStatusCode") == 404:
                return False
            raise

    def size(self, name):
        return self.client.head_object(Bucket=self.bucket, Key=object_key(name))["ContentLength"]

    def delete(self, name):
        # Shared staging/production and rollback copies cannot be proven unused
        # from one model save. Retain remote files, just as shared Cloudinary does.
        return

    def path(self, name):
        raise NotImplementedError("R2 media has no local filesystem path.")
