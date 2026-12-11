"""Prepare ONLY development db.sqlite3 for the owner's hero preview.

Dry-run by default. Run with --commit to back up SQLite, apply pages0096 only,
and copy the approved local image files without calling any remote storage.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import sys
from datetime import datetime, timezone
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()
from django.conf import settings
from django.core.management import call_command
from django.db import connection, transaction
from django.db.migrations.executor import MigrationExecutor
from pages.models import Component, HeroSlide
from pages.serializers import SmartComponentSerializer
from django.test import RequestFactory


def snapshot(database):
    with sqlite3.connect(f"file:{database.as_posix()}?mode=ro", uri=True) as db:
        return {name: sorted([tuple(row) for row in db.execute('SELECT * FROM "' + name.replace('"', '""') + '"')], key=repr)
                for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit", action="store_true")
    args = parser.parse_args()
    database = Path(settings.DATABASES["default"]["NAME"]).resolve()
    if (settings.APP_ENV != "development" or settings.DATABASES["default"]["ENGINE"] != "django.db.backends.sqlite3"
            or database != (ROOT / "db.sqlite3").resolve() or settings.CACHE_ENABLED):
        raise RuntimeError("This helper is restricted to development db.sqlite3 with remote cache disabled.")
    storage = settings.STORAGES["default"]
    if storage["BACKEND"] == "common.r2_pilot_storage.R2PilotStorage":
        storage = storage["OPTIONS"]["fallback"]
    if storage["BACKEND"] != "django.core.files.storage.FileSystemStorage":
        raise RuntimeError("Local filesystem storage is required; no provider writes are allowed.")
    plan = MigrationExecutor(connection).migration_plan([("pages", "0096_hero_slides")])
    if any(backwards or migration.app_label != "pages" or migration.name != "0096_hero_slides"
           for migration, backwards in plan):
        raise RuntimeError("Unexpected migration plan; no change made.")
    hero = Component.objects.select_related("component_type").get(page__slug="main", component_type__name="HeroSection")
    sources = {device: ROOT / "assets" / "hero" / f"parts-{device}-v1.webp"
               for device in ("mobile", "tablet", "desktop")}
    for path in sources.values():
        if not path.is_file():
            raise RuntimeError(f"Missing asset: {path.name}")
    if not args.commit:
        print(json.dumps({"dry_run": True, "hero_id": hero.pk, "migration_count": len(plan),
                          "assets": [p.name for p in sources.values()]}))
        return
    receipt_dir = ROOT / "local-docs" / "search" / "hero-slider" / datetime.now(timezone.utc).strftime("local-%Y%m%dT%H%M%SZ")
    receipt_dir.mkdir(parents=True, exist_ok=False)
    before = snapshot(database)
    with sqlite3.connect(f"file:{database.as_posix()}?mode=ro", uri=True) as source:
        with sqlite3.connect(receipt_dir / "before.sqlite3") as backup:
            source.backup(backup)
    request = RequestFactory().get("/", secure=True, HTTP_HOST="localhost:8000")
    payload_before = SmartComponentSerializer(hero, context={"request": request}) if not plan else None
    if payload_before:
        payload_before = {k: v for k, v in payload_before.data["data"].items() if k != "slides"}
    with patch("socket.socket.connect", side_effect=RuntimeError("Remote connections prohibited in local hero preparation")):
        if plan:
            call_command("migrate", "pages", "0096_hero_slides", interactive=False, verbosity=0)
        names = {}
        for device, source in sources.items():
            relative = f"hero_slides/{source.name}"
            destination = Path(settings.MEDIA_ROOT) / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            if destination.exists():
                if destination.read_bytes() != source.read_bytes():
                    raise RuntimeError("A different local asset already exists; refusing to overwrite.")
            else:
                shutil.copy2(source, destination)
            names[f"image_{device}"] = relative
        with transaction.atomic():
            existing = HeroSlide.objects.filter(component=hero)
            if not existing.exists():
                HeroSlide.objects.create(component=hero,
                    title="შეარჩიე ნაწილი შენი ავტომობილისთვის",
                    subtitle="მოძებნე მარკის, მოდელისა და გამოშვების წლის მიხედვით.",
                    button_text="მოძებნე ნაწილი", button_url="/catalog", position=0, **names)
        hero.refresh_from_db()
        payload = SmartComponentSerializer(hero, context={"request": request}).data["data"]
        if payload_before is not None:
            assert payload_before == {k: v for k, v in payload.items() if k != "slides"}
        (receipt_dir / "hero-payload.json").write_text(json.dumps(payload, ensure_ascii=False, default=str, indent=2), encoding="utf-8")
    after = snapshot(database)
    metadata = {"django_migrations", "django_content_type", "auth_permission"}
    for table, rows in before.items():
        if table in metadata or table == "pages_heroslide":
            assert all(row in after[table] for row in rows), f"Existing rows changed: {table}"
        else:
            assert rows == after[table], f"Existing data changed: {table}"
    with sqlite3.connect(f"file:{database.as_posix()}?mode=ro", uri=True) as db:
        assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []
    result = {"local_only": True, "legacy_tables_preserved": len(before),
              "additional_slides": len(payload["slides"]), "integrity": "ok",
              "assets": {device: {"bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                         for device, p in sources.items()}}
    (receipt_dir / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result))
    print(receipt_dir)


if __name__ == "__main__":
    main()
