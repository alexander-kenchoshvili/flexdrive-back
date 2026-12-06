import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from common.media_transfer import (
    TransferJournal, atomic_json, build_manifest, process_lock, run_copy, validate_manifest, verify_public_delivery,
)
from common.r2_media import r2_client


class Command(BaseCommand):
    help = "Inventory all website media or resume verified R2 copies. Never switches live storage or writes the application DB."

    def add_arguments(self, parser):
        parser.add_argument("action", choices=("inventory", "copy", "status", "verify-public"))
        parser.add_argument("--manifest", required=True, help="Durable local JSON inventory (not a temporary container filesystem).")
        parser.add_argument("--state", help="Durable local SQLite progress journal; reuse on resume.")
        parser.add_argument("--commit", action="store_true", help="Actually copy missing remote objects; otherwise dry-run.")
        parser.add_argument("--workers", type=int, default=4)
        parser.add_argument("--limit", type=int)
        parser.add_argument("--max-seconds", type=int, default=600)
        parser.add_argument("--recheck", action="store_true", help="Revalidate already verified objects against R2 metadata.")

    def handle(self, *args, **options):
        manifest_path = Path(options["manifest"]).resolve()
        try:
            if options["action"] == "inventory":
                if options["commit"]:
                    raise CommandError("Inventory is read-only; --commit is not applicable.")
                if manifest_path.exists():
                    raise CommandError("Choose a new inventory filename; existing snapshots are retained.")
                manifest = build_manifest()
                atomic_json(manifest_path, manifest)
                self.stdout.write(f"Inventoried {len(manifest['entries'])} distinct images, including CMS text references. No files copied.")
                return
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            validate_manifest(manifest)
            if options["action"] == "copy" and not options["commit"]:
                self.stdout.write(f"DRY RUN: {len(manifest['entries'])} image objects. No remote calls or writes.")
                return
            if not options["state"]:
                raise CommandError("--state is required; preserve it and the inventory to resume.")
            state = Path(options["state"]).resolve()
            if options["action"] == "status" and not state.exists():
                raise CommandError("No progress journal exists yet.")
            if options["action"] == "copy" and settings.USE_R2_MEDIA:
                raise CommandError("Run legacy copying before enabling USE_R2_MEDIA.")
            with process_lock(str(state) + ".lock"):
                journal = TransferJournal(state)
                try:
                    if options["action"] == "verify-public":
                        report = verify_public_delivery(manifest, journal, limit=options["limit"],
                                                        max_seconds=options["max_seconds"], recheck=options["recheck"])
                    elif options["action"] == "status":
                        report = journal.report(manifest)
                    else:
                        def progress(count, status, issue):
                            if count % 25 == 0 or status == "failed":
                                self.stdout.write(f"Checked {count}: {status}" + (f" ({issue})" if issue else ""))
                                self.stdout.flush()
                        report = run_copy(manifest, journal, r2_client(), workers=options["workers"],
                                          limit=options["limit"], max_seconds=options["max_seconds"], progress=progress,
                                          recheck=options["recheck"])
                    atomic_json(str(state) + (".delivery.json" if options["action"] == "verify-public" else ".report.json"), report)
                    self.stdout.write(json.dumps(report, sort_keys=True))
                finally:
                    journal.close()
            if not report.get("ready_for_delivery_check", report.get("ready_for_cutover", False)):
                raise CommandError("Copy incomplete; keep the same journal and resume. Live delivery was not changed.")
        except CommandError:
            raise
        except (ValueError, OSError, KeyError, TypeError, json.JSONDecodeError):
            raise CommandError("Invalid configuration, inventory, or local journal; no cutover performed.") from None
