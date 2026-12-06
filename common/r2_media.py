"""Stable media identity shared by delivery and the resumable copy command."""
import hashlib
import html
import re
from urllib.parse import quote, urlsplit, urlunsplit

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured, SuspiciousFileOperation


CLOUDINARY_URL = re.compile(r'(?:https?:)?//res\.cloudinary\.com/[^\s<>"\'\\)]+')
NEW_UPLOAD_PREFIX = "r2/"


def clean_name(name):
    name = str(name or "").replace("\\", "/")
    if not name or name.startswith("/") or any(p in ("", ".", "..") for p in name.split("/")):
        raise SuspiciousFileOperation("Invalid media storage name.")
    return name


def normalize_cloudinary_url(url, cloud_name=None):
    """Only this site's public Cloudinary delivery origin may be imported."""
    cloud = cloud_name or settings.CLOUDINARY_CLOUD_NAME
    value = html.unescape(str(url))
    if value.startswith("//"):
        value = "https:" + value
    parsed = urlsplit(value)
    if (not cloud or parsed.scheme not in ("http", "https")
            or parsed.netloc != "res.cloudinary.com"
            or not parsed.path.startswith(f"/{cloud}/image/upload/")
            or not parsed.path.removeprefix(f"/{cloud}/image/upload/")):
        raise ValueError("Not an owned public Cloudinary image URL.")
    # Fragments are browser-only and do not identify a different stored object.
    return urlunsplit(("https", "res.cloudinary.com", parsed.path, parsed.query, ""))


def cloudinary_source_url(name):
    """Build the SAME untransformed delivery URL as legacy storage, offline."""
    if str(name).startswith(("https://", "http://", "//")):
        return normalize_cloudinary_url(name)
    from cloudinary.utils import cloudinary_url
    from common.storage_backends import CloudinaryMediaStorage
    name = clean_name(name)
    if name.startswith(NEW_UPLOAD_PREFIX):
        raise ValueError("New R2 uploads are not Cloudinary source files.")
    metadata = CloudinaryMediaStorage._parse_name(CloudinaryMediaStorage.__new__(CloudinaryMediaStorage), name)
    url, _ = cloudinary_url(
        metadata["public_id"], cloud_name=settings.CLOUDINARY_CLOUD_NAME,
        resource_type="image", type="upload", secure=True,
        format=metadata["format"] or None, version=metadata["version"] or None,
    )
    return normalize_cloudinary_url(url)


def imported_key(url, cloud_name=None):
    normalized = normalize_cloudinary_url(url, cloud_name)
    # The full URL includes the version AND any explicit editorial transformation.
    # No unversioned/versioned collision and no assumption about original format.
    return "imported/" + hashlib.sha256(normalized.encode()).hexdigest()


def object_key(name):
    name = str(name)
    if name.startswith(NEW_UPLOAD_PREFIX):
        return clean_name(name)
    return imported_key(cloudinary_source_url(name))


def public_base_url(value=None):
    url = str((getattr(settings, "R2_PUBLIC_BASE_URL", "") if value is None else value) or "").rstrip("/")
    parsed = urlsplit(url)
    if (parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password
            or parsed.query or parsed.fragment or parsed.path not in ("", "/")
            or parsed.hostname.endswith((".r2.dev", ".r2.cloudflarestorage.com"))):
        raise ImproperlyConfigured("R2_PUBLIC_BASE_URL must be a permanent HTTPS public media origin.")
    return url


def public_url(key):
    return public_base_url() + "/" + quote(clean_name(key), safe="/")


def cloudinary_urls(value):
    if isinstance(value, str):
        for match in CLOUDINARY_URL.finditer(value):
            try:
                yield normalize_cloudinary_url(match.group())
            except ValueError:
                continue
    elif isinstance(value, dict):
        for item in value.values():
            yield from cloudinary_urls(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from cloudinary_urls(item)


def rewrite_cloudinary_media(value):
    """Also handles legacy URLs inside CMS HTML/SVG/JSON and cached API payloads."""
    if not getattr(settings, "USE_R2_MEDIA", False):
        return value
    if isinstance(value, str):
        def replace(match):
            try:
                fragment = urlsplit(html.unescape(match.group())).fragment
                return public_url(imported_key(match.group())) + ("#" + fragment if fragment else "")
            except ValueError:
                return match.group()
        return CLOUDINARY_URL.sub(replace, value)
    if isinstance(value, dict):
        return {key: rewrite_cloudinary_media(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [rewrite_cloudinary_media(item) for item in value]
    return value


def r2_client():
    import boto3
    from botocore.config import Config
    account = getattr(settings, "R2_ACCOUNT_ID", "")
    if not re.fullmatch(r"[a-fA-F0-9]{32}", account):
        raise ImproperlyConfigured("R2_ACCOUNT_ID is missing or invalid.")
    if not all(getattr(settings, name, "") for name in ("R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_BUCKET_NAME")):
        raise ImproperlyConfigured("R2 bucket credentials are incomplete.")
    return boto3.client(
        "s3", endpoint_url=f"https://{account}.r2.cloudflarestorage.com", region_name="auto",
        aws_access_key_id=settings.R2_ACCESS_KEY_ID, aws_secret_access_key=settings.R2_SECRET_ACCESS_KEY,
        config=Config(signature_version="s3v4", connect_timeout=10, read_timeout=30,
                      retries={"total_max_attempts": 2}, max_pool_connections=64,
                      request_checksum_calculation="when_required", response_checksum_validation="when_required"),
    )
