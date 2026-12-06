"""Offline inventory and bounded, restartable exact-byte media copying.

No Django model save, remote deletion, or application cutover occurs here.
"""
import base64
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
import time
from tempfile import SpooledTemporaryFile
from threading import Event

from django.apps import apps
from django.conf import settings
from django.db import connection, models, transaction

from .r2_media import cloudinary_source_url, cloudinary_urls, imported_key, normalize_cloudinary_url, public_base_url, public_url


FORMAT_VERSION = 1


def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)


def manifest_digest(manifest):
    payload = {"version": manifest["version"], "cloud_name": manifest["cloud_name"],
               "entries": manifest["entries"]}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def validate_manifest(manifest):
    if manifest.get("version") != FORMAT_VERSION or manifest.get("cloud_name") != settings.CLOUDINARY_CLOUD_NAME:
        raise ValueError("Manifest version or Cloudinary account does not match.")
    seen = set()
    for entry in manifest["entries"]:
        url = normalize_cloudinary_url(entry["source_url"])
        if url != entry["source_url"] or entry["key"] != imported_key(url) or entry["key"] in seen:
            raise ValueError("Invalid or duplicate manifest source/key.")
        seen.add(entry["key"])
    if not seen:
        raise ValueError("The media inventory is empty.")
    if manifest.get("digest") != manifest_digest(manifest):
        raise ValueError("Manifest checksum does not match.")


@contextmanager
def readonly_inventory():
    """Database-enforced read-only export, including on a production connection."""
    if connection.in_atomic_block:
        raise ValueError("Inventory needs its own read-only transaction.")
    if connection.vendor == "postgresql":
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
                cursor.execute("SET LOCAL statement_timeout = '30s'")
                cursor.execute("SET LOCAL lock_timeout = '3s'")
            yield
    elif connection.vendor == "sqlite":
        connection.ensure_connection()
        prior = connection.connection.execute("PRAGMA query_only").fetchone()[0]
        connection.connection.execute("PRAGMA query_only=ON")
        try:
            with transaction.atomic():
                yield
        finally:
            connection.connection.execute(f"PRAGMA query_only={int(prior)}")
    else:
        raise ValueError("Unsupported database for read-only inventory.")


def build_manifest():
    if not settings.CLOUDINARY_CLOUD_NAME:
        raise ValueError("The legacy Cloudinary cloud name is required.")
    # Refuse silently missing future image-owning apps (private uploads need a
    # separate policy, not automatic publication to the public website bucket).
    unsupported = [model._meta.label for model in apps.get_models()
                   if model._meta.app_label not in ("pages", "catalog")
                   and any(isinstance(field, models.FileField) for field in model._meta.concrete_fields)]
    if unsupported:
        raise ValueError("Review additional file-owning models before export: " + ", ".join(unsupported))
    entries, native, counts = {}, set(), {}

    def add(url, reference):
        key = imported_key(url)
        entry = entries.setdefault(key, {"key": key, "source_url": url, "references": []})
        if reference not in entry["references"]:
            entry["references"].append(reference)

    with readonly_inventory():
        for app in ("pages", "catalog"):
            for model in apps.get_app_config(app).get_models():
                if model._meta.label == "pages.ContactInquiry":
                    continue  # Private customer messages are not website media.
                fields = [field for field in model._meta.concrete_fields
                          if isinstance(field, (models.FileField, models.CharField, models.TextField, models.JSONField))]
                if not fields:
                    continue
                pk, last, rows_count = model._meta.pk.name, None, 0
                while True:
                    queryset = model._base_manager.order_by(pk)
                    if last is not None:
                        queryset = queryset.filter(**{pk + "__gt": last})
                    rows = list(queryset.values_list(pk, *[field.name for field in fields])[:500])
                    if not rows:
                        break
                    for row in rows:
                        last = row[0]
                        rows_count += 1
                        for field, value in zip(fields, row[1:]):
                            if not value:
                                continue
                            reference = {"model": model._meta.label, "pk": str(last), "field": field.name}
                            if isinstance(field, models.FileField):
                                if str(value).startswith("r2/"):
                                    native.add(str(value))
                                else:
                                    add(cloudinary_source_url(value), reference)
                            else:
                                for url in cloudinary_urls(value):
                                    add(url, reference)
                    # Keyset pagination avoids production server-side cursor / pool issues.
                counts[model._meta.label] = rows_count
    result = {"version": FORMAT_VERSION, "cloud_name": settings.CLOUDINARY_CLOUD_NAME,
              "created_at": datetime.now(timezone.utc).isoformat(), "models_scanned": counts,
              "native_r2_names": sorted(native), "entries": sorted(entries.values(), key=lambda item: item["key"])}
    result["digest"] = manifest_digest(result)
    return result


@contextmanager
def process_lock(path):
    """OS releases this lock after crash/termination; no manual stale-lock removal."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as lock:
        lock.seek(0)
        if not lock.read(1):
            lock.write(b"0")
            lock.flush()
        lock.seek(0)
        if __import__("os").name == "nt":
            import msvcrt
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            lock.seek(0)
            if __import__("os").name == "nt":
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)


class TransferJournal:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(self.path))
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA synchronous=FULL")
        self.db.execute("CREATE TABLE IF NOT EXISTS binding (id INTEGER PRIMARY KEY CHECK(id=1), value TEXT NOT NULL)")
        self.db.execute("CREATE TABLE IF NOT EXISTS files (key TEXT PRIMARY KEY, source_url TEXT NOT NULL, status TEXT NOT NULL, sha256 TEXT, bytes INTEGER, etag TEXT, issue TEXT, updated_at TEXT)")
        self.db.execute("CREATE TABLE IF NOT EXISTS delivery (key TEXT NOT NULL, origin TEXT NOT NULL, sha256 TEXT NOT NULL, PRIMARY KEY(key,origin))")
        binding = json.dumps({"version": FORMAT_VERSION, "account": settings.R2_ACCOUNT_ID,
                              "bucket": settings.R2_BUCKET_NAME, "cloud": settings.CLOUDINARY_CLOUD_NAME}, sort_keys=True)
        existing = self.db.execute("SELECT value FROM binding WHERE id=1").fetchone()
        if existing and existing[0] != binding:
            self.close()
            raise ValueError("Resume journal belongs to a different source or R2 target.")
        self.db.execute("INSERT OR IGNORE INTO binding VALUES (1, ?)", (binding,))
        self.db.commit()

    def load(self, manifest):
        validate_manifest(manifest)
        for entry in manifest["entries"]:
            self.db.execute("INSERT OR IGNORE INTO files(key,source_url,status) VALUES (?,?,'pending')",
                            (entry["key"], entry["source_url"]))
        self.db.commit()

    def get(self, key):
        row = self.db.execute("SELECT * FROM files WHERE key=?", (key,)).fetchone()
        return dict(row) if row else None

    def save(self, key, result):
        self.db.execute("UPDATE files SET status=?,sha256=?,bytes=?,etag=?,issue=?,updated_at=? WHERE key=?",
                        (result["status"], result.get("sha256"), result.get("bytes"), result.get("etag"),
                         result.get("issue"), datetime.now(timezone.utc).isoformat(), key))
        self.db.commit()  # Each file is durable independently; never one giant transaction.

    def report(self, manifest):
        counts = {"verified": 0, "pending": 0, "failed": 0}
        total_bytes = 0
        for entry in manifest["entries"]:
            row = self.get(entry["key"])
            status = row["status"] if row else "pending"
            counts[status] += 1
            if status == "verified":
                total_bytes += row["bytes"]
        return {"manifest_digest": manifest["digest"], "files": len(manifest["entries"]),
                "counts": counts, "verified_bytes": total_bytes,
                "ready_for_delivery_check": counts["verified"] == len(manifest["entries"])}

    def close(self):
        self.db.close()


def _head(client, key):
    from botocore.exceptions import ClientError
    try:
        return client.head_object(Bucket=settings.R2_BUCKET_NAME, Key=key)
    except ClientError as error:
        if error.response.get("ResponseMetadata", {}).get("HTTPStatusCode") == 404:
            return None
        raise


def _remote_hash(client, key):
    response = client.get_object(Bucket=settings.R2_BUCKET_NAME, Key=key)
    sha, size = hashlib.sha256(), 0
    try:
        for chunk in response["Body"].iter_chunks(chunk_size=64 * 1024):
            size += len(chunk)
            if size > settings.R2_MAX_FILE_BYTES:
                raise ValueError("remote_file_too_large")
            sha.update(chunk)
    finally:
        response["Body"].close()
    return sha.hexdigest(), size, response


def copy_file(entry, previous, client, stop):
    """Never overwrite. After PUT, verify the complete R2 response body hash."""
    import requests
    from botocore.exceptions import BotoCoreError, ClientError
    key = entry["key"]
    try:
        # Fresh objects need no preliminary HEAD: conditional PUT already
        # prevents overwriting, including recovery after a lost checkpoint.
        remote = _head(client, key) if previous and previous["status"] == "verified" else None
        if (previous and previous["status"] == "verified" and remote
                and remote.get("Metadata", {}).get("sha256") == previous["sha256"]
                and remote.get("ContentLength") == previous["bytes"]
                and remote.get("ETag") == previous["etag"]):
            return {**previous, "status": "verified"}
        if stop.is_set():
            return {"status": "pending"}
        with requests.get(entry["source_url"], stream=True, timeout=(10, 30), allow_redirects=False) as source:
            status = source.status_code
            if status in (401, 403, 420, 429):
                stop.set()
                return {"status": "failed", "issue": f"source_access_or_quota_{status}"}
            if status != 200:
                return {"status": "failed", "issue": f"source_http_{status}"}
            content_type = source.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
            if not content_type.startswith("image/"):
                return {"status": "failed", "issue": "source_is_not_image"}
            with SpooledTemporaryFile(max_size=2 * 1024 * 1024) as body:
                sha, md5, length = hashlib.sha256(), hashlib.md5(), 0
                for chunk in source.iter_content(chunk_size=64 * 1024):
                    length += len(chunk)
                    if length > settings.R2_MAX_FILE_BYTES:
                        return {"status": "failed", "issue": "source_file_too_large"}
                    sha.update(chunk)
                    md5.update(chunk)
                    body.write(chunk)
                if not length:
                    return {"status": "failed", "issue": "source_empty"}
                digest = sha.hexdigest()
                if not remote:
                    body.seek(0)
                    try:
                        client.put_object(
                            Bucket=settings.R2_BUCKET_NAME, Key=key, Body=body, ContentLength=length,
                            ContentMD5=base64.b64encode(md5.digest()).decode(), ContentType=content_type,
                            CacheControl="public, max-age=31536000, immutable", IfNoneMatch="*",
                            Metadata={"sha256": digest, "source-sha256": hashlib.sha256(entry["source_url"].encode()).hexdigest()},
                        )
                    except ClientError as error:
                        if error.response.get("ResponseMetadata", {}).get("HTTPStatusCode") != 412:
                            raise
                actual_digest, actual_size, head = _remote_hash(client, key)
                if (actual_digest, actual_size) != (digest, length):
                    return {"status": "failed", "issue": "destination_conflict_no_overwrite"}
                if (head.get("Metadata", {}).get("sha256") != digest or head["ContentLength"] != length
                        or head.get("ContentType") != content_type):
                    return {"status": "failed", "issue": "destination_metadata_conflict_no_overwrite"}
                return {"status": "verified", "sha256": digest, "bytes": length, "etag": head["ETag"]}
    except (requests.RequestException, BotoCoreError, ClientError, OSError, ValueError) as error:
        # Never log signed URLs, response bodies or credentials from exceptions.
        if isinstance(error, (BotoCoreError, ClientError)):
            stop.set()  # Destination permission/quota/transient trouble: resume later.
        return {"status": "failed", "issue": type(error).__name__}


def run_copy(manifest, journal, client, *, workers=4, limit=None, max_seconds=600, progress=None, recheck=False):
    journal.load(manifest)
    if not 1 <= workers <= 32 or (limit is not None and limit < 1) or max_seconds < 1:
        raise ValueError("Invalid bounded transfer limits.")
    stop, started, processed = Event(), time.monotonic(), 0
    # A short --limit batch must move forward on every resume, not revisit its
    # first already-verified files forever. Rechecking is a separate explicit pass.
    entries = iter(entry for entry in manifest["entries"]
                   if recheck or journal.get(entry["key"])["status"] != "verified")
    scheduled = 0
    with ThreadPoolExecutor(max_workers=workers) as pool:
        pending = {}

        def submit_one():
            nonlocal scheduled
            if stop.is_set() or time.monotonic() - started >= max_seconds or (limit is not None and scheduled >= limit):
                return False
            entry = next(entries, None)
            if entry is None:
                return False
            pending[pool.submit(copy_file, entry, journal.get(entry["key"]), client, stop)] = entry
            scheduled += 1
            return True

        for _ in range(workers):
            submit_one()
        try:
            while pending:
                completed, _ = wait(pending, return_when=FIRST_COMPLETED)
                for future in completed:
                    entry = pending.pop(future)
                    result = future.result()
                    journal.save(entry["key"], result)
                    processed += 1
                    if progress:
                        progress(processed, result["status"], result.get("issue"))
                    submit_one()
        except KeyboardInterrupt:
            stop.set()
            # Finish/checkpoint bounded in-flight requests before exiting.
            for future, entry in list(pending.items()):
                journal.save(entry["key"], future.result())
    return journal.report(manifest)


def verify_public_delivery(manifest, journal, *, limit=None, max_seconds=600, recheck=False):
    """Final resumable exact-byte GET via the PUBLIC origin, not the private API.

    A private bucket copy alone is never reported as ready for live delivery.
    """
    import requests
    validate_manifest(manifest)
    if not journal.report(manifest)["ready_for_delivery_check"]:
        raise ValueError("Private copying must finish before checking public delivery.")
    if (limit is not None and limit < 1) or max_seconds < 1:
        raise ValueError("Invalid verification limits.")
    origin = public_base_url()
    started, checked, issues = time.monotonic(), 0, []
    for entry in manifest["entries"]:
        key = entry["key"]
        row = journal.get(key)
        prior = journal.db.execute("SELECT sha256 FROM delivery WHERE key=? AND origin=?", (key, origin)).fetchone()
        if not recheck and prior and prior[0] == row["sha256"]:
            continue
        if (limit is not None and checked >= limit) or time.monotonic() - started >= max_seconds:
            break
        journal.db.execute("DELETE FROM delivery WHERE key=? AND origin=?", (key, origin))
        journal.db.commit()
        checked += 1
        try:
            with requests.get(public_url(key), stream=True, timeout=(10, 30), allow_redirects=False) as response:
                if response.status_code != 200 or not response.headers.get("Content-Type", "").startswith("image/"):
                    issues.append({"key": key, "issue": "public_response_invalid"})
                    break
                digest, length = hashlib.sha256(), 0
                for chunk in response.iter_content(chunk_size=64 * 1024):
                    length += len(chunk)
                    if length > settings.R2_MAX_FILE_BYTES:
                        raise ValueError("Public response too large.")
                    digest.update(chunk)
                if (digest.hexdigest(), length) != (row["sha256"], row["bytes"]):
                    issues.append({"key": key, "issue": "public_content_mismatch"})
                    break
            journal.db.execute("INSERT OR REPLACE INTO delivery VALUES (?,?,?)", (key, origin, row["sha256"]))
            journal.db.commit()
        except (requests.RequestException, ValueError):
            issues.append({"key": key, "issue": "public_request_failed"})
            break
    verified = sum(bool(journal.db.execute("SELECT 1 FROM delivery WHERE key=? AND origin=? AND sha256=?",
                   (entry["key"], origin, journal.get(entry["key"])["sha256"])).fetchone()) for entry in manifest["entries"])
    return {"manifest_digest": manifest["digest"], "origin": origin, "public_verified": verified,
            "files": len(manifest["entries"]), "issues": issues,
            "ready_for_cutover": verified == len(manifest["entries"]) and not issues}
