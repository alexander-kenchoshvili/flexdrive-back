# Vehicle make and model pages

**Production rollout completed, 2026-12-06:** pages0090–0094 applied, both repos
deployed by owner, then owner-authorized metadata/photo publication completed.
12 make pages and45 real production model pages are published/indexable, with43
approved WebP photos uploaded to durable Cloudinary storage and all downloaded
bytes verified. Production additionally has Toyota Camry/Venza; these2 cards
retain photo placeholders. All other approved photos transferred. Real production
IDs resolved by make/model slugs and existing home cards; no local IDs copied.
Subaru is `/vehicles/86-subaru`, Forester `/subaru-forester`. No ranges/periods.

Fresh read-only DB verification and all57 public CMS contracts pass; correct
canonical/model/breadcrumb context,43 photo URLs, all57 public XML sitemap entries
and index-follow SSR200 for Subaru/Forester/Camry verified. Homepage contains all12
hydration destinations; existing carousel SSR fallback renders only first8.
Guarded inserts preserved all original CMS rows; no catalog/fitment/financial or
FAQ changes. No further migration/push/deploy needed for this data rollout. Google
index inclusion is not yet confirmed; no Search Console submission was performed.
Affected CMS backup, uploaded-asset manifest and public verification are ignored at
`local-docs/search/crossmotors-comparison-20261206/production-vehicle-publication-20261206T131946Z/`.
Earlier schema/FAQ backup remains at
`local-docs/search/crossmotors-comparison-20261206/production-vehicle-migrations-20261206T122834Z/`.

Make-page copy also uses neutral wording: `Make — ავტონაწილები`, button
`Make — ყველა ნაწილი`, SEO `Make — ავტონაწილები | FlexDrive`. Dedicated neutral
SEO descriptions replace the fallback to suffixed homepage-card copy; card text
itself is unchanged. All12 local make SEO records refreshed after verified backup;
custom copy/route/noindex/catalog/photos preserved.31 backend and7 frontend checks
pass. Ignored backup/report: `local-docs/search/crossmotors-comparison-20261206/local-make-copy-*/`.
No production change or schema migration.

Model page wording now uses `Make Model — ავტონაწილები` consistently for visible
headings and Page names, with ` | FlexDrive` in SEO titles. Descriptions place the
name before the fixed word `მოდელისთვის`, avoiding a guessed Georgian suffix.
The preparer refreshes only exact legacy generated values; custom editorial copy
is preserved independently per field. All43 existing local pages/catalog titles
were refreshed after backup without route/photo/product/publication/index changes.
Backup/result: ignored `local-docs/search/crossmotors-comparison-20261206/local-model-copy-*/`.
30 focused backend/CMS/canonical tests pass, including legacy-copy migration and
editorial preservation; no new schema migration or production action.

## All existing homepage brands — current local scope, 2026-12-06

The owner expanded the same Subaru flow to the other eleven populated homepage
brands. Existing frontend Smart/Inner/ProductCatalog components are already
generic and require no extra UI or filtering code. `prepare_vehicle_model_pages
make_slug --publish-preview` now prepares a chosen make using real published
fitments; `prepare_subaru_model_pages` delegates to that same implementation.
Both setup commands remain local-development-SQLite only. Route collisions,
unknown/inactive/empty makes fail without overwriting other CMS pages. Existing
SEO, images and editorial settings are preserved; new pages default to noindex.

Prepared additional local makes/models: Volkswagen3, Audi5, Honda3, Toyota3,
Ford1, Lexus4, Mitsubishi1, Mazda4, BMW5, Mercedes4, Tesla2. Together with the
existing Subaru8, the home brand section now links to **12 make pages/43 model
pages**. Every model card opens its dedicated CMS catalog URL across all years.
Examples: `/vehicles/147-toyota`, `/vehicles/152-bmw`, `/vehicles/154-tesla`.
One/model optional admin image upload and placeholders remain shared.

Consistent SQLite backup preceded atomic local preparation. All eleven make and
35 model API payloads verified for context, model membership, canonical, noindex
and parent breadcrumbs. Exact original catalog rows/photos and every preexisting
CMS row were unchanged, including Subaru; SQLite integrity/FKs pass. Backup/report
is ignored under `local-docs/search/crossmotors-comparison-20261206/local-other-makes-*/`.
29 focused backend/CMS/canonical tests pass in memory SQLite with external sockets
blocked, covering multi-make isolation and setup preservation/collision guards.
No new schema migration, server/browser, production write, push or deploy. Local
data determines preview models; production will use its own published fitments
when reviewed metadata is prepared there. This supersedes Subaru-only scope below.

## Current agreed flow — 2026-12-06

This section supersedes the earlier period-card experiments recorded below.
Home's existing Subaru card → `/vehicles/143-subaru` (local CMS item ID) → one
compact card per model → `/subaru-forester`, `/subaru-outback`, etc. The last page
is the existing **ProductCatalog Smart component itself**, with all years for
that real make/model. There is no intervening model screen or duplicated product
catalog. Other makes keep their prior links.

`VehicleModelPage` only links a normal CMS `Page` to a real `VehicleModel`, with
an explicit publication flag. Normal `getCurrentContent` returns the existing
secondary/conf/data envelope, adding `vehicle_model` to ProductCatalog data.
The frontend derives make/model from that trusted context. Existing catalog APIs,
fitments, exact-year filtering and product routes are unchanged. Changing/clearing
the car leaves the model page for the normal catalog. Refining year, category,
search, price or sort retains the model route; pagination and Back preserve it.

Each model page has its own CMS SEO title, description and slashless canonical.
Visible and JSON-LD breadcrumbs share Home → Catalog → Subaru → Subaru Forester.
Filtered query variants are noindex/follow, canonical to the model base; plain
pagination has a self-canonical. Page/site noindex rules remain authoritative.
Sitemap includes only published, populated, active, enabled, indexable model pages;
public visibility is checked before cached responses. The existing pages:vehicles
cache and catalog/supplier/editorial invalidation are reused.

Cards show all years and one optional photo per model. Upload in Catalog → Vehicle
Models → selected Subaru model → მოდელის ფოტო, or Vehicle Model Images. Period
controls/admin/setup helpers and year_from/year_to additions were removed. The
already applied pages0092 table/model and existing period photos/rows are retained
as dormant history; they no longer control navigation or filtering.

Local pages0093 was applied after a verified SQLite backup. The local-only
`prepare_subaru_model_pages --publish-preview` command prepared eight Subaru model
pages, preserving existing editorial values on repeat runs. All remain **noindex
for local review**. Product/fitment/model-photo/old-period values are hash-identical;
SQLite integrity/FKs and eight actual API payloads checked. Backup/result is ignored
under `local-docs/search/crossmotors-comparison-20261206/local-model-pages-*/`.

Validation: 27 focused backend/CMS/canonical checks in disposable memory SQLite
with external sockets blocked; 45 frontend SSR/actual catalog route checks;
strict app vue-tsc, scoped ESLint, migration drift and whitespace checks passed.
Existing CKEditor/staticfiles warnings persist. No browser/server/full build or
production verification claimed. No production write, indexing request, push or
deployment. Eventual rollout requires both repos, pages0090–0093 in order and
reviewed production CMS metadata/publication/indexing; local SQLite is not copied
to production. Owner local visual review is next.

## Earlier implementation notes

Prepared locally on 2026-12-06. Owner requested backend only, then stop before frontend.

## Architecture

`VehicleMakePage` extends an existing `ContentItem` from `vehicle_brand_cards`,
referencing the real `catalog.VehicleMake` and a CMS `Page` used as its route.
The make and its models are not copied into a second catalog. The original brand
card's fields, images, SVG, sort order and existing catalog link behavior stay intact.

The existing single-view CMS request is used:

```json
{"slug": "vehicles", "single_id": 143, "single_slug": "subaru"}
```

The item ID above is the prepared **local** Subaru card, not a production ID.
Public requests for the prepared draft return 404 intentionally. A published,
populated page returns the existing `secondary/conf/data` envelope with
`componentName: VehicleMakeInner`. Its normal item data adds `vehicle`:

- make ID/name/slug, canonical relative URL and existing catalog query URL;
- model ID/name/slug, distinct product count and explicit descending `years`;
- make-wide distinct product count and breadcrumb items.

The canonical path follows the existing CMS convention:
`/vehicles/{content_item_id}-{content_item_slug}`. Wrong prefixes return 404;
old single slugs return the existing `canonical_path` redirect hint. Homepage
items expose an additive `vehicle_page` link only when the attached landing is
public. Existing frontend ignores this new field and keeps its existing links.

Models/years come from `ProductFitment`: active make/model and active or absent
engine, published product and active category. There is no in-stock-only rule;
public out-of-stock products remain discoverable like the catalog. Repeated or
overlapping fitments do not duplicate products. Gaps in years remain gaps. These
years are availability/fitment data, **not independently verified generations**.
No new range filter, year endpoint or existing catalog filter behavior was added.

## Publication, SEO and caching

- New records default to unpublished and `seo_noindex=True`.
- Visibility is revalidated before cached single-view responses. Inactive makes,
  invalid/mismatched card links, disabled route components and makes without
  public fitments cannot expose an old cached page.
- Own SEO title/description and canonical; route Page noindex remains authoritative.
- Sitemap includes only public, populated, indexable entries with an indexable
  parent. Lastmod includes editorial, make, model, fitment, engine and product
  timestamps available for the currently visible data.
- Existing response cache helper/15-minute default TTL is reused with a separate
  `pages:vehicles` group and request-body-aware keys. No new ENV/service/job.
- Editor saves/deletions invalidate the relevant response cache. Catalog make,
  model, engine, fitment, product/category saves invalidate it and cached homepage
  link metadata. The existing Cross Motors bulk-import completion hook also
  invalidates these groups; it bypasses per-row model signals normally.
- Arbitrary direct SQL/QuerySet updates outside these supported paths do not
  automatically emit Django signals; TTL or explicit group invalidation applies.

## Local preparation performed

Fresh preflight verified development mode and exact workspace `db.sqlite3`, with
external sockets blocked. Backed up SQLite using its backup API and verified it.
Exact pending plan: existing pages0089 (previously applied in production, still
pending locally), then new schema-only pages0090. Both applied locally with normal
Django migration handling. No remaining local migrations afterward.

`prepare_vehicle_make_page subaru` then prepared one draft attached to the existing
Subaru card, plus a hidden, noindex `vehicles` CMS route using VehicleBrandSwiper.
The command is idempotent, does not overwrite editorial settings and rejects
non-development/non-SQLite environments. It creates no fake makes/models/products.

Local result: `/vehicles/143-subaru`, unpublished/noindex, 8 models and 1,231 distinct
products from existing local fitments. Original brand card rows compared identical;
product count unchanged. Backup and result are ignored under:
`local-docs/search/crossmotors-comparison-20261206/local-vehicle-backup-20261205T211002Z/`.

## Validation and limits

21 focused checks pass: new vehicle-page coverage plus existing canonical route
checks. They use disposable in-memory SQLite with external sockets blocked and
exercise CMS payloads, make isolation, year gaps/overlaps, public-product rules,
inactive engines, publication/sitemap/alias guards, original cards, cache isolation,
fitment and bulk-import invalidation, and idempotent/local-only preparation.

An additional pages.tests run passed 18 existing checks and failed one existing
privacy fixture assertion (expects 5 items; seeded content has 7). The exact same
failure was reproduced with HEAD versions of every modified application module;
the new migration only adds its unused table in that probe. The unrelated test
was not changed. Migration drift check passes. Existing CKEditor/staticfiles
warnings remain. This is not a full-suite, browser or PostgreSQL concurrency claim.

## Next stage — not implemented yet

Frontend `VehicleMakeInner`, responsive model cards, final photos, model pages,
year selection and homepage link adoption remain future stages. No frontend file
was changed, server started, browser run, Google request made, production data
written, push or deployment performed.

Before any eventual production backend rollout apply pages0090 before the new
backend starts (pages0089 already applied in production). This stage adds **no
production landing rows automatically** and publishes nothing. Production setup
and indexing should be designed/reviewed with the completed frontend; keep draft
and noindex gates until then. Do not publish a landing while VehicleMakeInner is
absent from the deployed frontend.

## Frontend and optional photos — stage 2, 2026-12-06

Owner explicitly approved frontend work and requested empty image slots with
later admin uploads. This supersedes the preceding backend-only stop instruction.

- `VehicleMakeInner` and its `parts/VehicleModelCard` follow ComponentsLoader and
  the existing CMS single-view flow. No new route loader or catalog implementation.
- Existing homepage brand cards adopt a published matching `vehicle_page` URL;
  other brands retain their current catalog query links. No homepage section was
  duplicated or moved. Subaru alone is prepared locally.
- Desktop model grid (2 columns on tablet, 3 on wide desktop), compact horizontal
  model cards on mobile, stable photo slots and existing light/dark theme tokens.
  No photo search, image generation or final car asset was performed.
- Each card offers the actual available single years, preserving gaps. Model and
  optional exact year lead to the existing `/catalog?make=...&model=...&year=...`.
  New independent model/year SEO landing pages remain a later stage. This does
  not yet claim full indexed make/model/year architecture.
- Visible breadcrumbs and JSON-LD share the backend breadcrumb data. Cards and
  product links are server-rendered rather than wrapped in ClientOnly. Context7
  Nuxt docs verified standard NuxtLink query-object encoding and reactive useHead.

Optional `pages.VehicleModelImage` was added with migration pages0091, one photo
per real VehicleModel. Upload from **Catalog → Vehicle Models → open model →
მოდელის ფოტო → Save**; a standalone VehicleModelImage admin also exists.
New uploads are contained within 960x640 and stored as WebP using the existing
image-processing helper. Supplier import fields are unchanged and do not overwrite
these separate editorial photos. Photo changes invalidate the make-page cache.
An absent/failed image retains the same frontend slot with an existing photo icon.

Local-only SQLite preflight verified the exact database and a pages0091-only
migration plan, backed it up, applied the migration and enabled the existing
Subaru landing for local review. Its noindex and parent noindex remain True.
Actual local CMS view returns 200/VehicleMakeInner/8 models with null image URLs;
no photos were uploaded and original brand ContentItem rows compared unchanged.
Backup/result: ignored `local-docs/search/crossmotors-comparison-20261206/
local-vehicle-front-20261205T212424Z/`. Review at `/vehicles/143-subaru`.

Validation: 6 frontend SSR/navigation tests, scoped ESLint and strict app vue-tsc
pass; 23 backend vehicle/canonical checks pass in memory SQLite with external
sockets blocked, including optional upload/resize, admin inline and photo cache
invalidation. Migration drift and whitespace clean. Existing warnings/old privacy
test limitation described above remain. No browser automation, server start,
full build, real-device verification, production write, push or deployment.

Future production rollout needs pages0090 and pages0091 before the new backend
starts. Local activation does not publish a production landing. Keep production
indexing/publication decisions for the completed, reviewed flow.

## Compact period cards — owner correction, 2026-12-06

Owner explicitly rejected the large dropdown cards, chose the compact horizontal
model+period reference and authorized careful backend/range changes. This
supersedes the stage-2 card design and single-year-only card behavior.

`VehicleModelPeriod` stores a real model, start/end year, optional period-specific
photo, order, active flag and reference URL. End may be blank for an ongoing
navigation period. Active intervals for the same model cannot overlap; model
saves lock that model before validation, and admin inline validation also rejects
overlaps among new rows. There is no production PostgreSQL concurrency claim.
These are curated navigation groups, not automatically inferred generations or
proof that every product fits all years. Generic VehicleModelImage remains for
model-level uses; period cards intentionally do not inherit it.

Upload per card at **Catalog → Vehicle Models → open model → მოდელის პერიოდები →
the relevant period's image → Save**. No final car photos were fetched or generated.
Cards are one clickable horizontal tile with image slot, model, range badge,
count and CTA;3 wide-desktop/2 tablet/1 mobile columns. No card year dropdown.

Catalog filtering adds optional `year_from` and `year_to` to existing make/model
queries. Start alone is open-ended; end requires a start. Inverted ranges,
missing model and mixing exact `year` with a range are rejected. A product is
included when one of its existing fitments for the selected model intersects
the interval; matches from another model cannot satisfy its years. Universal
products retain existing inclusion rules. No fitments were rewritten or expanded.
Period cards count the same public fitments plus universal products. Products
shared across periods may appear under both without duplicate product records.

Frontend query/API state preserves a period with search, category, price, sort,
pagination and Back. Explicitly changing the car/exact year clears the period;
the original exact-year path remains. Compatibility labels/hint explicitly say
period results contain parts for different individual years, rather than implying
every part fits every year. Existing filtered-URL noindex/canonical rules remain.
Dedicated indexable model/period landing pages are still not implemented.

Local-only backed-up pages0092 migration applied. `prepare_subaru_periods` created
23 initial Subaru navigation groups; first6 are Forester2013–2018/2019–2021/
2022–2024 and Crosstrek2018–2020/2021–2023/2024–. Supplier navigation provided the
initial grouping reference; Impreza/Ascent chronology was checked separately.
These groups need the owner's market/catalog review before production; they do
not replace the product's saved fitment data. Older/unconfigured years remain
reachable from the all-parts catalog. No production seeding is in the migration.

Fresh local CMS API returns23 cards. First3 Forester card counts independently
match the actual catalog API query counts. All original ProductFitment IDs/model/
engine/years/notes compared identical by a memory-only hash. Local noindex stays
on, with no final images uploaded. Backup/result ignored under
`local-docs/search/crossmotors-comparison-20261206/local-periods-20261205T214731Z/`.

Validation:43 frontend actual Vue SSR/router checks and28 backend vehicle/CMS/
canonical checks pass, including period API conjunction, refinements, exact-year
regression, open ranges, invalid combinations, overlap rules, range retention and
Back. Scoped ESLint/strict app vue-tsc and migration drift/whitespace pass.
Broader CatalogAPITests could not run their assertions:46 tests share an old
fixture creating published products without internal_sku, hitting the existing
catalog_published_requires_sku constraint. One exact fixture failure was reproduced
with HEAD application modules; those unrelated fixtures were not changed. This
is not an all-tests-pass, browser-rendering or production-concurrency claim.

No browser/server start, new service/ENV, production write/indexing request,
push or deployment. Eventual rollout requires pages0090/0091/0092 before backend
start, plus reviewed production content setup. Do not infer indexing of the
filtered catalog from implementing the compact navigation cards.

## Subaru ranges corrected from production published inventory — 2026-12-06

Owner specifically required the published **production** catalog as the authority
because local data may be incomplete. Fresh PostgreSQL inspection used TLS,
database-enforced READ ONLY, a repeatable-read snapshot and bounded timeouts;
verified the intended primary/defaultdb/user. Only public Subaru product/fitment
fields were selected, with published products and the existing active category/
make/model/engine visibility rules. No production tables or metadata were written.

Snapshot:1,230 distinct published products,1,234 fitment rows,8 models. Forester
has7 actual published products with2008–2012 compatibility. Initial manually
chosen periods omitted2008–2009; that earlier configuration is superseded.

| Model | Production-based navigation periods |
|---|---|
| Forester |2008–2012;2013–2015;2016–2018;2019–2021;2022–2024;2025–2027|
| Crosstrek |2018–2020;2021–2023;2024–2026|
| Ascent |2019–2022;2023–2025|
| Impreza |2012–2016;2017–2019;2020–2023;2024–2026|
| Legacy |2015–2017;2018–2019;2020–2022;2023–2025|
| Outback |2010–2014;2015–2017;2018–2019;2020–2022;2023–2025;2026|
| WRX |2022–2024|
| XV |2012–2015;2016–2017|

These are disjoint navigation buckets covering inventory, not an asserted global
vehicle-generation/market taxonomy. Actual fitments overlap boundaries: e.g.
Forester2012–2018 intersects the first three navigation buckets. Saved fitments
remain authoritative; no product was given additional compatible years. Broad
shared hub fitments explain Outback2026 coverage; it is not a guessed body-panel
generation or a future inventory promise.

`pages/subaru_periods.py` stores reviewed boundaries plus a reusable coverage-gap
helper. Subaru rendering now adds real-inventory coverage cards for any uncovered
year segments or newly populated Subaru model, so additions cannot silently
disappear merely because the editorial period list is incomplete. Coverage IDs
are stable strings; frontend type accepts them. Other makes' behavior/data are
not advanced in this task. Ordinary cache/import invalidation covers these cards.

`prepare_subaru_periods --inventory-json <verified-public-production-snapshot>`
is still restricted to local development SQLite. It now reconciles only Subaru
period metadata, orders models/years logically, materializes additional inventory
gaps for per-card image editing and retires obsolete groups. Retired rows/images
are preserved; matching rows/photos reused. Other makes and every original local
fitment value were compared unchanged. Running it again is idempotent.

After a consistent local SQLite backup, prepared28 active local period records.
Coverage audit against **every year in every production snapshot fitment** finds
zero missing years across all8 models. Local current inventory renders27 cards:
the saved Outback2026 group has no overlapping local fitment; production has2.
Its configuration exists locally for admin photo setup. Counts and empty-group
hiding still reflect the database actually serving the page; production product
data was not copied locally or faked. No production changes/indexing/deployment.

Ignored public snapshot and local backup/report:
`local-docs/search/crossmotors-comparison-20261206/production-subaru-fitments.json`
and `production-reviewed-local-subaru-20261205T220354Z/` in the same directory.
No credentials were persisted; password was hidden input/in-memory only.

30 focused backend/CMS/canonical checks pass with external sockets blocked,
including2008–2012 fallback, newly published years/models, idempotent reconciliation,
photo retention and other-make/fitment preservation. Strict frontend app vue-tsc
passes for the additive ID type; existing43 SSR/router checks remain the preceding
period-flow baseline. No new schema migration, browser/server or full-suite run.
