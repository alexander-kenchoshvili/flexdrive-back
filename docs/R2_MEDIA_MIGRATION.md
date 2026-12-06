# Cloudinary → R2: files copied, live cutover pending

2026-12-06. Owner subsequently authorized all-site copying with progress updates.
All20389 files (1551794246 bytes) are copied to private flexdrive-media and fully
verified against source bytes.0 failed/0 pending. A fresh production READ ONLY
inventory has the same digest/no new references. Durable ignored receipt:
`local-docs/search/r2-production/copy-complete.json`; inventory001/002 and
progress.sqlite3 are retained there for resume/incremental updates.
No copy process remains running. No deployment, production DB write, public
origin/DNS/CORS change or live switch occurred. Production still uses Cloudinary.
The earlier one-gallery local pilot remains separate (`docs/R2_MEDIA_PILOT.md`).

## Coverage and stable references

`R2MediaStorage` is the default Django media backend only when `USE_R2_MEDIA=True`.
All current website FileFields in catalog/pages use default storage: product
originals, three ready cropped WebP variants, active/dormant AI sources,
categories, CMS components/content items, make/model photos, blog teaser/cover
originals/variants and SEO pictures. All nonempty fields are inventoried,
including drafts, inactive records and dormant period photos. Nothing is
regenerated or re-cropped during copying. Existing dimensions, format, crop,
padding, white-background settings and product ordering remain in the database.

The inventory also scans website text/JSON fields for owned Cloudinary URLs;
the API renderer maps these URLs in nested payloads, CMS rich text and cached
data when enabled, preserving the editorial source in the DB. Each full URL,
including Cloudinary version and any explicit transformation, identifies its own
immutable `imported/<sha256-of-source-url>` object. FileFields and embedded URLs
share this same deterministic mapping. Only this cloud's public image/upload
origin can be fetched. Third-party images are left unchanged. Private contact
messages and customer/order data are not inventoried or published. Future file
models outside pages/catalog fail inventory for explicit scope review.

Frontend's existing source/picture selection passes non-Cloudinary URLs through.
Its Cloudinary-only f_auto/q_auto/width additions cease to apply to R2; existing
three ready image sizes remain. No claim that AVIF negotiation or on-the-fly
Cloudinary transformations are implemented on R2. Repository static SVG/icons
and other non-Cloudinary static assets stay deployed with the application.

## Transfer and resumption (completed; procedure retained for deltas)

Run from a durable workstation filesystem, not an ephemeral DO app container.
Use the intended PRODUCTION source DB with protected in-memory credentials;
do not export local media references or put DB passwords in arguments/files.
Inventory enforces PostgreSQL repeatable-read READ ONLY / SQLite query_only,
reads in bounded keyset batches, and performs no model save or asset HTTP call.

Examples below use ignored local state; they contain no credentials. Invoke with
the existing project's venv (production-source settings must be provided securely
at execution time). Keep both inventory and journal across agent context limits.

```powershell
.\venv\Scripts\python.exe manage.py r2_media inventory --manifest local-docs/search/r2-production/inventory-001.json
.\venv\Scripts\python.exe manage.py r2_media copy --manifest local-docs/search/r2-production/inventory-001.json
.\venv\Scripts\python.exe manage.py r2_media copy --manifest local-docs/search/r2-production/inventory-001.json --state local-docs/search/r2-production/progress.sqlite3 --commit --workers 4 --max-seconds 600
.\venv\Scripts\python.exe manage.py r2_media status --manifest local-docs/search/r2-production/inventory-001.json --state local-docs/search/r2-production/progress.sqlite3
```

Without `--commit`, copy is an offline dry-run. Real copy uses max32 workers,
default4; `--limit N` and `--max-seconds` bound each run. Time limits stop new
scheduling; bounded in-flight HTTP requests finish/checkpoint. Reuse the EXACT
same copy command/journal to continue. Verified files are skipped without
redownloading; failed/unstarted files are retried. Every result commits separately
with synchronous SQLite persistence. The journal is bound to source cloud and
R2 account/bucket. OS locks prevent simultaneous writers and release after crash.

Source GET disables redirects and refuses non-image/oversized bodies. Copy uses
bounded disk-spooled streams, no conversion, ContentMD5 and conditional
`IfNoneMatch=*` writes. It then downloads the R2 object and verifies SHA256/size
against source bytes plus ContentType/metadata/ETag. The GET response supplies
those values without extra HEAD round trips; --recheck still uses HEAD. The
operator wrapper reuses one source TLS session per worker. Existing conflicting objects
are never overwritten or deleted. A crash after PUT before checkpoint is safe:
the resumed run compares the existing destination to source rather than re-PUT.
Cloudinary access/quota errors and destination errors stop scheduling; journal
retains progress. No secret-bearing exception/response body is logged.

`--recheck` revisits verified files via R2 metadata/ETag and restores missing
objects only from exact source; a conflict fails closed. A fresh inventory file
can be loaded into the SAME journal: existing verified keys remain complete and
only added/changed references need new copies. Before cutover, export fresh
production inventory, copy the delta, recheck and confirm complete. Coordinate
an editorial upload pause for the final inventory/cutover window; otherwise an
upload after the final snapshot could be absent from R2. Normal shop orders and
catalog/price/stock operations are not part of this process.

## Delivery and cutover remain future work

### Current provider state — 2026-12-06

All20389 source files have been privately copied and verified. Owner authorized
DNS delegation after an action-time confirmation. Exact32-record original zone
was backed up and imported into Cloudflare Free; all original hosts remain DNS
only. Both assigned authoritative servers matched all source values (58 grouped
checks). Namespace saved kristin.ns.cloudflare.com and norm.ns.cloudflare.com.
Cloudflare is still waiting for registrar propagation. Existing storefront and
public site-settings API return200; mail MX/A values remain unchanged. Email
delivery itself was not tested.

R2 CORS has been saved for the storefront, www, admin API and HTTPS localhost
origins, GET/HEAD only. Public development URL remains disabled. Connecting
media.flexdrive.ge with minimum TLS1.2 failed while the zone was pending
('The specified zone id is not valid'); the form was canceled and the bucket
still has no custom domain. Retry only after the zone is Active. Configure cache
eligibility only for the media host, since imported object keys are extensionless.
No application cutover, push or deployment performed. Owner controls push/deploy.
The older paragraph below describes the earlier code-preparation state.

The current bucket is private. Copying objects does NOT create production public
delivery. A permanent HTTPS `R2_PUBLIC_BASE_URL` must be configured and tested;
the code rejects temporary r2.dev and private S3 endpoints. No DNS, public access,
CORS, Cloudflare billing/settings, DO environment or deployment was changed.
Configure CORS for storefront/admin origins if browser image processing/canvas
needs it; normal img display alone does not prove canvas/editor readiness.

After a public origin exists, this separate resumable check fetches every exact
object through that origin and compares SHA256/size to the private-copy journal:

```powershell
.\venv\Scripts\python.exe manage.py r2_media verify-public --manifest local-docs/search/r2-production/inventory-001.json --state local-docs/search/r2-production/progress.sqlite3 --max-seconds 600
```

Resume until `ready_for_cutover=true`. Delivery evidence is bound to public origin
and verified content hash. Wrong/absent images cannot pass. This check changes
only local progress, never storage selection. It does not test browser-specific
CORS, social scrapers or frontend production SSR caches; check those at rollout.

The owner may deploy the prepared backend with `USE_R2_MEDIA=False` while public
checks continue; this retains live Cloudinary delivery. Only AFTER completed fresh
inventory/copy/public verification, explicitly enable R2 using the validated
public URL and existing four bucket credentials. Never enable the local pilot
flag on DigitalOcean. Keep legacy Cloudinary config during transition/rollback.
R2 credentials alone do not activate the backend. No schema migration is needed.

New admin uploads get fresh UUID `r2/` keys, correct MIME, long immutable cache
headers and no remote deletes. Original sources can be reopened for each normal
crop/variant operation. New filenames fit existing ImageField limits. API cache
keys include provider, preventing an old Cloudinary response cache at cutover.
Frontend SSR caches must also be refreshed as part of rollout.

Rollback: set `USE_R2_MEDIA=False`, preserving `USE_CLOUDINARY_MEDIA=True` and
Cloudinary settings, and refresh backend/frontend caches. Old references return
to Cloudinary without DB rewrite. Cloudinary storage recognizes new `r2/` uploads
and still reads those from R2, so post-cutover uploads survive rollback. Keep R2
origin/credentials available. Neither provider's files are deleted by this code.

## Validation

43 focused network-blocked disposable-SQLite tests pass and cover exact file identity,
version/transform distinctions, own-origin checks, embedded/cached JSON content,
immutable uploads, repeated source opening, actual product crop/three variants
and detail API, full-site inventory and DB read-only enforcement, partial batch
resumption, quota/destination failures, interrupted-commit recovery, conflicts,
incremental inventory, public delivery checks, locking, and Cloudinary rollback.
Migration drift is clean. Existing public page cache tests pass. The separate
legacy CategoryCacheTests fixture fails before assertions because it creates a
published product without internal_sku (catalog_published_requires_sku); left
unchanged. Existing CKEditor/staticfiles warnings remain. No live PG concurrency,
full-site public delivery or production migration was claimed/tested in this stage.
