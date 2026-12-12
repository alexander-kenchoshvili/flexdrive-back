# Project Instructions

## Published Category Hierarchy Applied On PRODUCTION - 2026-12-12

- Owner confirmed BOTH deployments and explicitly authorized PUBLISHED products
  only, excluding drafts/archives. Fresh primary/TLS/DB-enforced READ ONLY plan:
 1995 published,166 draft,53 archived. Applied1991 category_id moves and40 approved
  new children atomically.4 pre-existing electrical products stayed flat;1 sensor
  joined them, so electrical remains5. All other7 active families have NO direct
  published root rows. No unknown cases, no namespace seeds needed, no new schema.
- Uses real live root/category/type/OEM data, NEVER local IDs or SKU-prefix
  inference. Root-to-root corrections resolve to final approved children before
  writing.40 destinations created together to avoid cross-family dependency loop.
  No existing category metadata edited; owner-reserved product names unchanged.
- Verified compressed catalog/category/admin-metadata backup, reviewed digest,
  advisory lock, bounded locks/statements, published-only SQL/write guard and
  before/after preservation. ALL existing product fields except1991 category IDs
  unchanged, including ALL fields of166 drafts and53 archives. Category IDs,
  names/SEO/images/prices/SKU/stock/fitments/metadata otherwise preserved.
 6269 pre-existing part/year paths and2214 product URL values unchanged.
  Fresh independent READ ONLY connection verifies moves and protected rows.
- Evidence/operator (ignored): local-docs/search/category-planning/
  production-rollout-20261211T221110Z/ with before.json.gz,plan.json,old-urls.json,
  result.json,public-verification.json,search-regression-public.json;
  rollout_categories_production.py. Credentials only hidden stdin/memory.
- Normal public category API now48 populated categories (8 roots+40 children),
  all40 child counts/parents/ancestors match DB. Public sitemap contains all40.
 3 representative category SSR pages200/self-canonical/no noindex/breadcrumbs.
  Production zero-result categories=eleqtrooba&q=ნაკანეჩნიკი API0/SSR200 retains
  catalog-filter-scroll tree and no old dropdown. This is HTTP/SSR evidence,
  NOT interactive browser verification or Google index/ranking confirmation.
- Initial public list was temporarily stale; repeat normal GET confirmed fresh
 48-row cached response. No manual Redis purge/provider/ENV change claimed.
  No image transfer, push, deployment, names/SEO rewrite or further migration.
  Owner refreshes/reviews production; ALL older production-data-pending notes
  below are superseded. Future additions use category admin; drafts stay owner-managed.

## Category Identity Migration Applied On PRODUCTION - 2026-12-12

- Owner confirmed both pushes and authorized planned production migration before
  owner-controlled deploy. Applied EXACTLY catalog0034_product_collection_namespace
  to supplied primary/TLS DB after database-enforced read-only exact pending-plan
  check and verified compressed scoped backup.2214 existing products/13 categories.
- Atomic write guard allowed only additive column, namespace backfill and its
  migration record. Bounded locks/statements, advisory lock and drift check used.
  In-transaction comparison proves all prior product fields/category assignments,
  ALL categories, existing indexes/content types/permissions/migration rows intact.
  Fresh independent READ ONLY connection verifies all2214 namespace identities,
  old category IDs and migration completion. No category moves or child creation.
- Ignored backup/plan/receipt:
  local-docs/search/category-planning/production-migration-20261211T215645Z/ (UTC).
  Credentials only hidden stdin/in-memory, never saved in files or outputs.
  Operator: local-docs/search/category-planning/migrate_category_production.py.
- Owner now deploys BACKEND then FRONTEND and reports completion; do NOT deploy
  for them. NEXT production category data rollout still pending: fresh live rows,
  reviewed classification (no local IDs/SKU-prefix inference), approved destination
  preparation in both families before moves, preservation/URLs/cache/SEO checks.
  Recheck any namespace-empty products created by OLD runtime after migration;
  seed their exact pre-move current category slug before category rollout, with
  separate scoped plan/backup. No ENV/provider/cache/publication/DNS change here.
  This supersedes all older catalog0034-production-pending notes below.

## Paired Frontend Category Dropdown Regression Fixed LOCALLY - 2026-12-12

- Owner screenshot: selected category + header Enter restores query.categories;
  selectedCategorySlugs caused desktop/mobile category tree to switch to BaseSelect.
  Paired frontend now always uses shared tree with ID/slug/plural highlighting,
  all selected ancestor expansion and existing OR selection/mobile draft semantics.
  ProductCatalog/header/route/API/SEO/backend/data untouched in this bug fix.
-53 focused frontend filter/SSR/pagination tests and scoped ESLint/whitespace pass.
  Actual component tests cover zero-count categories, query single/multiple/numeric
  IDs, clear and desktop/mobile interactions. No browser/server/full storefront
  claim, production/push/deploy/ENV/provider action. See frontend AGENTS.md.

## Rear Links Moved LOCALLY Without Renaming - 2026-12-12

- Owner explicitly approved moving local1461/2509 (OEM20250FG021/20250FL010) to
  existing gitarebi-da-berketebi and RESERVED renaming for themselves. Names and
  descriptions MUST stay unchanged in this task. All rear-link deferral notes below
  are superseded. Suspension root now0 direct published rows;8 children/116
  published descendants, arms child33. No new category created here.
- Classifier handles these2 confirmed OEMs as arms (including if owner later
  renames them); unidentified rear-nakanechnik names still fail closed for review.
  Backup/all75-table comparison proves only2 category_id edits, ALL other fields/
  categories unchanged.4057 collection paths/2037 product URL values preserved;
  integrity/FKs/idempotence/API200 and14 focused offline tests pass. Evidence:
  local-docs/search/category-planning/rear-links-local-20261211T213657Z/ (UTC).
- No production/ENV/provider/frontend/browser/server/push/deploy/new migration.
  Future live suspension organizer now includes both approved rear-link OEM moves;
  local IDs/counts must not be copied. Owner still controls product-name edits.

## Brake Child Added LOCALLY; Rear Links Still Deferred - 2026-12-12

- Owner clarified approved name is 'სამუხრუჭე ნაწილები', NOT 'ხუნდები'. Added
  samukhruche-natsilebi under savali-natsilebi and moved ONLY local1780 'ხუნდები'
  OEM26296FJ020. Suspension now8 children/114 published descendants;2 rear-link
  rows1461/2509 stay directly at root, unchanged pending owner decision. This
  supersedes the brake-excluded/three-deferred note below ONLY for the pads.
- Classifier/organizer/tests updated; no new main category or rear-link rename/
  move. Backup/all75-table comparison proves exactly1 category_id edit +1 category;
 4057 collection paths/2037 product URL values and all other fields unchanged.
  Integrity/FKs/idempotence/API200 pass;14 focused offline suspension/collection
  tests pass. Receipt: local-docs/search/category-planning/brake-local-20261211T212646Z/.
- No production/ENV/provider/frontend/browser/server/push/deploy or new migration.
  Future live suspension plan includes this eighth child, still excludes rear links.

## Suspension Split Applied LOCALLY With Explicit Exclusions - 2026-12-12

- Owner approved7 proposed children but EXCLUDED the rear-knuckle/link decision
  and brake category. No brake child created. Leave exactly3 published source-root
  rows unchanged: local1461/2509 'უკანა უდარნი ნაკანეჩნიკი' OEM20250FG021/20250FL010,
  local1780 'ხუნდები' OEM26296FJ020. Do not move these even if OEM indicates arm;
  owner must decide separately. Do not claim all suspension products are assigned.
- Seven children/counts: amortizatorebi-da-saqrdenebi19; gitarebi-da-berketebi31;
  sharavoebi-da-sachis-detalebi14; stabilizatoris-detalebi9; tulkebi-da-rezinebi12;
  tsabkebi-da-borblis-detalebi20; qumbarebi-da-nakhevargherdzebi8.113 moved inside
  suspension. Owner-approved2 padmatorni mounts moved to existing engine details,
  1 padkarobachni to existing gearbox child.116 category moves total;8 archives stay.
- organize_suspension_categories uses shared digest/atomic/category-only organizer,
  external targets must be active under ENGINE_ROOT. Excluded names/OEMs first,
  no SKU-based classification. Manual children, other roots and custom copy stay.
- Backup/all75-table comparison proves only116 category_id changes and7 new rows.
 4057 part/year paths/2037 product URL values unchanged; all other data preserved.
  Integrity/FKs/replay (exact3 exclusions) and affected category APIs200 pass.
 28 scoped suspension/engine/hierarchy/collection offline tests pass. Evidence:
  local-docs/search/category-planning/suspension-local-20261211T211916Z/ (UTC).
- No production/ENV/provider/frontend/browser/server/push/deploy or new migration.
  Future rollout needs catalog0034 and engine+gearbox destination children, then
  fresh reviewed live suspension plan and separately authorized commit. Local IDs/
  counts are evidence only; never copy to production. Electrical intentionally flat.

## Cooling/Washer Subcategories Completed LOCALLY - 2026-12-12

- Owner approved6 children under existing cooling root: radiatorebi ('რადიატორები')24;
  ventilatorebi-da-difuzorebi ('ვენტილატორები და დიფუზორები')20;
  radiatoris-zhaluzebi ('რადიატორის ჟალუზები')5; gafartoebis-avzebi
  ('გაფართოების ავზები')6; tsylis-pompebi-da-milebi ('წყლის პომპები და მილები')4;
  minis-saretskhi-sistema ('მინის სარეცხი სისტემა')23. Washer system MUST remain
  a child of COOLING, superseding earlier suggestion to move it to body.
-15 radiator/tank mounts (incl rubber holder, upper metal support, bracket) moved
  to existing body dzaris-samagrebi-da-breketebi. Fan/diffuser frames stay with fans.
  Exactly97 published products moved;82 remain cooling descendants, zero direct
  published rows.3 archived rows preserved. No root renames or new main categories.
- New organize_cooling_categories reuses guarded digest/atomic/category-only
  organizer; validates external body mount parent. Washer/coolant tanks separated
  with approved names/known OEMs, PFM suffix normalized for matching only. Unknown
  generic tanks and charge-air pipe conflicts stay for review; no SKU classification.
  Existing manual children/custom metadata/archives/other roots untouched.
- Backup/all75-table comparison proves only97 category_id changes and6 new rows.
 4057 part/year paths and2037 product URL values unchanged, all other data preserved.
  Integrity/FKs/idempotence and affected API counts/ancestors200 pass;28 focused
  cooling/engine/hierarchy/collection offline tests pass. Receipt:
  local-docs/search/category-planning/cooling-local-20261211T211200Z/ (UTC folder).
- No production/ENV/provider/frontend/browser/server/push/deploy or new migration.
  Future rollout needs prior catalog0034, existing body mounts, fresh live cooling
  plan/digest and separately authorized commit; never copy local IDs/counts.
  Electrical stays intentionally FLAT (5 published local); suspension not split yet.

## Gearbox Child Completed LOCALLY - 2026-12-12

- Owner replaced earlier transmission deferral with approval for child
  'გადაცემათა კოლოფის ნაწილები' (gadacemis-kolofis-natsilebi) under existing
  dzravi-zetebi-da-filtrebi. NO separate transmission root, no root rename.
  Moved exactly3 formerly deferred published products: local1743/2287/2288.
  Engine family now4 children,32 published descendants and ZERO direct published
  rows. This SUPERSEDES older three-deferred/three-children instructions below.
- Engine classifier/organizer updated;04E103600 engine-sump exception still takes
  precedence over gearbox name.09G321370 gasket and gearbox pans use the approved
  child. Existing product names (including 'მატორის პრაკლადკა'), descriptions,
  OEM/SKU/namespace/URLs remain unchanged; owner authorized placement here.
- Backup/all75-table comparison proves only3 category_id edits and1 new child.
 4057 collection paths/2037 product URL values unchanged, integrity/FKs/idempotence
  and category APIs200/counts/ancestors pass.25 focused engine/hierarchy/collection
  offline tests pass. Evidence:
  local-docs/search/category-planning/gearbox-local-20261211T210129Z/ (UTC folder).
- No production/ENV/provider/frontend/browser/server/push/deploy or new migration.
  Future engine organizer includes fourth child automatically in fresh live plan;
  prior catalog0034 and separately authorized production data rollout still needed.

## Engine/Filter Subcategories Completed LOCALLY - 2026-12-12

- Owner approved3 children: filtrebi ('ფილტრები')8; haeris-filtris-korpusebi-da-khufebi
  ('ჰაერის ფილტრის კორპუსები და ხუფები')10; dzravis-detalebi ('ძრავის დეტალები')11.
  Five cooling items moved to existing cooling root; ambient sensor1J0919379
  moved to existing electrical root.35 published products moved in total.
- Owner explicitly REJECTED creating transmission root for now. Leave3 published
  products at engine root: local1743 gearbox pan/no OEM,2287 gasket09G321370,
  2288 gearbox pan09G321359. Do not claim engine has zero unassigned products.
  These3 are deliberately deferred, plus archived product unchanged. Other
  previously completed families still have zero direct published products.
- OEM conflicts matter:04E103600 is engine-sump family despite gearbox label;
  09G321370 is transmission gasket despite engine label.5C0145770A/04E145673
  are charge-air pipes despite water-pipe labels and stay engine details;
  5C0129618C intake duct stays engine details.03C145749B cooler and2 coolant
  pipes/2 water-pump products go cooling. Names/OEM/fitments were NOT corrected
  or invented; categorization only. No SKU-series classification.
- organize_engine_categories reuses guarded preview/digest/atomic organizer,
  requiring external destinations to be active ROOTS. Unknowns/deferred gearbox
  parts stay for review; manual children/archives/other roots untouched.
  Backup/all75-table comparison allows only35 category_id changes and3 new rows;
  all other category/product/CMS/commerce data unchanged.4057 collection paths,
  2037 product URL values preserved; integrity/FKs/idempotence/API200 pass.
  41 focused offline tests pass. Receipt:
  local-docs/search/category-planning/engine-local-20261211T205518Z/ (UTC folder).
- No production/ENV/provider/frontend/server/browser/push/deploy or new migration.
  Future production needs catalog0034 plus fresh reviewed live engine organizer
  plan and separately authorized commit; do not copy local counts/IDs. Keep
  deferred transmission products until owner chooses their final family.

## Mirror Subcategories Completed LOCALLY - 2026-12-12

- Owner approved only2 children: gverditi-sarkeebi ('გვერდითი სარკეები')56 and
  sarkis-khufebi ('სარკის ხუფები')28. All84 published local mirror products moved;
  zero published mirror-root rows remain. Covers stay under mirrors; no cross-root
  move, functional/mirrored-side subdivisions or speculative future categories.
- organize_mirror_categories reuses guarded dry-run/digest/atomic organizer,
  explicitly no external targets. Type-name rules distinguish covers (including
  comma-separated names) and mirror assemblies; unknown glass/mount names stay
  for review. Existing manual children, custom names, archived/other roots preserved.
- Backup/all75-table comparison allows ONLY84 category_id changes and2 new children.
  Existing categories, product SKU/namespace/prices/stock/images/fitments/timestamps
  and all other rows unchanged.4057 part/year paths and2037 product URL values
  preserved; integrity/FKs/idempotence and category APIs200 pass.38 focused offline
  tests pass. Receipt: local-docs/search/category-planning/mirrors-local-20261211T204931Z/
  (UTC directory; local date Dec12). Local counts are not production constraints.
- No frontend/production/provider/ENV/browser/server/push/deploy action or new
  schema migration. Prior catalog0034 still required for future production rollout,
  followed by separate authorized fresh live mirror plan/digest/commit. Shared
  frontend category tree handles data; homepage/header roots only, top chips absent.

## Lighting Subcategories Completed LOCALLY - 2026-12-12

- Owner approved FOUR children, specifically the simple name 'წინა ფარები':
  tsina-farebi81 (includes2 existing front-lamp plastic parts),
  ukana-farebi-da-stopebi66, sanisle-farebi31 (includes rear fog lamp), amreklebi25.
  Approved corrections:8 fog trims/frames to existing exterior fog-frame child,
  2 fog mounts to body mounts,2 rear-reflector bezels to exterior bumper details.
  Bezel OEM57731FN640/650 confirmed in rear-bumper parts catalogs. Names/SKU
  prefixes were NOT used to infer vehicle generation or change product codes.
- New organize_lighting_categories reuses preview/digest/atomic/category-only
  organizer and validates external parent families. Classifier separates mounts/
  trims before lamp keywords; unknowns stay for review. Manual children, other
  roots, archived products and custom category metadata remain unchanged.
- Exactly215 local published products moved,4 categories added. Zero published
  root-direct rows remain in lighting/body/exterior. Backup + all75-table comparison
  proves only these category_id changes and4 additions; all other data including
  SKU/namespace/prices/stock/images/fitments/orders preserved.4057 part/year paths
  and2037 product URL values unchanged. Integrity/FKs/idempotence and all affected
  category detail APIs200/counts/ancestors pass.36 focused offline tests pass.
  Evidence: local-docs/search/category-planning/lighting-local-20261211T204404Z/
  (UTC folder; user-facing date Dec12). Production snapshot had213 lighting rows;
  local has215, so do not hardcode local counts/IDs for future production plans.
- No frontend/browser/server/production/provider/ENV/push/deploy changes, no new
  migration. Future rollout needs previous catalog0034, approved destinations in
  body/exterior, then fresh live lighting dry-run/reviewed digest and separately
  authorized commit. Shared frontend tree already shows the new data; top chips
  stay absent and homepage/header keep roots only. Other families still pending.

## Remaining Exterior 200 Completed LOCALLY - 2026-12-12

- Owner approved exact200 mapping. Moved120 to existing body children:109 mounts/
  rails/battery tray,7 covers/liners/cowl panels,2 hood hinges,2 beam feet.
  Other80:18 bumper details,14 fog frames/trim,17 mouldings/decorative details,
  7 complete bumpers/kits,4 grilles,20 doors/trunk. ONLY new child is
  karebi-da-sabarguli ('კარები და საბარგული'), under exterior root.
- Both body and exterior roots now have ZERO direct published products; all are
  in children. Other families remain outside this step. Classifier uses part
  names, not SKU series. Full bumper kits stay bumpers even with fog lights;
  all mounts/rails share body mounts. External destinations must be active and
  under the approved body parent; manual child assignments are preserved.
- Backup + all75-table comparison proves exactly200 category_id changes and1
  new category, no edits to existing categories or any other data. All4057 part/
  year paths and2037 product URL values unchanged; integrity/FKs/idempotence and
  affected category APIs200/counts/ancestors pass.33 focused offline tests pass.
  Receipt: local-docs/search/category-planning/exterior-complete-local-20261211T203622Z/
  (UTC folder; local date Dec12). Proposal JSON retained unchanged as approved input.
- No production/ENV/provider/frontend/browser/server/push/deploy action, no new
  migration beyond earlier catalog0034. Future production must FIRST prepare
  approved destination children in BOTH families without product moves, then
  dry-run/review/commit each organizer against LIVE root rows after0034/deploys.
  This supersedes older exterior-first-only rollout advice: exterior now needs
  body destinations, while body needs exterior bumper details. Never copy local
  IDs to production; production writes still require separate authorization.

## Remaining Body Products Completed LOCALLY - 2026-12-12

- Owner approved all remaining21 assignments, rejecting a lower-guards group.
  Seven air-filter housing covers moved to existing engine/filter root; two
  confirmed bumper lower valance/diffuser parts moved to existing exterior
  bamperis-detalebi. Six body covers joined the existing liner child, renamed
  'ძარის საფარები და დამცავები' IN PLACE (same PK/slug); six trim/frunk/airbag-cover
  items moved to new 'სალონისა და საბარგულის დეტალები'. Engine-guards unchanged.
- Body now has8 children and405 published products in descendants, zero directly
  unassigned published products. Body organizer includes these rules, confirmed
  OEM exceptions, guarded generated-copy-only metadata refresh and exact external
  parent validation. Custom SEO stays intact; plans bind desired metadata and
  actual changes into digest. Existing manual child assignments remain untouched.
- Backup + all75-table comparison permits ONLY21 category_id values,1 new child
  and the old liner child's approved name/SEO/updated_at. All product names/SKUs/
  price/stock/images/fitments/CMS/orders/namespace/migration metadata preserved;
 4057 part/year paths and2037 product URL values identical. Idempotence,
  integrity/FKs and actual destination detail APIs200/counts/ancestors pass.
  Receipt: local-docs/search/category-planning/body-complete-local-20261211T201334Z/
  (UTC run name; user-facing date is Dec12 Asia/Tbilisi).
-30 focused body/hierarchy/collection offline tests pass, no external sockets.
  No frontend/ENV/provider/server/browser/production/push/deploy action here.
  No new schema migration. Production rollout still needs prior catalog0034 and
  both code deployments; apply reviewed exterior plan FIRST to create the bumper
  destination, then reviewed body plan on live root data. No production writes
  authorized in this step, and no local category IDs copied to production.

## Body Subcategories Prepared LOCALLY - 2026-12-11

- Owner approved the seven proposed body children after excluding cooling parts.
  Added BODY_CHILDREN/type classifier and organize_body_categories, reusing the
  existing dry-run/digest/atomic organizer. It reads ONLY body-root draft/published
  products; manual children, other roots and archived rows stay unchanged.
  Classification uses actual name and confirmed OEM references, NEVER SKU series.
- Seven local children: hood hinges/locks83; inner fender liners63; brackets115;
  screens/frame details68; beams23; engine guards24; air guides/intakes17.
 393 products moved to children,11 confirmed cooling fan/shroud/shutter items moved
  to the existing cooling root;21 ambiguous items remain at body root for review.
  Owner-confirmed body-root water tank is covered by the correction rule; it is
  not present as a body-root row in this local copy, so no missing product imported.
- Local backup and all75-table comparison prove ONLY product.category_id and7
  additional category rows changed. Existing exterior children, SKU/namespace/
  prices/stock/fitments/images/content/orders/migration metadata preserved.
 4057 old part/year paths +2037 existing product URL property values unchanged;
  integrity/FKs and idempotence pass. Actual7 child detail APIs200 with correct
  counts and body ancestors. Ignored receipt/plan/backup:
  local-docs/search/category-planning/body-local-20261211T180759Z/.
-28 focused body/hierarchy/collection offline tests pass (6 new body tests),
  external sockets blocked; whitespace pass. No browser/frontend code/server/
  production/ENV/provider/push/deploy action. Existing frontend tree automatically
  displays the family; top chips remain removed at every resolution.
- No additional schema migration beyond previously prepared catalog0034.
  Future production needs its own body organizer dry-run on correct live roots,
  reviewed digest, backup and separately authorized commit after0034/both code
  deployments. Never copy local category IDs or infer roots from SKU codes.

## Category Hierarchy First Exterior Family Prepared LOCALLY - 2026-12-11

- Owner clarified legacy SKU prefixes may reflect old category mistakes. NEVER
  classify/reassign category from SKU digits/series. Correct production category
  and confirmed part name/type determine classification; old SKU matching was
  only cross-database record comparison. Keep assigned codes. Agree names and
  membership before other families. Small/homogeneous categories may stay flat;
  owner can later add children via Category Parent and assign products in admin
  without a code deployment. Direct parent products and children may coexist.
- Owner authorized implementation after CATEGORY_HIERARCHY_PLAN.md. Shared
  CategoryTree handles active ancestry, descendants, deduplicated parent counts/
  facets, category/suggestion/vehicle/VIN filtering, ancestors and sitemap/noindex.
  Paired frontend uses shared mobile/desktop tree and category/product visible+
  JSON-LD breadcrumbs; homepage keeps roots. Owner subsequently removed the
  duplicate top subcategory chips at every viewport; only filter tree remains.
  No global scroll/router/loader/hero/media/checkout change.
- catalog0034 adds collection_namespace in place and seeds exact prior category
  slugs without Product.save side effects. Existing /parts/ identities survive
  category moves, including across roots; new publication fixes root namespace.
  Removed redundant fixed category from part listing context. Existing SKU root
  counter/preservation remains. Admin category labels show full ancestry; bulk
  Publish fills namespace and status actions invalidate page/vehicle/category cache.
- Owner clarified LOCAL category allocation is incorrect; PRODUCTION is correct.
  Production received NO writes. Local IDs differ: align only by unique public
  company SKU, never by public DB IDs.1977 published local matches aligned to public
  production root assignments;18 public SKUs missing locally left unimported.
  Undo prior trial cross-root inference. Reusable organizer only splits existing
  exterior-root assignments; other roots/manual children/archived stay unchanged.
- Seven exterior children populated in reviewed local scope;188 uncertain names
  remain at root. Backup + full75-table preservation comparison permits ONLY
  category_id/new namespace,7 new categories and1 migration row.4057 prior part
  paths identical; integrity/FKs clean. Other data, prices/SKUs/stock/images/
  fitments/CMS/orders intact. Actual local category/product API200 and ancestors.
-146 offline backend tests pass;1 PostgreSQL concurrency test skipped on SQLite.
 59 frontend filter/route/SSR/pagination tests, scoped ESLint, strict app vue-tsc,
  migration drift and whitespace pass. No browser/server/full build performed.
  Ignored receipts/backups: local-docs/search/category-planning/; final baseline
  production-aligned-local-20261211T172403Z/. Owner local visual review next.
- No push/deploy/ENV/provider/production action. Future rollout is NOT push-only:
  backup + additive0034, both deployments, THEN fresh production organizer dry-run
  and separately authorized digest-bound data commit/cache invalidation. No local
  FK/IDs copied to production. See updated category plan and collection docs.

## Derived Vehicle Year Part Listings Prepared LOCALLY - 2026-12-11

- Owner requested Google entry pages for make/model/year/part-name combinations,
  excluding price/sort/arbitrary search. Added bounded real /parts/ listings via
  existing getCurrentContent -> ProductCatalog, own SEO/canonical/breadcrumbs,
  sitemap. Owner then removed the visual part/year link blocks entirely; no hidden
  link lists remain. Sitemap discovery remains; internal discovery links are reduced.
  No schema or per-combination CMS insert.
- catalog.collection_pages derives normalized exact part groups from published
  product names/category; only side markers merge, other supplied distinctions
  survive. Existing ProductFitment inclusive years remain authoritative; gaps,
  active engines, publication/noindex and configured model-component gates apply.
  Unknown/empty paths404. New part filter intersects the existing catalog engine.
- Existing versioned vehicle cache + admin on_commit invalidation refreshes new
  names/years automatically. Local read-only inventory:990 model/part groups and
  3067 year/part combinations; preview model noindex flags remain authoritative.
- Source/API/cache and existing model-page regression tests run in disposable
  SQLite with sockets blocked. Frontend type/lint/filter/history/pagination and
  real component SSR checks; no browser/server/production/push/deploy action.
  Owner deploys backend then frontend; no migration/media transfer. See
  docs/CATALOG_COLLECTION_PAGES.md. Google inclusion/ranking remains unverified.

## Homepage Session Migrations Applied On PRODUCTION - 2026-12-11

- Owner explicitly authorized production migration; applied exactly pages0096–0102
  on the supplied primary/TLS database after scoped verified backup. Atomic rollout
  used bounded locks/statements and permitted only approved CMS/schema/metadata writes.
- Fresh independent database-enforced READ ONLY verification confirms all7 migrations,
  exact approved copy in15 ContentItems and1 HowItWorks subtitle. Other snapshotted
  CMS rows and existing migration/content-type/permission metadata remain unchanged.
  HeroSlide table added with1 content type and4 permissions; no hero rows created.
- Owner will upload images and configure the new hero slide manually. No image upload,
  provider/ENV change, push or deployment performed. Owner deploys backend then frontend.
  Ignored backup/plan/result: local-docs/search/session-production/run-20261211T114401Z/.
  Credentials were used only through hidden stdin/in-memory, never saved to files.
  Supersedes production-pending notes below for this homepage session.

## Registered Tab Benefits Copy Updated LOCALLY - 2026-12-11

- Owner corrected purpose: registered tab explains registration BENEFITS, not
  checkout steps. Approved ONLY four main card titles/descriptions: save wanted
  parts / saved addresses / order status / order history. LATEST owner now approved
  ONE top right card: 'ჯერ არ გაქვს ანგარიში?' and
  '[[დარეგისტრირდი]] და გამოიყენე ანგარიშის ყველა უპირატესობა.' No login link.
  Extra two registered sidebar cards hidden in frontend (CMS rows retained),
  original sidebar placement/design retained. Guest sidebar remains unchanged.
- pages0102 changes only first registered sidebar title/description; backed-up
  local SQLite applied with complete table preservation comparison, API200 and
  integrity/FKs pass. Main registered icons now Heart / MapPin / CheckCircle /
  Clock, matching wishlist / address / status / history; signup card UserPlus.
  375/1440 light/dark actual-component preview confirms4 benefits +1 signup note,
  /register link and guest flow unchanged, no overflow. Strict app vue-tsc, scoped
  lint and updated3 offline tests pass. Ignored signup-* evidence in same folder.
- pages0101 updates known defaults field-by-field, preserves custom copy and rejects
  duplicate positions before partial writes. Backed-up local SQLite applied;
  full-table comparison proves only four registered_step title/description pairs
  plus migration metadata changed. Guest flow and ALL right-side cards preserved.
  Frontend badge now shows4 უპირატესობა only on registered tab; guest keeps4 ნაბიჯი.
- Actual CMS API200/exact copy, integrity/FKs,3 focused offline tests and scoped
  frontend lint pass. Ignored evidence under local-docs/search/how-it-works/.
  No schema/provider/ENV/production/push/deploy action. Owner local review next;
  keep the approved single-sidebar-card layout until new instructions.

## How It Works Guest Copy Updated LOCALLY - 2026-12-11

- Owner approved four guest steps: search / buy-now-or-cart / contact-address /
  receive order number and check status. Subtitle uses owner wording
  'შეუკვეთე როგორც სტუმარმა...'; frontend tab changes ONLY რეგისტრაცია →
  რეგისტრირებული. Switcher remains in original location; guest label remains სტუმარი.
  Main heading and registered-flow content are unchanged. LATEST owner decision:
  guest sidebar title stays 'სტუმრად ყიდვა სწრაფია'; description ONLY
  '[[დარეგისტრირდი]], თუ გინდა შეკვეთების ისტორია და Wishlist შეინახო.'
  Existing registration link preserved. pages0100 applied locally after backup;
  full-table comparison proves only that description + migration metadata changed.
  Actual CMS API200, integrity/FKs and updated3 focused tests pass.
- pages0099 guarded known-default text refresh; backed-up local SQLite applied.
  Full table comparison permits only four guest titles/descriptions, one component
  subtitle and migration metadata. Sidebar/registered rows and all other data
  preserved; CMS API200 returns exact copy; integrity/FKs and3 focused offline tests
  pass, plus frontend scoped lint. Evidence: local-docs/search/how-it-works/.
  No layout/schema/provider/ENV/production/push/deploy action; future rollout needs
  paired frontend label + owner-approved backend0099–0100 and normal cache refresh.

## Order Confidence Copy Updated LOCALLY - 2026-12-11

- Owner approved exact four concise titles/descriptions: select part, guest order,
  payment methods incl installments/split payment, and delivery cost/conditions.
  pages0098 updates known defaults field-by-field; custom editorial copy preserved,
  duplicate positions fail before any partial update, reverse noop. No layout change.
- Guarded local SQLite backup then0098 applied. Full-table comparison permits ONLY
  titles/descriptions of four order_confidence_cards and migration metadata; every
  other CMS/catalog/commerce row preserved. Actual local CMS API200 returns exact
  approved copy; integrity/FKs and3 focused copy/API/idempotence/preservation tests
  pass with external sockets blocked. Evidence: local-docs/search/order-confidence/.
  No schema/frontend/ENV/provider/production/push/deploy action. Eventual production
  data rollout requires owner-approved0098 and usual content-cache refresh if needed.

## Value Proposition Cards Refined LOCALLY - 2026-12-11

- Owner required responsive cards, first card title/description unchanged, and
  installment + split-payment added to second description. Existing images and
  third copy retained. New layout separates text/image: vertical below560px,
  side-by-side560–1023px, three equal vertical cards at1024+. Upper icons retained,
  redundant bottom bars removed, readable fixed dark card surfaces in both themes.
- pages0097 changes ONLY known generated payment-card descriptions, keeps custom
  editorial copy, rejects ambiguous duplicates; reverse noop. Verified local SQLite
  backup then0097 applied; full table comparison proves ONLY payment description
  changed apart from migration metadata. First/third rows and all images preserved;
  integrity/FKs pass. No schema, production/provider/ENV/push/deploy action.
-3 focused offline copy/idempotence/custom-preservation tests, scoped lint, strict
  app vue-tsc and whitespace pass. Actual components/local CMS text/images verified
  in isolated preview at320/375/430/560/768/1024/1280/1440/1920, light/dark: no
  text/image overlap, clipping or horizontal overflow; desktop descriptions aligned.
  Ignored evidence: local-docs/search/value-proposition/. Owner reviews normal local
  site next. Eventual owner-approved production rollout needs frontend + backend0097
  and normal content-cache refresh if enabled; none executed here.

## Mobile Header Height Reduced LOCALLY - 2026-12-11

- Owner approved320–767px-only logo/topbar reduction. Paired frontend Header.vue:
  mobile logo heights36/40/44/48/50px across existing breakpoints, proportional
  widths; top-row min48px and vertical padding6px. At768px+ previous sizing restored.
  Action buttons, search logic, drawer logo, hero dimensions and all copy unchanged.
- Scoped lint, strict app vue-tsc and3 existing header route-policy tests pass.
  Isolated real Header/Hero before-after preview (mock stores/search/icons) at
  320/375/430/640/767/768/1024/1440 proves14–20px saved below768, no saved height or
  layout change at768+, no logo/actions overlap or horizontal overflow, identical
  hero height. Real drawer open/close passes. This is not a full storefront test.
  Ignored baseline/comparison/screenshots: local-docs/search/mobile-header/.
  Owner reviews normal local app next; no push/deploy/provider/backend changes.

## Homepage Hero Slider Prepared LOCALLY - 2026-12-11

- Owner's visual follow-up refined ONLY the new slide's dark background to a
  graphite studio surface with soft silver light behind parts and subtle brand
  green reflection. Light CSS/images unchanged.375/768/1440 light/dark preview
  and focused lint/whitespace pass; ignored studio-*.png evidence in same folder.
- Owner approved local mobile-first two-slide hero, existing first copy/images and
  financing retained. Additional parts composition and catalog CTA; Swiper loop
  continues forward every5s using native Autoplay. LATEST owner decision: ONLY
  clickable bottom DOTS, no arrows/pause button, no10s delay, no hover/focus/offscreen
  custom pause. Custom scheduler + old timer tests removed; manual/swipe continues5s.
  Reduced-motion support retained. Tailwind + existing light/dark tokens; three alpha WebPs.
- pages0096 adds HeroSlide related to Component, with title/subtitle/CTA text and
  internal URL, image triplet, enabled/order. Inline in HeroSection Component admin;
  API serializers/prefetch/cache invalidation integrated. First Component remains
  legacy first slide; no added data means original frontend fallback. Fixed legacy
  dark selector scoping which incorrectly styled the whole .dark element.
- Backed-up guarded local SQLite0096 applied; one additional slide and local files
  prepared without provider/ENV/network write. Independent original backup comparison
  preserves ALL74 legacy tables (metadata append-only); integrity/FKs/API200 pass.
  assets/hero contains generated images + exact prompts. scripts/prepare_local_hero.py
  dry-runs by default, development db.sqlite3/filesystem/cache-off only.
-7 backend +4 current frontend URL/actual SSR tests pass; strict app vue-tsc, scoped lint,
  drift/whitespace pass. Real components/CSS/local payload verified in isolated
  temporary preview at320/375/430/768/1024/1440/1920 light/dark, forward loop,
  touch/dots/equal-height. Simplified browser check confirms hover does not stop
  autoplay and manual selection also resumes at5s. This is NOT a full running storefront
  check. Owner starts normal local servers for visual review. No push/deploy or
  production/provider changes; future production requires0096 + reviewed CMS uploads.
  docs/HERO_SLIDER.md records all details; local evidence under ignored
  local-docs/search/hero-slider/. Existing unrelated Footer/Hub work preserved.

## FlexDrive Hub Planning Handoff - 2026-12-11

- Owner requested a durable Georgian plan for the future supplier workspace at
  hub.flexdrive.ge. Read docs/FLEXDRIVE_HUB_PLAN.md before Hub work; it separates
  confirmed requirements, proposals, deferred decisions and phased acceptance.
- Priorities: simple supplier inventory/sales, structured catalog data, mobile
  product photos, Excel import/export, tenant isolation and the five-unit reserve.
  Supplier cost changes MUST preserve the storefront sale price and use the
  existing price-review queue; retain existing loss/unknown-cost purchase guards
  unless separately resolved. Supplier order photos are not a required feature.
- Supplier confirms availability, owner requests courier booking, then the same
  shipment label becomes accessible in Hub without manual file forwarding.
  Exact integration is unimplemented. Multi-supplier customer orders are D01,
  explicitly deferred until order integration; no shipping policy chosen yet.
- Documentation only: phase 0 complete; proposed next phase is targeted technical
  discovery. No Hub code/schema/accounts/DB/provider/DNS/hosting changes, push or
  deploy. Update the plan with later decisions and actual verification evidence.

## Emergency LIVE R2 DNS Resolution Restored - 2026-12-06

- Owner deployed/enabled R2 and reported all images ERR_NAME_NOT_RESOLVED.
  Root cause proved: media.flexdrive.ge existed on both Cloudflare NS and Google
  DNS, but BOTH old Namespace NS and1.1.1.1 returned NXDOMAIN. Cached old domain
  delegation still existed. Previous advice to activate immediately was premature.
  No missing/copied-file or app code error established. Do not repeat broad audit.
- Owner urgently authorized repair. Native cPanel Zone Editor added EXACTLY two
  temporary bridge A records TO OLD Namespace zone for media.flexdrive.ge, TTL300:
  104.21.54.244 and172.67.169.167 (both current CF authoritative A answers).
  Saved together using Save All Records; UI success 'saved2 records', total34
  vs original32. No original site/API/mail records or nameservers altered.
  Initial one-IP save was auto-review rejected; no action executed. Safer full
  two-record RRset submitted and accepted, not a bypass of rejected action.
- Purged media A and AAAA through public1.1.1.1 purge-cache UI (queued), cleared
  Chrome Host Resolver Cache through chrome://net-internals/#dns. OS ipconfig
  flushdns failed for lack of elevation; did NOT claim OS cache flushed.
  Fresh direct reads from ns1/ns2.namespace.life,1.1.1.1 and8.8.8.8 now ALL return
  BOTH correct IPv4s. Other recursive caches may retain earlier negative answers.
- Actual live storefront opened in owner's Chrome after clear: screenshot proves
  hero/banner and featured wing/hood/bumper photos restored visibly. No new
  push/deploy, ENV edit, DB write, photo recopy/delete or provider security toggle.
  Keep temporary old-zone bridge records during migration; they are NOT permanent
  fixed origin addresses. Later remove only once delegation propagation/negative
  caches have settled; never pin CF edge A addresses as permanent media design.
- Owner explicitly stopped long public GET checks earlier. Full all20389 private
  copies verified, public check PARTIAL only; don't claim full public completion.
  Site now demonstrably uses R2, superseding earlier not-yet-activated notes.

## R2 Media Domain Active And Scoped Cache Rule Applied - 2026-12-06

- Owner returned with active Cloudflare screenshot; continued previously approved
  media-domain connection. R2 Custom Domain media.flexdrive.ge successfully added,
  minimum TLS1.2, access Enabled, UI independently confirms Active. r2.dev stays
  disabled. Cloudflare cache rule 'FlexDrive R2 media only' is Active and matches
  ONLY full URI wildcard https://media.flexdrive.ge/*, Eligible for cache, no TTL
  overrides. Does not match shop/API/mail. No existing site proxy setting changed.
- Targeted public reads verify HTTP200 images, exact Origin-specific CORS for
  https://api.flexdrive.ge, https://flexdrive.ge, https://localhost:3000, and CDN
  HIT with public max-age31536000 immutable. Storefront and site-settings API200.
  Both assigned nameservers again match all32 original records (58 grouped checks),
  public mail MX/A unchanged. Some recursive NS answers retain old cache. No email
  message sent or end-to-end email delivery claim.
- During initial domain initialization, one public GET530 became200 on retry;
  private object's metadata was intact. No image overwritten or recopied. Full
  public exact-SHA256/size/MIME check is IN PROGRESS, NOT yet claimed complete.
  Ignored operator verify_public_parallel.py uses64 HTTPS readers,4 bounded tries
  for transient failures, local journal commits64 successful files at a time;
  interrupted checks safely redo only uncommitted public GETs. Copy checkpoints
  untouched. Journal process_lock prevents simultaneous operators.
- Local state remains local-docs/search/r2-production/progress.sqlite3;
  public-delivery-result.json gives last completed run (may be older than active
  progress). Do not start another run while current exec session active. Latest
  started session19019, from3841/20389 validated files; poll current session status.
- R2 application files remain uncommitted; owner controls code push/deploy. No
  production USE_R2_MEDIA or R2_PUBLIC_BASE_URL switch, .env change, DB write,
  source deletion or deployment performed. Owner may push/deploy the prepared
  backend with USE_R2_MEDIA absent/False while public checks continue; this keeps
  live Cloudinary delivery. Finish public check and fresh source delta BEFORE
  explicit media activation. Frontend has no R2 code change required here.
  Supersedes pending media-domain/Cloudflare activation notes below.

## R2 DNS Delegation Saved; Cloudflare Activation Pending - 2026-12-06

- Owner explicitly approved after plain-language explanation and action-time
  confirmation: change Namespace nameservers and attach media.flexdrive.ge to R2.
  Namespace UI Save succeeded (changes saved), retaining exactly two nameservers:
  kristin.ns.cloudflare.com and norm.ns.cloudflare.com; fields3-5 empty.
  Domain registration and existing website/API/mail hosting remain unchanged.
  Owner still reserves ALL code push and deployment; do not push/deploy.
- Backed up all32 original records from source cPanel plus direct authoritative
  DNS. Imported exact BIND zone into FREE Cloudflare zone with ALL original
  A/CNAME records DNS ONLY. No existing website/API/mail proxy enabled. Direct
  queries to BOTH assigned Cloudflare nameservers compare all29 name/type groups
  (58 checks) identical to source, including exact concatenated DKIM TXT. Public
  DS query returned no DS record; no DNSSEC protection disabled. Backups and
  comparison under ignored local-docs/search/r2-production/ (dns-expected.json,
  namespace-authoritative-backup.json, flexdrive-ge.zone,
  cloudflare-dns-comparison.json). Zone id7f8be154dd3be32be5eb77aa1ec57896.
- Cloudflare UI now explicitly waits for registrar nameserver propagation. R2
  Custom Domain media.flexdrive.ge with minimum TLS1.2 reached Connect, but failed
  with 'The specified zone id is not valid' while zone pending. Modal canceled;
  bucket settings still confirm no custom domain. Do not blindly repeat until
  zone Active. Development public URL remains disabled. No live image cutover.
- Post-save public reads: storefront HTTP200, actual /api/pages/site-settings/
  HTTP200. Public MX remains priority0 mail.flexdrive.ge and mail A136.243.25.146;
  api CNAME and apex A unchanged. Recursive NS still old (propagation pending).
  This is DNS/HTTP evidence, NOT an actual email send/receive test. Do not send
  messages without explicit authorization. No source deletion or DB write.
- Cloudflare onboarding Bot Preference Sync OFF action was auto-review rejected
  as outside DNS scope. Did not bypass: default remains, original hosts DNS-only.
  All shown AI Search/Training/Agents options Allow; do not claim bot flag off.
- Next: wait for Active, connect media domain, verify TLS/CORS and public file
  identity, scope cache rule to media host (extensionless imported keys), fresh
  inventory/delta before owner-controlled code rollout and USE_R2_MEDIA switch.
  Copy remains20389 verified objects. CORS already applied as documented below.
  Supersedes older no-DNS-change/private-copy-only authorization notes below.

## Namespace DNS Access Found; Direct R2 Domain Route Feasible - 2026-12-06

- Owner stopped work for questions, then explicitly resumed READ ONLY Namespace
  inspection to decide quickly whether direct R2 custom-domain setup is feasible.
  Explicitly do not ask owner to contact support if needed data is unavailable.
  Owner still reserves ALL code push/deploy. No DNS/nameserver cutover performed.
- Owner opened namespace.life/clientarea.php (NOT the older namespace.ge UI).
  Native CUA window66568, proper Namespace title established. Existing domain
  details expose NameServers control; existing cPanel Hosting Launch Plan has
  working SSO. Inspected only cPanel Zone Editor for flexdrive.ge.
- Manage Zone displays ALL32 records (1 to32 out of32), including both apex A,
  frontend www CNAME, api backend CNAME, mail A/MX/SPF/DMARC/default DKIM/Brevo
  DKIM/verification, Google verification and other cPanel SRV/TXT/A services.
  Thus complete DNS and nameserver controls ARE accessible; no support required.
  Direct media.flexdrive.ge route can proceed after exact zone backup/import and
  preservation checks, rather than switching to backend redirects. No export,
  record edit/delete, Cloudflare zone creation or NS change in this inspection.
  cPanel browser session is ephemeral; do not persist/reuse cpsess URLs in docs.
- Prior turn successfully saved R2 CORS via Cloudflare UI:5 origins
  https://flexdrive.ge,www.flexdrive.ge,api.flexdrive.ge,localhost:3000,
  localhost:8000; GET/HEAD only, Range header, exposed ETag/Content-Length,
  max-age3600. UI table confirmed saved. Actual signed-GET CORS test not yet run.
  S3 get_bucket_cors remains403 due Object-only token; no broader token created.
- Cloudflare Domains UI confirmed no existing zones. Custom domain form cannot
  proceed without zone; onboarding domain text was entered but NOT submitted.
  R2 public development URL remains disabled. CORS is the only provider change;
  copied20389 files remain complete/private, live site still uses Cloudinary.

## R2 Public Delivery Preparation Awaiting Correct Cloudflare Window - 2026-12-06

- Owner requested the remaining R2 setup, then explicitly reserved ALL code push
  and deployment to themselves. Do not push/deploy. Copy is complete per below.
- Public DNS READ ONLY confirms NS ns1/ns2.namespace.life; media.flexdrive.ge has
  no observed CNAME. Direct R2 custom domain needs same-account Cloudflare zone;
  free partial CNAME/subdomain delegation is not available per current official
  docs. Do not blindly migrate nameservers: public DNS snapshot is NOT a complete
  authoritative zone backup (mail/DKIM/verification records require source export).
- Existing Object Read/Write S3 credentials cannot read bucket CORS:403
  AccessDenied. No provider permission or bucket settings changed. Draft read-only
  GET/HEAD CORS JSON and observed policy result/public DNS snapshot are ignored
  under local-docs/search/r2-production/. These are PREPARED, not applied.
- CUA browser host unavailable, no browser inventory. Native Chrome window titled
  YouTube exists. Automatic approval rejected binding that unrelated window
  because Cloudflare task scope was not established. Do NOT bypass rejection;
  owner was asked asynchronously to foreground Cloudflare R2 tab and reply.
  Read-only metadata inventory may establish correct window after owner acts.
  No native window bound, screenshot/private page inspected, DNS change, public
  origin/CORS configuration, code push/deploy or live cutover performed.

## Production Website Media Copy COMPLETED, Live Cutover Pending - 2026-12-06

- Owner now explicitly authorized all-site Cloudinary→private R2 copying, with
  periodic counts. This supersedes the code-preparation STOP only for COPYING;
  no live cutover, deploy, DNS/CORS/public-access or DB write authorized/performed.
- Fresh primary/TLS/database-enforced READ ONLY production inventory exported:
 20389 distinct source URLs, including all website file fields and CMS text URLs.
  Source cloud dbjebtzcm; target flexdrive-media, unchanged private bucket.
- Durable ignored state: local-docs/search/r2-production/inventory-001.json and
  progress.sqlite3. Preserve/reuse journal; NEVER start a second simultaneous copy.
  Runner local-docs/search/r2-preparation/run_production_r2.py copy --manifest
  local-docs/search/r2-production/inventory-001.json --state
  local-docs/search/r2-production/progress.sqlite3 --workers 32 --max-seconds 300.
  Wrapper runs COPY with
  memory SQLite (no production DB connection), source name explicit in memory;
  R2 secrets loaded from ignored .env. Inventory uses hidden getpass only.
- COMPLETE:20389/20389 files verified,1551794246 bytes (~1.445GiB),0 failed/0
  pending. No copy process remains running. Source and complete R2 GET SHA256/
  size/MIME/metadata verified per object; local journal quick_check passes.
  Fresh inventory-002.json has the SAME digest as001; no added/changed references.
  Receipt: local-docs/search/r2-production/copy-complete.json (no credentials).
  Ref counts: ProductImage20274,Category8,BlogPost56,Component3,ContentItem3,
  VehicleModelImage45. All originals and ready crops copied without conversion.
  Read-only helper:
  venv python local-docs/search/r2-preparation/progress.py. Check existing exec
  sessions before restarting; process lock protects journal. Bounded incomplete
  batch exit is expected; continue same command until all verified.
- Runtime optimization: conditional PUT already prevents overwrite, so omit fresh
  object HEAD; full GET supplies hash, size, MIME, metadata and ETag in one call.
  Recheck still uses HEAD. Source TLS sessions reused per worker. Copy cap32,
  SDK pool64;13 focused copy/resumption/conflict tests pass after optimization.
  No byte conversion or relaxed identity check. Old Cloudinary originals retained.
- NEXT: permanent public origin + delivery verification, final delta before
  cutover, backend push/deploy and explicit USE_R2_MEDIA switch/cache refresh.
  None performed yet. Site still uses Cloudinary. No frontend source changes,
  schema migration, production DB writes, DNS/public access changes or deletion.
  Full R2 delivery remains disabled; existing one-gallery local pilot unchanged.

## Full Website R2 Migration Code Prepared Only - 2026-12-06

- Owner approved CODE PREPARATION ONLY and explicitly requires STOP before bulk
  copying; resume only on next instruction. No bulk copy/inventory of production,
  provider/DNS/CORS/public-bucket/DO setting change, working DB write, ENV change,
  migration, frontend change, push or deploy occurred in this preparation stage.
  Earlier authorized single local gallery pilot remains enabled locally.
- Added opt-in USE_R2_MEDIA default False, immutable R2MediaStorage and pure
  deterministic legacy Cloudinary URL→imported/hash identity. Current FileFields
  retain DB names/crop/AI/background/ordering; no model or schema change. Public
  API renderer covers owned Cloudinary URLs inside nested CMS text/HTML/JSON.
  Other cloud/external URLs and repository static assets remain untouched.
  New uploads use UUID r2/ keys, existing resize/WebP/crop pipeline and reopenable
  originals. Remote deletes stay disabled. Legacy Cloudinary backend can still
  read new r2/ uploads after rollback. Cache namespace distinguishes providers.
- New r2_media command inventory/copy/status/verify-public: database-enforced
  read-only, bounded keyset website inventory (pages/catalog all file fields,
  text/JSON embedded URLs, dormant/draft media; private inquiries excluded).
  Unknown file-owning apps fail for scope review. Copy is dry-run unless --commit;
  durable local SQLite journal binds account/bucket/source and commits each file.
  Parallel max8 workers, bounded runs, skips verified files, retries failed/pending,
  handles quota/destination errors and crash-after-PUT without overwriting.
  Conditional PUT+MD5 and full R2 GET SHA256/size/MIME verification; no conversion.
  Incremental fresh inventory reuses journal. OS process lock releases on crash.
- Public delivery verification has separate resumable, origin-bound SHA checks;
  private copying alone is not cutover readiness. Permanent R2_PUBLIC_BASE_URL
  still needs configuration; temporary/private endpoints rejected. Final fresh
  inventory/delta and editorial upload pause needed at eventual cutover.
-43 focused storage/copy/product-crop/API/inventory/rollback/public-cache tests
  pass on disposable SQLite with external sockets blocked; enabled-setting smoke
  passes offline; migration drift/whitespace clean. Extra old CategoryCacheTests
  fixture fails before assertions: published product missing internal_sku, left
  unchanged (same prior known fixture problem). Existing CKEditor/static warnings.
  docs/R2_MEDIA_MIGRATION.md is the operator handoff/resume/cutover procedure.
  STOP here; next user instruction may authorize production-source copying.

## One Gallery Copied To Private R2 For LOCAL Preview - 2026-12-06

- Owner authorized one-product pilot. Product983/gallery2535 original,3 existing
  cropped WebP sizes and active AI source copied to private flexdrive-media pilot
  keys; all5 downloaded/SHA256 verified. No production/SQLite data change or
  Cloudinary deletion. Selected gallery row exactly matches before snapshot.
- Opt-in development+SQLite-only R2_LOCAL_PILOT_MANIFEST in local ignored .env
  wraps existing storage for only those5 filenames, using24h signed GET URLs.
  All other files/new uploads retain legacy storage; source reads preserve admin
  crop support. boto3 dependency added. Ordinary R2 credentials do not activate.
  Never set pilot flag on DigitalOcean. Production media delivery remains later.
- Five focused storage tests pass. Actual local detail API200 and all3 returned
  image URLs downloaded with exact hashes; unrelated storage remains unchanged.
  Owner must restart local backend then review https://localhost:3000/catalog/
  haeris-filtris-quti-fd-05-0004. No browser/server start/push/deploy/migration.
  docs/R2_MEDIA_PILOT.md records rollback and ignored manifest/evidence location.

## Financing Content Published On PRODUCTION - 2026-12-06

- Owner confirmed BOTH deployments and explicitly requested production migration
  and completion, deferring TikTok. Fresh TLS/primary/database READ ONLY preflight
  verified exact pages0095-only plan. Saved/verified affected CMS/admin-metadata
  backup, then normal Django migrate/post_migrate in guarded atomic transaction
  with5s locks/30s statements. Password hidden stdin/in-memory only.
- Fresh READ ONLY comparison: existing CMS rows preserved except approved payment
  Page SEO and PaymentMethods subtitle; inserted1 Page/Component/Content/type,
  5 content items and migration record. Existing content types/permissions intact.
  No schema/catalog/fitment/financial/provider/secret-file/ENV changes.
- Public /installments and /payment-methods return200,self-canonical,index-follow;
  landing content/logos/steps, payment SEO/link and product price financing notice
  verified in actual SSR HTML on one real product. Public XML sitemap includes
  /installments; footer API and SSR contain new Help link. Cache already fresh.
  Google inclusion/rankings not confirmed; no Search Console request performed.
- No further push/deploy/migration required for financing content. TikTok deferred
  unchanged at owner's request. Ignored backup/result/public verification:
  local-docs/search/crossmotors-comparison-20261206/
  production-financing-20261206T143259Z/. Supersedes pending production0095 notes.

## Financing Information And Product Notice Prepared LOCALLY - 2026-12-06

- Owner requested payment-methods content/SEO, a dedicated financing landing and
  an obvious mobile-friendly product notice, backend then frontend, local review
  before any production rollout. pages0095 data migration adds /installments with
  normal CMS Financing Smart/Inner,4 editable ContentItems (Credo,Dayavi,steps,
  conditions), own neutral SEO/canonical,indexable/sitemap and Help footer link.
  Adds financing section first on payment-methods plus subtitle/SEO/link; original
  card/status/refund sections preserved. Unrelated occupied route fails; rerun
  preserves editorial sections; reverse noop. No schema/checkout/provider change.
- Guarded local SQLite backup then0095-only applied. All existing ContentItem
  rows unchanged; both real CMS payloads/index controls/canonicals and SQLite
  integrity/FKs pass. Current minimum150 GEL INCLUDING delivery matches existing
  commerce policy; no promised rate/term/approval or monthly estimate.
- Paired frontend has Financing Smart/parts Inner and compact FinancingNotice
  inside product price panel when price available. Official existing logos on
  white plates, theme tokens/wrapping/compact320px logos; notice links conditions,
  landing links catalog/payments/returns. No extra background API request, product
  SEO/filter/purchase/financial changes. NuxtLink keeps normal SSR anchors.
-6 focused financing/payment/footer API tests pass; strict app vue-tsc/scoped
  ESLint/drift/whitespace and actual Vue SSR with real local CMS payload pass.
  Existing payment page contract updated and verified for current4 sections.
  Existing CKEditor/staticfiles warnings persist. No browser/server/production
  request, push/deploy. Owner visual/mobile local review next. Future BOTH repos
  and production0095 required after approval; existing cache TTL may apply.
  docs/FINANCING_CONTENT.md records rollout; backups/helpers ignored in local-docs.

## Vehicle Pages And Photos Published On PRODUCTION - 2026-12-06

- Owner deployed both repos and authorized production CMS/photo rollout and index
  activation. Fresh TLS/primary/database READ ONLY preflight verified no pending
  migrations, empty destination metadata and collision-free routes. Resolved real
  production make/model/card IDs; local IDs were never copied. Production Toyota
  also has published Camry/Venza, so final coverage is12 makes/45 models (43 local
  photos; those2 additional models retain placeholders). No period navigation.
- Uploaded43 existing approved WebP bytes to owner-specified Cloudinary with fresh
  IDs, no overwrite/delete; downloaded all43 and verified exact SHA256. Credentials
  only hidden stdin/in-memory, never files/ENV. Affected CMS backup then guarded
  atomic inserts only:46 Pages/46 Components/12 VehicleMakePage/45 VehicleModelPage/
  43 VehicleModelImage; original CMS rows compared unchanged. Catalog/fitments/
  orders/payments and FAQ untouched. Both make/root and model noindex disabled.
- Fresh independent DB READ ONLY verification passes. Public checks verify all57
  new CMS contracts, correct make/model context/canonical/indexing,43 Cloudinary
  photo URLs and all57 entries in public XML sitemap. Subaru make/Forester/Camry
  SSR200,index-follow,self-canonical. Homepage has all12 hydration destinations;
  existing ClientOnly carousel SSR fallback renders first8, not a cache defect.
- Production Subaru URL is /vehicles/86-subaru, model /subaru-forester. No further
  push/deploy/migration required for this data rollout. Google inclusion/rankings
  not confirmed; no Search Console submission performed. No bank/Meta/supplier
  call, source change or secret persistence. Ignored backup/upload/public results:
  local-docs/search/crossmotors-comparison-20261206/
  production-vehicle-publication-20261206T131946Z/. Supersedes pending rollout notes.

## Vehicle Pages And Financing FAQ PRODUCTION Migrations Applied - 2026-12-06

- Owner pushed BOTH repos and explicitly authorized production migrations before
  manual deployment. Fresh TLS/primary/database-enforced READ ONLY preflight
  verified intended DO defaultdb and exact pending pages0090–0094 only.
- Applied all5 with normal Django migration/post_migrate handling in one guarded
  transaction, bounded5s lock/30s statement timeouts. Four new vehicle tables are
  empty; approved Credo FAQ is first. Existing schema/migration records/FAQ text/
  permissions preserved; only4 normal content types and16 model permissions added.
  Fresh independent READ ONLY verification passes; no target migration pending.
- Affected FAQ/schema/admin-metadata backup + result ignored at local-docs/search/
  crossmotors-comparison-20261206/production-vehicle-migrations-20261206T122834Z/.
  Password only hidden stdin/in-memory; no secret file/ENV/command-line credential,
  bank/Meta/supplier request, push or deploy. No vehicle metadata/image import or
  publication/indexing performed. Next owner deploy BACKEND then FRONTEND; then
  prepare/import reviewed production make/model metadata/photos and indexing.
  Supersedes production-schema-pending notes for0090–0094 below.

## Credo Financing FAQ Added First Locally - 2026-12-06

- Owner approved the exact drafted financing/Dayavi FAQ (Credo, checkout method,
  minimum150 GEL including delivery, bank-defined approval/terms) and requested
  first position. New pages0094 data migration inserts faq-credo-financing at0
  in existing faq_questions, preserving prior wording/order. Idempotent; shifts
  existing positions only if needed to free0; conflicting duplicate/slug fails
  for review. Reverse is noop to preserve published editorial content.
- Verified local SQLite backup then applied0094; one question added, all original
  ContentItem values unchanged. Repeated data operation is identical; actual main
  CMS API returns approved Q/A first. Integrity/FKs pass. Ignored backup/result:
  local-docs/search/crossmotors-comparison-20261206/local-credo-faq-*/.
- No frontend/ENV/provider/browser/server/production/push/deploy action. Eventual
  backend rollout must apply0094 too; existing response-cache TTL may apply on
  production. Owner local refresh next.

## Make Page Suffixes Removed From Heading Button And SEO - 2026-12-06

- Owner extended neutral wording to make pages: visible `Make — ავტონაწილები`,
  button `Make — ყველა ნაწილი`, SEO `Make — ავტონაწილები | FlexDrive`. Shared
  make SEO-copy helper serves defaults/fallback. Dedicated neutral description
  avoids old suffixed homepage-card copy; homepage card fields stay unchanged.
- Local preparer corrects exact legacy generated titles and empty/legacy default
  descriptions, preserving custom editorial fields. Backed-up atomic local update
  changed12 make SEO records only (+their updated_at). Fresh read-only backup
  comparison verifies catalog/photos/all other CMS/route/noindex values unchanged;
  all12 actual make API title/description payloads verified. Ignored result at
  local-docs/search/crossmotors-comparison-20261206/local-make-copy-*/.
-31 focused backend/CMS/canonical checks with sockets blocked and7 frontend SSR
  checks pass; whitespace clean. Existing warnings. No schema/migration/browser/
  server/production/push/deploy. Owner local refresh next.

## Model Page Copy Uses Neutral Georgian Template - 2026-12-06

- Owner chose `Make Model — ავტონაწილები`, avoiding model-dependent Georgian
  suffixes. Shared local model-page preparer now generates this visible/Page name
  and SEO title (+ | FlexDrive). Description uses `ავტონაწილები Make Model მოდელისთვის`.
  Re-runs correct only exact prior generated defaults, field by field; custom
  editorial text stays unchanged. No URL/schema/migration/indexing-policy change.
- Verified SQLite backup then atomic local refresh updated43 Page copy records
  and43 ProductCatalog titles. Full row comparisons preserve all other fields,
  catalog/fitments/photos/other CMS records and route/publication/noindex settings.
  Fresh read-only SQLite copy/integrity/FK checks and actual Jetta/Passat/Forester
  CMS API title/SEO checks pass. Ignored backup/result under local-docs/search/
  crossmotors-comparison-20261206/local-model-copy-*/. No production write/deploy.
-30 focused memory-SQLite backend/CMS/canonical checks with sockets blocked pass,
  including exact-default refresh and custom-copy preservation. Existing warnings
  persist. No browser/server/provider/push/deploy. Owner local refresh next.

## Existing Homepage Brands Now Share Subaru Model Flow Locally - 2026-12-06

- Owner expanded the same make → compact model cards → all-years catalog flow
  to all other homepage brands. Shared prepare_vehicle_model_pages make_slug
  replaces Subaru-specific setup logic; original Subaru command delegates to it.
  Existing Smart/Inner/catalog/frontend route logic already supports every make;
  no separate filter engine, source UI change, new migration or image sourcing.
- Local-only backup then atomic preparation added11 make landings/35 model CMS
  pages: Volkswagen3, Audi5, Honda3, Toyota3, Ford1, Lexus4, Mitsubishi1, Mazda4,
  BMW5, Mercedes4, Tesla2. With Subaru:12 makes/43 model pages. Only active real
  models with published visible fitments qualify; all new pages remain noindex.
- Actual CMS API checks covered every new make/model canonical/context/breadcrumb
  and complete model membership. Exact original products/fitments/makes/models/
  images/periods/home cards and ALL prior Page/Component/landing values compared
  unchanged, including Subaru editorial settings. SQLite integrity/FKs pass.
  Ignored backup/result: local-docs/search/crossmotors-comparison-20261206/
  local-other-makes-*/. No production write/push/deploy/browser/server.
-29 focused memory-SQLite backend/CMS/canonical checks with sockets blocked pass;
  new checks cover cross-make same model slugs, API isolation, retained photos/SEO,
  idempotence, empty/inactive/unknown makes, collision rollback and production guard.
  Owner local review next. Supersedes Subaru-only scope/fallback notes below;
  production metadata/publication/indexing rollout still deferred.

## Subaru Model Navigation Simplified Locally - 2026-12-06

- Owner replaced period cards with one card/model across all years. Existing
  home Subaru → make inner → compact model cards → existing ProductCatalog at
  dedicated CMS model URLs (/subaru-forester etc). VehicleModelPage links a real
  model to normal Page; CMS metadata, shared catalog APIs/filters and cache reused.
- Exact year remains in catalog. Model page query refinements/pagination/Back keep
  model context; changing/clearing car goes to normal catalog. Own canonical and
  breadcrumbs; faceted queries noindex, base publication/indexing gates/sitemap.
- Removed period navigation/setup/admin and range-filter additions. Existing
  applied0092 schema/model/rows/photos retained dormant, never deleted. Optional
  one/model image admin remains. Other makes and all fitments/products untouched.
- Guarded local pages0093 applied after verified SQLite backup; prepared8 Subaru
  pages for local preview, all noindex. Exact products/fitments/photos/period row
  hashes unchanged;8 API payloads and SQLite integrity/FKs checked. Ignored backup
  local-docs/search/crossmotors-comparison-20261206/local-model-pages-*/.
-27 backend memory-SQLite checks with external sockets blocked,45 frontend SSR/
  catalog-router checks, strict app vue-tsc/scoped ESLint/drift/whitespace pass.
  Existing CKEditor/staticfiles warnings. No browser/server/full-suite/production
  action/push/deploy. Owner visual review next; eventual BOTH repos +0090–0093 and
  reviewed production CMS content required. docs/VEHICLE_MAKE_PAGES.md authoritative;
  supersedes period navigation notes below. Google inclusion not claimed.

## Subaru Period Coverage Corrected From Published PRODUCTION Inventory - 2026-12-06

- Owner required production published Subaru inventory as authority, local-only
  fixes, no other makes. Fresh TLS/database-enforced READ ONLY primary snapshot:
  1230 distinct public products/1234 active visible fitments/8 models. Verified
  7 Forester2008–2012 products. No production writes/schema/indexing action.
- Reviewed Subaru navigation periods now cover every production fitment year;
  Forester2008–12/2013–15/2016–18/2019–21/2022–24/2025–27; other7 models split from
  their actual ranges. These are navigation buckets, NOT a global chassis/market
  taxonomy; overlapping fitments remain authoritative and unchanged.
- Subaru-only coverage guard adds inventory-based gap/new-model cards if later
  published years lack an editorial period. Stable string IDs supported by frontend.
  Local-only prepare_subaru_periods now requires verified public production JSON,
  reconciles only Subaru periods, preserves retired rows/photos and is idempotent.
- Backed up local SQLite;28 active Subaru periods prepared, zero production-year
  coverage gaps. Local27 visible (Outback2026 has2 production fitments but no local
  counterpart). No product copying/fake counts. Other makes' period rows and ALL
  original local fitment values compared unchanged. Existing noindex retained.
-30 focused memory-SQLite checks with sockets blocked and strict app vue-tsc pass;
  prior43 frontend period checks remain baseline. No new migration/browser/server/
  full-suite/push/deploy. Public snapshot/backup/report ignored in local-docs/search/
  crossmotors-comparison-20261206/production-reviewed-local-subaru-20261205T220354Z/.
  docs/VEHICLE_MAKE_PAGES.md records full range list and scope.

## Compact Model Period Cards And Range Filtering Prepared Locally - 2026-12-06

- Owner chose compact horizontal model+period reference and explicitly allowed
  careful backend/range changes. New VehicleModelPeriod references real models,
  optional per-period photo, start/end/open interval/order/reference; overlapping
  active periods rejected (model-row lock on save plus inline formset validation).
  No automatically inferred generations or rewritten product fitments.
- Existing catalog adds year_from/year_to with make/model required, overlap on
  the SAME fitment, exact-year/range conflict and invalid interval guards. Existing
  universal behavior remains. Frontend preserves ranges through search/category/
  price/sort/pagination/Back and clears them on explicit vehicle/exact-year change.
  Period labels/hint do not claim every part fits the entire interval.
- Guarded local-only SQLite pages0092 applied after backup;23 initial Subaru
  navigation groups prepared, no photos fetched/generated/uploaded. First3 card
  counts match actual local catalog API; all original fitment values hash-identical.
  Subaru /vehicles/143-subaru remains noindex. Ignored backup/result under
  local-docs/search/crossmotors-comparison-20261206/local-periods-20261205T214731Z/.
-43 frontend SSR/router and28 focused backend/CMS/canonical checks pass; scoped
  ESLint/strict app vue-tsc/drift/whitespace clean. Old CatalogAPITests46 fixtures
  fail before assertions (published product without internal_sku); one reproduced
  with HEAD modules, unchanged. No full-suite/browser/PG concurrency claim.
- No production writes/indexing/provider requests/server/push/deploy. Eventual
  rollout needs pages0090/0091/0092 and reviewed production content. Individual
  model/period indexable pages remain later; cards currently use filtered catalog.
  Owner local visual review next. docs/VEHICLE_MAKE_PAGES.md supersedes old design.

## Vehicle Make Frontend And Optional Model Photos Prepared - 2026-12-06

- Owner approved frontend stage after backend-only stop and explicitly requested
  placeholders/admin uploads without photo sourcing or generation. Paired frontend
  now has VehicleMakeInner/model cards, single-year catalog links and existing
  brand-card link adoption; other brands keep their existing catalog paths.
- Small backend extension: VehicleModelImage, one optional editorial photo per
  VehicleModel, admin inline/standalone, contained960x640 WebP upload and payload
  image_url/cache invalidation. No supplier or fitment/filter behavior change.
- Guarded backed-up local SQLite pages0091-only migration applied. Local Subaru
  /vehicles/143-subaru enabled for review; landing+parent noindex stay true.
  Actual local view200,8 models, no photos uploaded; old brand card rows unchanged.
  Backup/result ignored under local-docs/search/crossmotors-comparison-20261206/
  local-vehicle-front-20261205T212424Z/. No production publication/indexing/write.
-23 backend memory-SQLite checks with sockets blocked and6 frontend SSR/navigation
  checks pass; scoped ESLint, strict app vue-tsc, drift/whitespace pass. Existing
  warnings/old privacy test failure noted below remain. No browser/server/full
  build/push/deploy. Model/year SEO pages remain a future stage; current cards
  use the existing filtered catalog. docs/VEHICLE_MAKE_PAGES.md records upload path.

## Vehicle Make Pages Backend Stage One Prepared Locally - 2026-12-06

- Owner authorized backend first, local only, then STOP before frontend. New
  VehicleMakePage attaches an existing homepage brand ContentItem to the real
  VehicleMake and CMS route; models/explicit years/counts derive from active,
  published-product fitments. No duplicated catalog/generation guesses/range
  filter changes. Existing getCurrentContent single view maps to VehicleMakeInner;
  additive vehicle_page metadata leaves existing frontend links untouched.
- Draft/noindex defaults, publication/ownership/availability checks before cache,
  own canonical/SEO and gated sitemap entries. Existing TTL/helper with separate
  pages:vehicles group; editorial/catalog signals and bulk supplier completion
  invalidate data and cached card links. No new ENV/service/job.
- Guarded workspace SQLite preflight/backed-up local pages0089 then0090 applied;
  local-only idempotent command prepared Subaru draft at /vehicles/143-subaru,
  8 models/1231 distinct local products. Original brand card rows unchanged,
  product count unchanged; no pending local migrations. Ignored backup/result:
  local-docs/search/crossmotors-comparison-20261206/
  local-vehicle-backup-20261205T211002Z/. No production writes or indexing.
-21 focused memory-SQLite checks pass with external sockets blocked; drift clean.
  18 additional pages checks pass; one existing privacy fixture expects5 vs7,
  reproduced with HEAD application modules and left untouched. Existing CKEditor/
  staticfiles warnings. No browser/full-suite/live PostgreSQL claim.
- FRONTEND NOT STARTED. Owner must explicitly request next stage. Before eventual
  backend rollout apply pages0090; it seeds/publishes no production page. Keep
  drafts/noindex until frontend VehicleMakeInner and further flows are ready.
  No push/deploy/Google/provider/server action. docs/VEHICLE_MAKE_PAGES.md has contract.

## Bank-Only Unfinished Checkout Contact Corrected - 2026-12-05

- Owner reported missing contact for expired FD-04-0612 Buy Now checkout. Exact
  production attempt READ ONLY inspection verified original submitted buyer has
  phone/first/last/personal number, but no CheckoutProgress observations. Previous
  report read only observation snapshots; it omitted existing payment evidence.
- Selected private details now include bounded allowlisted buyer fields from the
  SAME intact unpaid BOG snapshot, validating identity/reservation owner/source.
  Deleted accounts/corrupt evidence/completed reservations cannot restore PII.
  Existing contact ordering/cleared-field dating and collapsed personal-number
  details remain; no public/list-row values or profile/provider substitutions.
- Trusted completion markers outside the report window still suppress successful
  cases before grouping/counts/pagination. Fresh attempts after fixed cutoffs and
  other owners stay distinct. No snapshot copy/backfill or financial/order change.
-60 focused backend checks in memory SQLite with external sockets/HTTP blocked
  and32 existing frontend SSR/collector checks pass; fresh migration drift and
  whitespace clean. Real target helper verified via fresh TLS/database READ ONLY:
  owner/hash match, all4 fields present, only booleans output, no PII artifact.
- Deploy BACKEND only then refresh; this existing saved case will show contact.
  No migration/new ENV/job/frontend change, production/working DB write, provider
  request, purchase, browser, push or deploy. docs/BUSINESS_CHECKOUT_FORM_DIAGNOSTICS.md
  records the fix and privacy/completion boundaries. Earlier Credo work preserved.

## Credo Purchase At Signed Order And Durable Delivery Prepared - 2026-12-05

- Owner ultimately chose Purchase at trusted signature + actual order creation,
  overriding the briefly selected and older bank5-only marketing rule. Separate
  marketing helper allows trusted12/signed or5/funded, complete attempt/reservation
  links, real/no-review mode and valid order state. API purchase_eligible uses it;
  existing frontend already obeys the flag. Cash/statement/receipt rules unchanged.
- Credo persists one existing OutboundTask atomically with its order/queue marker,
  sends after commit and retains original event ID, order-created time, total and
  consented identifiers on bounded retries. Callback/outbox failures cannot undo
  checkout. Existing reconcile_payments retries only Credo tasks, max10/20-second
  between-send budget; dry-run sends nothing, disabled CAPI preserves attempts.
  Stale processing work recovers after >=10min. No new schedule; automatic retry
  requires the existing combined job to run. Eligibility/consent rechecked on send.
- Exact owner-provided production order inspected via TLS/database-enforced READ
  ONLY: signed/created Dec2, funded/queue marker Dec5, consent true but no saved
  fbp/fbc. This proves delayed queue timing, NOT Meta receipt or ad attribution.
  No historical event replay, production write, real bank/Meta call or purchase.
-169 backend memory-SQLite checks with external sockets/HTTP blocked and60
  existing frontend checks pass; migration drift/whitespace clean. Existing
  CKEditor/staticfiles warnings. No live PG concurrency/browser/Meta ingestion
  claim. Deploy BACKEND only, no migration/new ENV/frontend/job. Details and live
  follow-up in docs/META_MARKETING_EVENTS.md. Existing queue markers preserved.

## Eight Category Introductions Published Directly - 2026-12-05

- Owner approved the eight reviewed Georgian category introductions and direct
  database publication without code deployment. Updated only seo_description on
  the exact eight active populated categories; all other Category values stayed
  identical. Locked backup and fresh READ ONLY verification are in ignored
  local-docs/search/gsc-20261205/production-category-copy-20261205T124519Z/.
- All eight public category URLs independently return200 and contain the exact
  approved copy in visible body HTML and meta description. No product, price,
  stock, name, slug, schema, migration, push or deploy change. Existing supplier
  category imports preserve these descriptions. Old empty-category-copy audit
  finding is now resolved; Google reprocessing/ranking changes are not confirmed.

## Customer Information PRODUCTION Indexing Migration Applied - 2026-12-05

- Owner pushed backend and explicitly authorized production pages0089 before
  deployment. TLS/primary/database-enforced READ ONLY preflight verified the
  intended database, pages0088 applied and an exact pages0089-only forward plan.
- Applied the existing data migration atomically with bounded lock/statement
  timeouts and a write guard allowing only SEO updates for the three Pages
  and its normal migration record. Fresh independent READ ONLY verification:
  delivery/payment-methods/returns have seo_noindex=False and slashless canonical;
  privacy-policy/terms retain seo_noindex=True. All other Page values, schema,
  existing migration records, content types and permissions are preserved.
- Verified affected-row backup/result: ignored local-docs/search/gsc-20261205/
  production-pages0089-20261205T122736Z/. Password only hidden stdin/in-memory;
  no credential file/ENV/command-line secret, provider request, push or deploy.
  Owner backend deployment remains next; cached public metadata may take its
  existing TTL to refresh. Google recrawling/index inclusion is not yet confirmed.

## Missing LOCAL Schema Migrations Applied - 2026-12-03

- Owner reported local cart/wishlist/catalog HTTP500. Guarded READ ONLY inspection
  verified development and exact workspace db.sqlite3, reproduced Product ORM
  OperationalError for missing crossmotors_safety_reserve_disabled. Exact pending
  forward plan: business0005/0006/0007/0008 and catalog0033 only.
- Saved and quick-check verified consistent SQLite backup in ignored
  tmp/business-panel-20261125/local-schema-20261203/before.sqlite3. Applied those
  five existing migrations with normal Django migrate/post_migrate handling.
- Fresh connection verifies zero pending migrations, full Product/CartItem/
  WishlistItem/CheckoutProgress ORM reads, quick_check and foreign_key_check OK,
  FK enforcement ON. Hash comparison of every original table/column's row values
  (except the five added migration records) is unchanged, including existing
  content types/permissions. No fake data/backfill or product override enabled.
- Network blocked for inspection/migration. No production DB/ENV/provider request,
  server restart, source/model change, new migration, push/deploy. This fixes local
  schema; HTTP/browser rendering after reload was not independently verified.
  Hero logos are unrelated/frontend-only. Supersedes local-pending notes for
  these five migrations; existing production migration status stays unchanged.

## Wingo Five Customer Stages And Credo Tracking Prepared - 2026-12-03

- Owner keeps all five existing labels. Wingo 1 preserves new; 2/3 maps to
  confirmed; 5 to processing; 6/7 to shipped; 9 to delivered. Booking alone
  leaves a new order new. Older/manual advanced statuses never rewind.
- Tracking now uses existing has_credo_fulfillment_authorization for Credo:
  trusted bank12/5 and complete order/attempt/reservation linkage without review,
  pending/paid allowed before statement cash. Paid alone cannot bypass this.
  Restocked/cancelled/returning orders stay blocked; other unpaid methods remain
  blocked. Webhook authentication/current API verification/leases/stale/final
  guards, finances and stock behavior preserved. No new shipment on status reads.
- 286 isolated memory-SQLite checks with socket HTTP blocked: 284 pass, two
  unrelated errors reproduce with unchanged HEAD tracking code (old checkout
  fixture missing required personal number; business XLSX cell expectation).
  Both offers and sources through actual local Credo signature plus Wingo webhook,
  all stages before cash, bank5 continuation/replay, guards and public status
  covered. 73 frontend checks, scoped ESLint, strict app vue-tsc, migration drift
  and whitespace pass. Existing CKEditor/staticfiles warnings; no full-suite or
  live PostgreSQL/browser claim.
- Deploy BOTH repos, backend first; frontend only updates two stage descriptions.
  No migration/ENV/job/backfill, working/production DB or provider request,
  purchase, push or deploy. Existing stuck new orders advance on next successful
  webhook or existing admin status refresh; customer must refresh their page.
  docs/WINGO_TRACKING.md records mapping, rollout and verification limits.

## Accountant Credo Waybill Details Prepared - 2026-12-02

- Owner needs buyer and product details before Credo statement-confirmed cash.
  Existing real/order-linked financing rows now carry saved order buyer names,
  type-appropriate IDs, address/phone and all saved product names/display SKUs,
  quantities/unit prices/line totals plus delivery/order totals. No live catalog
  or profile substitution. HTML uses existing responsive order cards; cash status
  and needs-review remain explicit. No order-less/test application inclusion.
- XLSX adds კრედოს შეკვეთები with numeric items/amounts, text IDs/phone/address,
  order totals once. მყიდველები also includes financing orders, deduplicated when
  in the main cash ledger too; sheet metadata uses own count. SKU search selects
  orders but waybill details retain full contents, explicitly labeled. Existing
  main cash totals/filters/settlement/permissions/no-store remain unchanged.
-82 focused finance/accountant HTML/export/access/Wingo checks pass in isolated
  memory SQLite with Requests HTTP blocked, plus migration drift/whitespace.
  Actual trusted signature (before bank5/cash), cart/BuyNow, both offers, historical
  values, company/individual, multi-item/filter/numeric/text/XSS/read-only/dedup
  covered. Old marketing test asserts once-only event, not count of all callbacks.
  Existing CKEditor/staticfiles warnings only. No browser/live PG/full-suite claim.
- BACKEND deploy only; no new migration/ENV/job/frontend change. No working/prod
  DB write, provider request, actual purchase, push or deploy. This prepares data
  for the accountant; it does not issue a waybill or confirm cash. Details in
  docs/CHECKOUT_BUYER_WAYBILL.md. Specific screenshot order was not accessed.

## Checkout Report Unfinished Only - 2026-12-02

- Owner explicitly overrides earlier recovered-success display: Started purchases
  now excludes BOTH paid and paid_later BEFORE grouping/counts/pagination. Product
  groups containing only successes disappear; unfinished contact/error/steps stay.
  Frontend removes success filters/count/copy and also hides successful cases/
  products defensively in older mixed API responses. Legacy success-only filters
  return empty. Trusted completion hooks/PII erasure/tombstones remain unchanged;
  this hides cases, never deletes actual orders/payment/completion history.
- Refresh report after trusted completion to see removal. Deploy BOTH repos,
  backend first; no migration/ENV/job. No working/production DB/provider/server/
  browser/push/deploy action. Supersedes recovered-success visibility instructions
  below; docs/BUSINESS_CHECKOUT_FORM_DIAGNOSTICS.md records final behavior.

## Checkout Contact And Error Report Simplified - 2026-12-02

- Owner wants phone/name and exact error first, without repeated autosave rows.
  Selected private cases add revalidated contact/last_issue/saved_updates. Latest
  nonempty contact per field stays accessible if later cleared, explicitly dated
  and marked earlier; actual snapshots/clearing remain intact. No cross-source/
  owner merging, new persistence/backfill or product-list PII. Prior screenshot's
  production case was not accessed; never claim its missing contact recovered.
- UI shows phone (entered text, numeric-only tel link), names and latest exact
  field/reason first; meaningful history/other fields/error snapshots behind closed
  details. Autosaves excluded BEFORE40-step cap; latest issue independent of cap,
  with newer bank failure taking priority. Open label no longer claims presence.
  Sorting/grouping/outcome codes unchanged. Shared collector pre-unmount flush
  added while form state exists; existing best-effort/consent/owner guards remain.
- Clean-success exclusion and recovered-success PII erasure preserved; contact
  also server-redacted and defensively hidden for success.71 backend checks in
  memory SQLite with Requests HTTP blocked,106 frontend checks (real vee form +
  collector departure/route/error and Vue SSR), scoped ESLint/strict app vue-tsc,
  migration drift/whitespace pass. Existing CKEditor/staticfiles warnings only.
- Deploy BOTH repos backend first. No new migration/ENV/job, working/production
  DB/provider/purchase/server/browser/push/deploy action. No live PG concurrency/
  full-suite/full-build claim. docs/BUSINESS_CHECKOUT_FORM_DIAGNOSTICS.md updated.

## Checkout Latest Activity And Fast Shipping Pause Prepared - 2026-12-02

- Owner requested newest checkout activity first and a manual fast-delivery pause.
  Business Started purchases now sorts product groups and cases by last recorded
  activity BEFORE pagination, respecting outcome filters and deterministic ties.
  Added last_activity_at; UI emphasizes it, retains start and ascending timeline,
  formats 24-hour Tbilisi times with seconds. Period still selects start dates.
- WINGO_FAST_CHECKOUT_ENABLED=False in settings (no ENV/date/automatic expiry).
  Standard quote exposes fast as natively disabled with Georgian temporary-pause
  reason; both checkouts use it. New fast quotes and stale signed fast quote
  validation fail with delivery_service_paused before new financial preparation.
  Restored fast drafts reset only for explicit pause to freshly quoted standard;
  transient tariff/network failures retain the existing conservative behavior.
- Previously prepared/submitted payments, frozen order values/completion/courier
  bookings stay unchanged. Re-enable only on owner request via True + backend
  deploy. Deploy BOTH repos backend first; no migration/new ENV/job. No working/
  production DB, provider HTTP, actual purchase, server/browser, push or deploy.
-96 backend checks in isolated memory SQLite with Requests HTTP blocked and109
  frontend checks pass; scoped ESLint/strict app vue-tsc and whitespace pass.
  Existing CKEditor/staticfiles warnings only. Not full-suite/live PG/browser.
  docs/CHECKOUT_ORDERING_AND_FAST_DELIVERY_PAUSE.md records scope and rollout.

## Checkout Support PRODUCTION Migrations Applied - 2026-12-02

- Owner pushed backend code, supplied production access and explicitly requested
  migrations. Fresh TLS/DB-enforced READ ONLY preflight verified intended DO
  defaultdb, business0005 and exact pending plan business0006/0007/0008 only.
- Applied all3 in one PostgreSQL transaction with5s lock/30s statement timeouts,
  normal Django migration metadata. Locked affected-row/schema/metadata backup
  verified in ignored tmp/business-panel-20261125/
  checkout-support-production-90d8978102/. Fresh independent READ ONLY verification
  confirms exact columns/defaults, expected FK/NOT NULL constraints and indexes,
  all28 historical observation rows/every original value, existing global schema/
  indexes/constraints and content types/permissions preserved. No history backfill.
- Password only hidden input/in-memory settings; no credential file/ENV/command
  line. No provider HTTP, checkout/order creation, production ENV, push/deploy by
  agent. Owner instructed to deploy already-pushed BACKEND immediately, then
  FRONTEND. New nonnull columns lack persistent DB defaults: old backend can miss
  optional checkout-support writes until updated. No new ENV/job. Supersedes
  production-migrations-pending notes below for business0006/0007/0008.

## Checkout Support Success Retention Corrected - 2026-12-02

- Owner clarified clean successes must disappear from support report, while an
  error-then-success remains with reasons/times but NO entered-data copies. Both
  cases erase support form_snapshot/owner FK; order/bank snapshots remain intact.
  Unfinished/abandoned/error cases keep their captured values as requested below.
- Trusted post-commit BOG order/capture and Credo signed/completed + actual order
  hooks, plus accepted COD creation, close support history. No browser success
  claim; unsigned approval/pending/review/rollback cannot clear it. Generic
  successful-completion copy does not claim COD/Credo cash receipt. Existing BOG
  report also redacts success data independently; frontend defensively hides it.
- Internal context tombstones + source locks prevent late snapshot restoration;
  client contents must match authoritative basket. HMAC journey groups changed
  price/quantity versions. Fixed replay cutoffs preserve later new purchases.
  Support-store callback failures log a fixed non-PII code and cannot roll back
  payment/order; later trusted saves retry (outages can delay physical erasure).
-67 backend checks on memory SQLite with Requests HTTP blocked and98 frontend
  checks pass; actual lifecycle hooks/callbacks/SSR, cleanup/replay/rollback, both
  sources and Credo/COD covered. Scoped ESLint/strict app vue-tsc, migration drift,
  whitespace and isolated forward/reverse migrations pass. No browser/live PG
  concurrency/full-suite claim. Existing CKEditor/staticfiles warnings only.
- Deploy BOTH repos backend first, apply prepared business0006/0007 if pending
  AND new0008 BEFORE new backend starts. No new ENV/job. No working/production
  DB migration, provider request, actual purchase, push/deploy. Final behavior:
  docs/BUSINESS_CHECKOUT_FORM_DIAGNOSTICS.md. Supersedes unconditional success
  display/retention in the prior capture note; consent independence remains.

## Checkout Entered Fields And Assistance Capture Prepared - 2026-12-02

- Owner explicitly requested all existing checkout fields before submit/on errors,
  actual plain phone display, no new customer copy/checkbox, and collection even
  when analytics/cookie consent is absent. Supersedes earlier diagnostics-only /
  no-PII / consent-required plan below. Operational marker bypasses only checkout
  support collection's analytics gate; actual preference/other analytics unchanged.
- Both sources observe bounded form snapshots, coalesce autosaves and flush on
  blur/hidden/pagehide/disposal; error/submit capture immutable moment values.
  Same private Started purchases shows latest data plus error-moment details.
  Empty/invalid values retained, oversized text flagged, unknown diagnostics stay
  unknown. Host/internal/staff/CSRF/owner/permission guards retained; no public
  data echo/list-row exposure/logging/third-party tracking. New request-owner FK
  cascades authenticated captured rows on account deletion. Guest data stays guest.
-55 focused backend memory-SQLite checks with Requests HTTP blocked and96 frontend
  checks pass, including actual reactive collector/callbacks/SSR. Scoped ESLint /
  strict app vue-tsc, drift/whitespace and isolated forward/reverse migrations pass.
  Existing CKEditor/staticfiles warnings; no full-suite/browser/device claim.
- Deploy BOTH repos backend first. Apply business0006 if pending AND new0007 before
  new backend starts. No new ENV/job. No working/production migration, provider
  request, real checkout, push/deploy. Capture remains best-effort on network/page
  termination; docs/BUSINESS_CHECKOUT_FORM_DIAGNOSTICS.md records final behavior.

## Checkout Form Error Details Prepared - 2026-12-02

- Owner requested concrete future form errors in existing Business / Carts /
  Started purchases. Both checkout paths now report allowlisted field/reason
  codes, browser-validation versus server-response origin, selected payment
  method and bounded HTTP error status when available. Timeline renders Georgian
  specifics; old/missing details remain explicitly unknown. Browser observations
  are not independent server/bank evidence or proof of why a customer stopped.
- No entered values/raw messages/response bodies/PII collected. Nested strict
  validation rejects unknown fields/codes/keys, duplicate/oversized lists and
  wrong stages; stored JSON revalidated for output. Changed field/reason/origin/
  method survives dedup. Consent/host/internal/staff/CSRF/owner/private report
  guards and payment flow remain. Optional telemetry failures cannot block/pay.
-46 focused backend checks pass in memory SQLite with external Requests HTTP
  forbidden;89 frontend checks include actual schema/callbacks/collector/SSR.
  Scoped ESLint/strict app vue-tsc, drift/whitespace pass; isolated forward/reverse
  migration preserves historical fields and verifies empty diagnostic defaults.
  Existing CKEditor/staticfiles warnings; no full-suite/browser/device claim.
- Deploy BOTH repos, backend first; apply new business0006 BEFORE new backend
  starts. No new ENV/job. No working/production migration, provider request,
  actual checkout, push or deploy. docs/BUSINESS_CHECKOUT_FORM_DIAGNOSTICS.md has
  rollout/coverage limits. Existing BOG-only bank aggregation is unchanged.

## Credo Minimum Financed Total Prepared - 2026-12-01

- Owner confirmed both Credo installment/Dayavi require final total >=150 GEL,
  including delivery. Shared server policy guards authoritative frozen checkout
  totals in both atomic preparations; below-minimum requests roll back attempts
  and stock holds before any bank request. Bank client also rejects <150 before
  HTTP, including old never-submitted preparations. Existing submitted/signed
  application readback/order/settlement paths are not retroactively restricted.
- Availability adds minimum_amount="150.00". Paired frontend uses integer tetri,
  quoted final totals and conservative150 fallback. Both choices remain visible
  with compact disabled minimum copy; one shortfall hint. A fresh valid quote
  below150 resets selected financing to default card with explanation; temporary
  quote reloads preserve selection. Submit guards both checkout paths as well.
- Existing font sizes/layout/CSS remain; new hint uses text-xs/18px and existing
  checkout-copy mobile12px/18px rule. Native disabled radios/theme tokens retained.
 178 backend and71 frontend checks pass, scoped ESLint/strict app vue-tsc pass.
  Tests cover149.99/150/above, shipping inclusion, forged totals, both offers,
  sources and guest/account owners, rollback/retry, actual Vue SSR and watchers.
- No browser/server/full build, working/production DB/ENV, provider HTTP, migration,
  push/deploy. Deploy BOTH repos, preferably backend first; no new ENV/job/schema.
  Existing unrelated supplier/admin work preserved.

## Product Admin Save After Supplier Sync Fixed - 2026-12-01

- Owner reported `catalog_unique_generic_product_fitment` when saving the stock
  checkbox. Production READ ONLY inspection finds FD-04-0328's current fitment
  valid. Both supplier import paths previously deleted/recreated even unchanged
  fitments, invalidating IDs in open admin forms; stale-row regression reproduces
  blocked Save. Imports now retain unchanged fitment IDs/timestamps and still
  replace changed/remove missing supplier fitments; manual preservation remains.
- Admin rejects removed initial rows with a clear Georgian reopen-page message;
  never restores stale rows or skips genuine new-duplicate validation. Actual
  checkbox saves with existing fitments across unchanged syncs pass.105 focused
  admin/fitment/sync/report/stock checks pass in isolated memory SQLite; external
  HTTP forbidden. Existing CKEditor/staticfiles warnings only.
- No production writes, product toggle, working DB/schema/migration, provider
  HTTP, push or deploy. Owner backend push/deploy required; reopening the product
  page is the immediate workaround for a stale form. No frontend deploy needed.

## Cross Motors Stock Switch PRODUCTION Migration Applied - 2026-11-30

- Owner explicitly authorized production catalog0033 before their backend push/
  deploy. TLS/DB-enforced READ ONLY preflight verified intended DO defaultdb,
  catalog0032 and absence of the new field; exact forward plan only catalog0033.
  Applied atomically with5s lock/30s statement timeouts and normal Django metadata.
- Verified affected-data backup at ignored tmp/business-panel-20261125/
  stock-override-production-689079b078/. Locked before/after comparison preserves
  all2214 product rows, original schema/indexes/constraints/content types/permissions;
  only the new boolean/default-false field and migration record were added.
  PostgreSQL18's added NOT NULL constraint was explicitly accounted for.
- Fresh independent READ ONLY verification confirms migration/exact boolean
  schema/default false and zero enabled overrides. No product was opted out of
  the minus-five rule. Password only hidden input/in-memory connection settings,
  never file/ENV/command line; no bank/supplier HTTP, deployment or push by agent.
  Ready for owner BACKEND push/deploy; no frontend/ENV/job change required.
  Supersedes production-migration-pending notes for catalog0033 below.

## Per-Product Cross Motors Minus-Five Switch Prepared - 2026-11-30

- Owner approved a simple manually controlled admin checkbox, no automatic TTL.
  New Product.crossmotors_safety_reserve_disabled defaults false at app/DB level;
  only Cross Motors products can waive the5-unit external reserve. Inventory
  checkbox and list filter reuse existing admin permissions/CSRF/change history.
  Non-Cross/add forms read-only. Flag affects all buyers; no fake stock/owned lots.
- One shared quantity helper/SQL predicate covers public availability/filtering,
  search/recommendation ordering, admin and supplier reports. Existing active
  checkout reservations, supplier sale holds, own-first inventory, price/review/
  status gates and financial rules remain. Both import paths preserve the flag.
  Admin refreshes authoritative supplier stock under the product lock and keeps
  a newer flag if this form did not edit it. Public responses expose no control.
- Reset AFTER order confirmation. Existing BOG verified-paid handling remains
  idempotent after reset; resetting before a Credo signature keeps its existing
  stock-review guard rather than forcing fulfillment. UI help explains the timing.
-13 focused checks and279 broader catalog/import/admin/search/inventory/payment
  checks pass in isolated memory SQLite (one existing PostgreSQL concurrency skip).
  Isolated forward/reverse migration probe preserves existing product values and
  indexes/triggers, defaults all flags false; drift/whitespace clean. Existing
  CKEditor/staticfiles warnings; no live browser/PostgreSQL concurrency claim.
- New catalog0033 adds only one boolean in place, following existing flag migration
  pattern. Apply before new backend starts; backend deploy only, no frontend/ENV/
  job change. NO working/local/production migration, actual product toggle,
  supplier/bank HTTP, push or deploy. Earlier category/checkout notes preserved.
  docs/CROSSMOTORS_STOCK_RESERVE_OVERRIDE.md records operation and rollout.

## Exterior Moldings Moved To Visual Parts In Production - 2026-11-30

- Owner requested misplaced moldings moved from Body Parts8 to Visual Parts9.
  Fresh READ ONLY inspection reviewed117 Published products:
  door/fender/rocker/hood/trunk moldings, including typo მოლდნგი and2 exterior
  molding end caps. Moved exactly the reviewed117 IDs; supports/brackets/liners
  and other accessories untouched. Only category_id changed; full locked-row
  comparison preserves SKUs/prices/stock/status/timestamps and every other field.
- Fresh separate READ ONLY verification confirms all117 assignments/original
  SKUs, no reviewed molding matches remain in8, and category identities unchanged.
  Affected-row backup/result in ignored tmp/business-panel-20261125/
  molding-category-production-25b57fc7aa/. No code/schema/migration/deployment/local
  DB/provider action. Category-count cache retains existing TTL.

## Fender Panels Moved To Visual Parts In Production - 2026-11-30

- Owner requested fenders from Body Parts8 moved to Visual Parts9. Fresh READ
  ONLY preflight identified actual კრილო panels (including front/rear, aluminum,
  coupe and Wilderness variants); moved133 products (123 Published,10 Archived).
  Liners/padkrilniks, moldings, brackets, supports and other accessories untouched.
  Only category_id changed; full locked-row comparison preserves original SKUs,
  prices/stock/status/timestamps and every other field. Fresh independent READ
  ONLY verification confirms assignments/original SKUs and category identities.
- Affected-row backup/result in ignored tmp/business-panel-20261125/
  fender-category-production-dfbedb39fc/. No code/schema/migration/deployment/local
  DB/provider action. Category-count cache retains existing TTL.

## Single Front Bumper Moved To Visual Parts In Production - 2026-11-30

- Owner requested the one bumper in Body Parts8 moved to Visual Parts9. Fresh
  READ ONLY preflight found exactly one Published წინა ბამპერი; moved product2201.
  Only category_id changed; full locked-row comparison preserves all other
  fields including SKU/prices/stock/status/timestamps. Bumper supports/brackets,
  protectors and other accessories untouched. Fresh independent READ ONLY
  verification confirms destination/category identities and original SKU.
- Affected-row backup/result in ignored tmp/business-panel-20261125/
  bumper-category-production-9241e1215d/. No code/schema/migration/deployment/local
  DB/provider action. Category-count cache retains existing TTL.

## Door Panels Moved To Visual Parts In Production - 2026-11-30

- Owner requested doors moved from Body Parts8 to Visual Parts9. Fresh READ ONLY
  preflight found8 Published front/rear LH/RH door panels; moved exactly IDs1124,
  1125,1126,1127,1128,1129,1308,1309. Only category_id changed; full locked-row
  verification preserves prices/stock/SKUs/status/timestamps/all other fields.
  Door moldings and other accessories unchanged. Fresh separate READ ONLY
  verification confirms assignments and original SKUs, categories unchanged.
- Affected-row backup/result in ignored tmp/business-panel-20261125/
  door-category-production-d4115f9923/. No code/schema/migration/deployment/local
  DB/provider action. Category-count cache retains existing TTL.

## Hood Panels Moved To Visual Parts In Production - 2026-11-30

- Owner explicitly requested moving hoods from Body Parts to Visual Parts.
  Verified existing active categories8/9 and actual hood-panel names, then moved
  74 products (71 Published,3 Archived) from8 to9. Hood hinges, locks, rods,
  moldings and other accessories stayed unchanged, as did hoods already in9 and
  Draft inbox products. Only category_id changed; full locked-row comparison
  confirms original SKUs, prices, stock, status, timestamps and other fields kept.
- Transaction used TLS and bounded lock/statement timeouts; fresh independent
  READ ONLY verification confirms all74 destination assignments/original SKUs,
  no actual hood panels remain in8, categories unchanged. Affected-row backup and
  result in ignored tmp/business-panel-20261125/hood-category-production-9d1d4fbbeb/.
  No code/schema/migration/deployment/local DB/provider action. Category-count
  cache may retain prior TTL; no production Redis credentials or invalidation.

## Checkout Device PRODUCTION Migration Applied - 2026-11-29

- Owner supplied production connection access and explicitly authorized only
  business0005_checkoutprogress_device_type; owner deployed backend during work.
  TLS/DB-enforced READ ONLY preflight verified intended DO defaultdb, predecessor
  business0004 and exact one-migration forward plan. Applied in one transaction
  with 5s lock/30s statement timeouts and affected-row/schema/metadata backup in
  ignored tmp/business-panel-20261125/checkout-device-production-6a4da82ea2/.
- Fresh independent READ ONLY verification confirms migration and varchar(8)
  nonnull device_type without persistent DB default. Historical observations and
  existing schema/constraints/content types/permissions preserved; historical
  devices unknown. PostgreSQL exposes this column's NOT NULL as a constraint;
  two earlier guarded attempts rolled back fully before final verified commit.
- Password entered via hidden input/in-memory settings only; no secret file,
  ENV binding, command-line credential or provider request. No deployment/push
  by agent. Supersedes production-migration-pending notes for business0005 below.

## Checkout Observation Times And Devices Prepared - 2026-11-29

- Owner requested clear checkout start times and device type in existing Started
  purchases. Frontend labels first recorded action, preserves last recorded step,
  and uses 24-hour Asia/Tbilisi times with seconds. Observation time is not exact
  click/exit time or proof of the reason for stopping. Existing outcomes unchanged.
- New business0005 adds coarse CheckoutProgress.device_type, default unknown for
  historical rows. Bounded request User-Agent classification only; raw UA/IP/model
  and new browser payload are not stored. Phone/tablet/computer/unknown; laptop
  versus desktop cannot be reliably separated. Cases expose distinct observed
  types and each browser step's type, never infer device for bank-only records.
  Existing consent/staff/internal/CSRF/owner/report guards remain. Same-slot repeat
  dedup includes category; multiple categories do not split an existing case.
-15 backend checks in isolated memory SQLite with external Requests HTTP blocked,
  32 frontend checks including actual Vue SSR, scoped ESLint, strict app vue-tsc,
  migration drift and whitespace pass. No browser/full build/working DB/ENV/
  provider request/migration apply/push/deploy. Deploy BOTH repos; apply
  business0005 before new backend starts. No new ENV/job. See
  docs/BUSINESS_CHECKOUT_TIMES_AND_DEVICES.md.

## Credo Documented No Data And Bounded Monitoring Prepared - 2026-11-29

- Owner approved strict documented JSON404/no data handling and30min automatic
  monitoring window from created_at. Reviewed official docs in open Chrome:
  GET/widget/api.php documents HTTP404 {status:404,message:"no data",data:null};
 30min recommendation is NOT bank cancellation/link expiry. Bank TTL/restart
  rules remain owner question for tomorrow. Browser read-only, no API calls.
- New credo_monitoring helper derives quiet waiting/pause from existing fields:
  submitted only, no bank/last-observed status, bank_checked/signature/funding,
  order or review. Strictly parsed no-data marker only; HTML404/bad/missing JSON,
  prior bank statuses, ambiguous creates/review retain failure alerts. No schema.
- Cron/browser/local watcher exclude paused cases. Local owner GET stays pure;
  public payload adds not_found stage/automatic_check_paused. Manual true POST
  can read after pause with same CSRF/owner/flags/cooldown/lease. Valid status
  resumes; late12 still creates one order, no repeat bank create. Existing legacy
  http_error must get one freshly classified response before any pause.
- UI stops timers/focus/reload automatic refresh when paused; link/manual button
  remain with explicit instruction to refresh after later completion. AFTER PAUSE
  late signature detection requires manual refresh. No auto-cancel/stock release/
  new-checkout permission/loan/link expiry inferred. Admin labels pause accurately.
-129 backend tests (81 client/refresh/status/submission/reconcile +48 no-data,
  combined cron, BOG and operations) and43 frontend checks pass. No working DB,
  ENV/job changes, bank requests, new application, migration, push/deploy. Deploy
  BOTH repos and refresh page. docs/PAYMENT_RECONCILIATION.md records exact scope.
- Scoped frontend ESLint, strict app vue-tsc and both whitespace checks pass.

## Credo DigitalOcean Production Diagnosis - 2026-11-29

- Production frontend/backend are DO; Vercel is staging. Owner authorized
  read-only runtime logs, existing admin and nonsecret status URL inspection.
  Backend source ce6d709/autodeploy Off. App-level CREDO_STATUS_URL matches
  https://ganvadeba.credo.ge/widget/api.php. No production setting saved.
- Existing app id3: start201 at09:58:21 UTC, refresh503 next second, cached200
  later. Submitted, no trusted bank_checked_at/order, last_issue=credo_http_error.
  That establishes non200 bank HTTP, NOT exact upstream code, normal draft,
  missing application or precise origin of browser504. Available log buffer
  search did not expose504/timeout. No new loan/signature/provider request made.
- Added private central reconciliation log: internal application ID, fixed issue,
  bounded upstream HTTP code and elapsed_ms; no URL/hash/response/PII. Requires
  backend deploy for next existing status read, no migration/ENV/new application.
  Existing prepared quiet-monitoring UI needs frontend deploy. No push/deploy.
-79 focused backend tests pass in isolated memory SQLite, including exact HTTP
  code diagnostics/redaction and no order/new-loan creation on failed reads.

## First Successful Add Creates Cart; Admin Defaults To Products - 2026-11-29

- Owner explicitly approved the previously deferred cart lifecycle change.
  resolve_cart now reads by default; missing carts return normal zero/items[]
  payload with id:null and no new cart cookie/DB row. Existing empty carts retain
  real IDs. Only validated add-item calls create=True, inside the same transaction
  as item insertion/guest merge; failed validation/stock/write leaves no new cart.
- Login guest/account merge, stock caps and one-time claim remain. Empty guest
  carts alone cannot create account carts. Empty price confirmation, item changes,
  delivery quote and COD/BOG/Credo starts do not create carts. Real starts require
  an existing cart. Credo rejects foreign idempotency replays before cart lookup.
- Admin defaults With products; explicit contents=all/empty/nonempty, native
  counts, search/other filters, permissions and empty detail access retained.
  Frontend nullable ID, queued same-tab mutations establish the first guest cookie
  before next add; reset invalidates old queued actions/late load results.
-95 focused backend checks in isolated memory SQLite and64 frontend checks pass;
  scoped ESLint/strict app vue-tsc/whitespace pass. Additional business report
  class has4 existing date-period failures (Nov25 cutoff vs current Nov29 fixture
  rows), unchanged; direct storage/dedup/access cases pass. Not a full-suite pass;
  PostgreSQL concurrency/browser not verified. Existing CKEditor/static warnings.
- No existing working/production cart deletion, cleanup command, retention/cron,
  migration/ENV/provider event/server/browser/full build/commit/push/deploy. BOTH
  deployments required, no new migration/ENV. docs/ADMIN_CART_CONTENTS.md updated.
  Earlier Credo quiet-monitoring, button width and Tbilisi changes preserved.

## Credo Quiet Monitoring And Interactive Status Timeouts Prepared - 2026-11-29

- Owner approved quiet automatic checks, stable prolonged-delay copy and automatic
  return/signature flow. Frontend polls visible active applications every30s;
  transient failures back off30/60/120s. Focus cannot bypass failure backoff;
  explicit manual refresh remains. Hidden tabs do not issue new polling requests.
- Saved application/link stay usable. Short failures have no notice; >=3 failures
  spanning >=2min show one stable Georgian confirmation-delay message. A cached200
  with unchanged checked_at NEVER clears failures/notice; newer bank checked_at
  or settled/review state clears it. Route change resets; late replies ignored.
- Browser refresh alone caps existing validated Requests connect/read timeouts at
  2s/5s (never raises smaller settings). Create/cron defaults, flags, ownership,
  CSRF, shared30s DB lease/cooldown and financial/order rules unchanged. These are
  network phase limits, NOT a hard total deadline or a proven fix for all504s.
  Safe backend failure logs contain internal app ID/issue code/duration only.
-78 backend checks in isolated memory SQLite and40 frontend checks pass, plus
  scoped ESLint/strict app vue-tsc/whitespace. Runner initially missed Django's
  sys.argv test flag and hit shared throttling; corrected test baseline passes.
  Existing CKEditor/staticfiles warnings. No browser/server/full build, working
  DB/ENV/provider request, migration/cron edit/commit/push/deploy. Deploy BOTH repos;
  no new ENV/migration/job. Production504 origin remains unverified without logs.
  Existing button-width/Tbilisi edits preserved; cart redesign still deferred.

## Credo Manual Refresh Button Width Fixed - 2026-11-29

- Frontend Credo status page keeps its refresh label in flow at opacity0 while
  an absolute centered spinner overlays it; loading no longer widens the button
  or causes wrapping. Native disabled/aria-busy and manual-only loading retained.
-34 existing Credo tests, idle/loading actual page+BaseButton SSR, scoped ESLint,
  strict app vue-tsc and whitespace pass. No browser/server/provider/DB/ENV/deploy.
  Frontend deploy only. Owner deferred cart-creation/cleanup redesign; no cart
  behavior or data changed. Backend source remains unchanged for this UI fix.

## Checkout Region Tbilisi First Prepared - 2026-11-29

- Owner requested Tbilisi first in the delivery-region dropdown. Frontend shared
  useCheckoutForm sorts only mapped display options by exact name თბილისი; other
  order/IDs, selection, localities and tariffs stay intact in both checkout flows.
- Actual computed output/input preservation checked;23 existing checkout/draft
  tests, scoped ESLint, strict app vue-tsc pass. Frontend deploy only; no browser,
  server, backend behavior/DB/ENV/provider action or deploy. Credo edits preserved.

## Credo Initial Status Error Fixed In Frontend - 2026-11-29

- Owner reported a transient504/error-only screen before the bank continuation
  link appeared. Paired frontend now first loads the existing owner-bound local
  GET; a normal new application with a bank link makes NO bank refresh until
  continuation click or explicit manual refresh. No pre-click polling/focus POST.
- Native new-tab click/middle-click enables existing8s visible-tab monitoring;
  a token-only sessionStorage hint resumes it after reload. Return focus refreshes,
  shared backend30s lease/cooldown and trusted signature/order rules remain.
  Uncertain submissions without a link still monitor for recovery; never recreate.
- Transient refresh failures preserve saved state/link with neutral retry notice;
  access errors clear the link and stop automatic retries. Settled states stop
  polling/clear the hint. Late route/unmount responses remain ignored.
-34 focused frontend tests, including actual rendered-link clicks, scoped ESLint,
  strict app vue-tsc and whitespace checks pass. No browser/server/full build,
  working DB/ENV/provider request, migration, commit/push/deploy. FRONTEND deploy
  only. Actual upstream504 cause remains unverified; this removes the unnecessary
  initial bank dependency and error-only presentation, not the infrastructure fault.

## Page Visitors And Sources Prepared - 2026-11-27

- Owner requested page visitors/source details in the EXISTING Google / Website
  analytics / Pages and devices tab. Added blogs/articles/catalog categories,
  20-row remote pagination and title/path search; >500 matches asks to narrow.
  Search discovers paths then reads full metrics, avoiding title-split users.
- Selected public path shows period users/sessions/views/active time, daily rows
  and first50 session sources with total count. Independent Facebook aggregate
  deduplicates across its subdomains; never sum unique users across sources/days.
  Source is session acquisition, not proof of the landing page/post or full reading.
- Existing private pages GET/session/no-store/host guards retained; scoped caches,
  stale/missing states and abort/late-response protection. No visitor identity.
- Live read-only GA4 check for Nov23-26 confirms Subaru search result20 users,
  28 views/22 sessions; Facebook18 users/26 views/20 sessions. No event sent.
  Scoped backend/frontend tests, ESLint and strict app vue-tsc verified. No browser,
  dev server/full build, migration/working DB/ENV/provider write/push/deploy.
- Deploy BOTH repositories; no new credentials or migration. Details are in
  paired backend docs/BUSINESS_PAGE_ANALYTICS.md. Existing unrelated work preserved.

## Homepage Financing Title Accents Prepared - 2026-11-26

- Owner will edit the homepage Hero title in admin. Frontend HeroSection now
  highlights plain-text თანხის გაყოფით/თანხის გაყოფა and განვადებით/განვადება
  automatically with existing theme-aware text-accent-primary; no HTML markup
  needed. Escaped Vue interpolation preserves CMS text and the single H1.
- Only0–768px: hero-copy padding-top4px and H1 line-height24px. Existing769+
  typography/spacing, hero imagery, CTA and CMS content remain unchanged.
-7 actual Vue SSR rendering cases, generated Tailwind/scoped CSS checks at
  0/375/767/768/769px, theme-token contrast checks, scoped ESLint, strict app
  vue-tsc and whitespace pass. No new tracked tests/browser/full build/server,
  CMS/DB/ENV/provider/commit/push/deploy action. Frontend deployment only.

## Credo Refresh And Existing Shared Payment Cron Prepared - 2026-11-26

- Owner rejected a separate paid worker/new cron and explicitly requested code.
  New owner-bound POST /api/commerce/payments/credo/<uuid>/refresh/ uses existing
  CSRF middleware, status flag, shared DB30s cooldown/lease and trusted bank GET.
  Original GET remains purely local/read-only. UUID alone cannot access; scoped
  guest cookie/account accepted. Final/review/signed browser states skip HTTP.
  Errors cannot become denial; no create retry, funding/cash shortcut or PII leak.
- Frontend status composable now calls protected POST every8s while visible;
  server throttles real bank reads to>=30s across tabs and cron. Hidden tabs stop
  requests and refresh on return. Manual-only button loading from prior fix stays;
  new automatic updates do not change button loading/width. Existing success flow.
- New reconcile_payments command for EXISTING bog-payment-reconciliation job:
  bounded120s Credo batch first, then unchanged BOG command/default600s budget.
  Credo30s retry is shared with browser, avoiding an extra15m cooldown after close.
  Each provider still runs if other fails; aggregate nonzero retains job alerts.
  Disabled Credo skips safely; dry-run invokes both child dry-runs with no HTTP.
  Raise existing job's12m timeout to15m when changing its command (both budgets
  plus startup/in-flight requests); keep existing15m schedule/component/size.
-105 backend regression and47 frontend checks, scoped ESLint/strict app vue-tsc
  pass; migration drift clean. No new migration/ENV/DB/provider operation, browser,
  push/deploy or DO edit. Owner must deploy BOTH repos before job command change.
  No paid worker/new job created. Canonical plan/PAYMENT_RECONCILIATION.md have
  exact combined command. Public flags still user-owned/disabled until setup.

## Credo And Georgian Company Name PRODUCTION Migrations Applied - 2026-11-26

- Owner explicitly supplied production DB access and authorized required migrations.
  Clarified sequence: migrate production first, then owner pushes/deploys backend.
  Fresh TLS/DB-enforced REPEATABLE READ READ ONLY preflight verified intended DO
  defaultdb, commerce0046/pages0087 present, all3 targets/new Credo tables absent.
  Exact forward plan ONLY commerce0047_credo_application,0048_credo_statement_
  settlement and pages0088_georgian_legal_company_name; no other/backward migration.
- Applied all3 in one PostgreSQL transaction,5s lock/30s statement timeouts, normal
  Django metadata/post_migrate. Backed up affected CMS rows/schema/metadata in
  ignored tmp/business-panel-20261125/credo-production-7ca6a44477/ before changes.
  This is an affected-data backup, not a full production database dump.
- Independent fresh READ ONLY verification: exact current model columns on both
  new EMPTY Credo tables; expected financial constraints; original table columns/
  constraints unchanged; exactly2 literal company-name replacements, all other
  CMS fields/timestamps preserved. Exactly3 migration records,2 content types and
  8 standard permissions added; no permission assignments/order/stock/payment or
  provider action. Original metadata rows preserved. Safe result.json saved.
- Password only hidden input/in-memory, never file/ENV/command-line/evidence.
  First read-only preflight ended without writes before the successful apply run.
  No bank HTTP, production ENV, server restart, commit/push/deploy by agent.
  Production DB is ready for owner backend deploy; cron/public flags still later
  stages. Owner explicitly declined further signature testing; do not reimpose it
  as a rollout approval gate. Signed-path live coverage remains unverified.
  Supersedes earlier production-migrations-pending notes for these3 migrations.

## Credo LOCAL Pilot Activated By Owner - 2026-11-26

- Owner accepted the checked candidate create URL and explicitly requested final
  local activation without waiting for bank URL reply. Updated ONLY ignored local
  .env Credo config: both request flags ON, TEST_MODE ON, explicit order/status/
  redirect URLs and3600s LOCAL stock hold. Exact credentials and every unrelated
  ENV binding preserved byte-for-byte. No authenticated create/status call made.
- Fresh process with HTTP forbidden verifies development/exact workspace SQLite,
  both migrations, zero applications, configured client and API availability TRUE
  for both offers.20 config/local-pilot tests pass in isolated memory DB with
  request flags explicitly overridden OFF for test baseline. No source/schema/
  working-business-data/production/deploy change. Existing backend must restart
  and browser refresh for current checkout to read new availability.
- Hidden local watch_credo_local_tests process launched with30s interval/4h bound;
  PID32704, started2026-11-26T12:37:18.9378621Z, expected end~20:37 Tbilisi. Startup
  log verified, no applications => no HTTP. Reusable ignored PowerShell launcher
  tmp/business-panel-20261125/start_credo_local_watcher.ps1 prevents duplicate PID
  reuse by comparing typed UTC StartTime, metadata/logs in credo-local-activation-
  20261126 subdir. After expiry/reboot it must be restarted for another test.
- Agent created NO loan/order. User performs next real checkout/signature in bank
  coordinated test. No shipment; bank cancels, then audited local closure command
  handles stock. Full valid signed POST remains unverified until that user test.
  This supersedes earlier flags-OFF/job-not-running/local-URL-wait notes.

## Credo Candidate Create URL Checked Without Credentials - 2026-11-26

- Owner explicitly requested a benign URL check while bank reply was pending.
  HEAD/credentialless GET https://ganvadeba.credo.ge/widget_api/order.php return
  HTTP400 JSON {status:400,data:[],errors:{code:INVALID_PARAMETERS,message:BAD_REQUEST}}.
  One nonexistent same-directory comparison path returns HTTP404 HTML. This is
  strong evidence the documented order.php handler exists at that full URL, but
  a valid authenticated create POST remains untested. No Shop ID/key/signature/
  order/customer data or POST sent; no application/order created or flags enabled.
- Candidate can be proposed for the owner-coordinated first live test; do not
  call authenticated create until that stage. ENV still unchanged/flags OFF.
  Bank reports no post-signature return URL feature; prepared new-tab local-status
  return flow applies. Earlier notes saying no provider HTTP precede this probe.

## Credo Customer Confirmation Wording Corrected - 2026-11-26

- Owner rejected exposing merchant settlement wait to customers. Frontend shared
  public presentation now says "განვადება გაფორმებულია" for Credo pending AND paid;
  success confirms order received/preparing delivery and agreed bank schedule.
  Initial active orders only receive preparation copy; other lifecycle text stays.
  Card/cancellation/refund labels preserved. Internal payment_status/accounting,
  bank status and test configuration unchanged. Supersedes public pending-label
  wording in the previous pilot note. Bank URL/return reply still awaited.
-46 existing frontend checkout checks plus scoped ESLint/strict app vue-tsc verify
  the presentation change. No backend/DB/ENV/provider/server/browser/deploy action.

## Credo Local Pilot Closure And Return Flow Prepared - 2026-11-26

- Owner requested local pilot preparation/activation, no agent-created bank loan.
  Public create docs still show only /widget_api/order.php with servers:[]. Owner
  asked bank for full POST URL and return/success URL configuration; awaiting reply.
  BOTH local flags therefore still OFF/test mode ON; secret/.env unchanged.
- Frontend status page keeps local tab open and offers explicit secure new-tab
  bank link with clear instructions. Returning focus refreshes; trusted12/5 with
  valid order UUID automatically opens success. Pending Credo still says awaiting
  settlement, never paid. No undocumented return param or automatic bank return.
- New watch_credo_local_tests command: exact workspace SQLite/development/DEBUG/
  test mode only, test cases only,30s default/4h bounded, existing status GET lease.
  No application means no HTTP. Prepared, NOT running; no provider request made.
- New close_cancelled_credo_test command/service: local only, staff permissions,
  explicit no-dispatch confirmation/reference and fresh trusted bank7 after12.
  Dry run default; commit atomically restores stock once/cancels order/payment,
  audits and invalidates stale lease. No shipment/return/financial/funding evidence
  allowed. Production signed conflicts/return blocks unchanged. Never cancels bank.
-87 backend regression +12 final local-pilot and46 frontend checks pass; scoped
  ESLint/strict app vue-tsc passed main UI change. No new migration, working DB
  mutation, bank/Wingo/tracking event, browser/server/job, production ENV or deploy.
  Canonical plan records exact next setup/commands; activate after bank URL reply.

## Shared OG Image Prepared In Frontend - 2026-11-26

- Owner selected the generated modern champagne-silver car with headlight,
  mirror and grille. Paired frontend bundles the approved raster as
  public/images/social/flexdrive-og-modern-v1.jpg (1200x630 JPEG,166103 bytes).
- Frontend-only social-image rule: genuine product photos and real BlogInner
  article SEO/cover selection stay dynamic; all other pages use the common
  banner, ignoring old CMS page/category/site and image-ENV preview overrides.
  Missing real photos also use it, without inventing Product schema photos.
- Shared reactive OG/Twitter helper emits absolute URLs, correct banner dimensions/
  type/alt; dynamic photos do not inherit unknown dimensions. Category image
  override removed. Existing titles/canonicals/robots/access/tracking unchanged.
-90 relevant frontend checks, scoped ESLint, strict app vue-tsc and whitespace
  checks pass. Final JPEG visually inspected. No browser/full build/server start,
  backend source/schema/DB/ENV action, crawler refresh, commit/push/deploy.
- Only FRONTEND deployment needed for this task; no new migration/ENV/CMS upload.
  Post-deploy initial HTML/image availability and social-cache refresh remain.
  Frontend docs/SOCIAL_PREVIEW_IMAGE.md records rules and deployment checks.
  Existing unrelated checkout/Credo/HeaderSearch work preserved.

## Credo Local Migrations Applied - 2026-11-25

- User explicitly authorized LOCAL migrations. Fresh preflight verified only
  workspace db.sqlite3, predecessor commerce0046 and exact forward plan ONLY
  commerce0047_credo_application +0048_credo_statement_settlement.
- Consistent SQLite backup verified in ignored tmp/business-panel-20261125/
  credo-local-migration-205fc13202/before.sqlite3. Both migrations applied with
  normal Django metadata/post_migrate handling in one IMMEDIATE transaction.
  Fresh independent READ ONLY verifies exact model columns, new empty tables,
  balance constraint, restored FK enforcement, foreign_key_check/quick_check OK.
- All original table schemas/business rows/existing metadata preserved. Only two
  migration records, two content types and eight model permission rows added;
  no permission assignments, orders, stock, payments or fake finance data changed.
  Fresh read-only ORM joins work; no pending local migrations. Django check has
  only existing CKEditor warning. This supersedes local-pending notes below.
- No bank/provider HTTP, tracking event, production DB/ENV, deployment or commit.
  Both Credo request flags remain OFF/test mode ON. Production migrations remain
  user-owned/pending. Next: owner review and controlled-test access/configuration,
  then agreed production rollout and separately authorized first bank request.

## Credo Checkout And Merchant Operations Prepared - 2026-11-25

- User approved phased implementation of docs/CREDO_INTEGRATION_PLAN.md. Steps1–9
  server preparation includes private CredoApplication/commerce0047 migration,
  strict status policy, widget client, frozen checkout/reservation, single order
  creation and bounded leased status polling with mocked checks. No live start.
  Signature12 is fulfillment readiness; completed5 is separate funding evidence.
  Regressions/conflicts need review; no blind create retry, raw bank PII or secrets.
- Owner chose one Shop ID/both offers, Georgian Credo + Dayavi logos only, and
  one financed total including delivery. Client represents delivery as one named
  basket line; bank acceptance remains for agreed live test. Pricing decision
  RESOLVED: owner explicitly chose merchant absorbs3%, no customer markup
  for either offer. COD is legacy retained code, unused on site;
  current active payment is card only. Provider lacks sandbox; live test/cancel agreed
  generally, but no real bank/API request, production migration or deployment action.
  User explicitly supplied credentials and authorized local protected configuration;
  values stored only in ignored/untracked backend .env through non-echoing input.
  Never repeat values or move them to code/docs/frontend/Git. Other ENV preserved.
- SVGs extracted under artifacts/credo-logos. Frontend public/payments has only
  credo-ge/dayavi. Both choices now connect to gated owner-bound start POSTs and
  /checkout/credo/<uuid>. config/credo.py/settings now map strict independent flags,
  exact credential strings, HTTPS URLs, bounded timeouts and explicit optional TTL.
  New starts OFF/status HTTP OFF/test mode ON. No actual schedule or pilot access
  policy yet; do not enable real starts before restricted test access is prepared.
  Existing BOG/COD selection/handlers preserved. User wants short stage updates
  and a pause for credentials/price decisions; remaining bank details must not
  block independent preparation. Frontend HeaderSearch was already modified;
  preserve that unrelated change.
- Trusted12/5 observations create one pending Credo order with frozen prices/costs
  and fresh stock checks. Bank5 remains funding evidence, separate from cash.
  Shared guards block unresolved same-context Credo/BOG/COD attempts even after
  hold expiry. Account erase clears private snapshot and prevents later revival.
  Owner-bound local GET is no-store; no browser bank calls or private bank info.
- Submission claims once before HTTP; timeout/crash is readback-only, never a
  second POST. A signed HttpOnly scoped30-day cookie preserves application access
  after the short Buy Now session. Foreign UUIDs cannot authorize access. Local
  result URL is replaced before external navigation so Back/reload cannot loop.
- Read-only Credo admin/Order inline exposes safe state and next action under
  its own view permission. Wingo can book valid signed12/pending orders once,
  recipientPaymentDue0; completed5 never offers another outbound parcel. No auto
  booking or merchant-portal dispatch marking. Credo cancellation/return routes
  are blocked until a bank-specific workflow exists; do not reuse BOG refunds.
- Step9 prepares a frozen merchant-paid3% forecast and explicit immutable
  CredoStatementSettlement/commerce0048. Staff with separate add-settlement and
  view-application permissions confirm actual fee/net/date/reference from statement;
  no auto-confirmation from bank5. Gross=fee+net; one atomic/idempotent cash row,
  then order paid. Date-only bank evidence is displayed without a bank clock.
- Accounting/Excel separate expected and actuals; original product/delivery totals
  stay intact. One fee per order reduces the margin column; partial SKU searches
  never allocate full fees. BOG-only export columns remain unchanged. Bank5-real-
  consented Purchase queues once after commit using existing shared event ID;
  browser requires server purchase_eligible. Test/review cases cannot emit. No
  guarantee of external exactly-once delivery. Credo receipt needs actual payment
  and existing owner/receipt proof or its scoped signed checkout cookie.
- IMPORTANT: apply commerce0047 AND new0048 BEFORE starting this backend, even with Credo
  disabled, because shared guards query its table. BOTH now applied locally,
  verified above; production still pending. Local credentials only; no production
  ENV, bank requests, schedule, deploy or commit.
- Broad381 and focused131 backend checks,43 frontend checks, scoped ESLint and
  strict app vue-tsc pass. Earlier broad267/final117 also passed. Additional
  unchanged test_card_payment_flow has29 setup errors from missing internal_sku
  against existing catalog0024 trigger and one SQLite concurrency skip; do not
  claim full suite success. PostgreSQL concurrency remains unverified. Details
  and phased rollout requirements are in docs/CREDO_INTEGRATION_PLAN.md.
-79 focused configuration/start/status/BOG checks pass after ENV mapping, plus
  fresh process exact credential/disabled-flag verification with HTTP forbidden.
  Public docs GETs only: create spec has /widget_api/order.php but servers:[];
  complete create URL remains explicit/blank until confirmed before live testing.
  Status/redirect origins come from public docs; never probe APIs without agreement.
- No browser/full build/native Excel rendering; Artifact runtime unavailable,
  XML numeric/blank/filter checks passed. Local migration now verified; production
  remains pending. Do not enable flags or call bank without the agreed next stage.

## Unified Mobile Search And Catalog Chips Prepared - 2026-11-25

- Frontend-only,0–768px: outside home/catalog listing, one search-styled button
  opens the existing full-height dialog with one editable shared query, existing
  filters and fixed footer submit/clear. Separate detail trigger removed; initial
  query focus, draft retention, existing VIN/submit/route handlers preserved.
- Mobile catalog keeps direct header search/its own filter sheet. Duplicate query
  banner hidden; query and existing filter-group chips remove individually.
  Query removal clears the shared draft while preserving all other filters and
  resets page. Vehicle chip retains original grouped reset. Badge counts filter
  groups plus nondefault sorting; word chip is separate.769+ layouts preserved.
-106 focused header/catalog checks, scoped ESLint and strict app vue-tsc pass.
  Two new removal/Back cases plus updated existing interaction check. No full
  build/browser visual review, backend logic/schema/ENV/provider action or deploy.
  Frontend deployment only; no migration. Supersedes earlier mobile-sheet layout.

## Meta Statistics Read Access Verified - 2026-11-25

- User assigned Analytics Reader to dataset and generated a new reporting token
  with additional ads_management. Old token remained denied after assignment;
  new token has ads_read/read_insights/ads_management and both source-filtered
  stats readers return ready with real November24–25 counts. No event sent.
- Updated only BUSINESS_META_ACCESS_TOKEN in ignored local .env via hidden input;
  CAPI setting preserved byte-for-byte. Fresh configured process also succeeds.
  No credentials in tracked files/helpers/evidence. Production ENV/deployment
  remain user-owned; update reporting key there, not META_CAPI_ACCESS_TOKEN.
- This supersedes the historical stats blocker below. Successful reading is not
  proof of tracking completeness, deduplication or main-host-only coverage.

## Checkout Mobile Typography And Report Date Layout - 2026-11-25

- User requested styling only0–768px inclusive. Both cart/Buy Now checkout hide
  the intro title/teaser/count and buyer-type descriptions. Shared card/summary
  headings use18px/24px; marked helper/terms/choice text and input hints12px/18px.
  Navy action-bar total/label gain high-contrast light-theme colors; dark colors
  and769+ presentation unchanged. Inputs, validation, prices and submit unchanged.
- Seven business date forms share a scoped period-control grid; native dates
  width100%/min-width0, labels stack at480px and below, actions follow, timestamp
  spans the row. Uses existing design-system.css and explicit scope hooks; no JS.
-52 existing checkout/business checks, CSS syntax, scoped ESLint/strict app
  vue-tsc pass. No new tests, full build/browser visual review, backend/DB/ENV/
  migration/provider action/commit/push/deploy. Frontend deployment required.

## Checkout Last Step, Meta Events And Mobile Search Prepared - 2026-11-25

- Completed source work in requested order: last saved checkout step/time is
  highlighted from existing history; no inferred exit reason or new collection.
  New private /business/meta-events API/page/menu separates allowlisted Pixel and
  CAPI counts, status/freshness/daily data, last7 Tbilisi days, entire dataset scope.
  Missing stays unknown; browser/server are not added as deduplicated purchases.
- Initial credential returned HTTP400/code100 Permission denied for Pixel stats;
  reader correctly returned unavailable/null. Later user-generated token with
  ads_management successfully reads both sources; see verified-access note above.
- Mobile search only0–768 inclusive: home remains expanded, catalog retains own
  filters, internal detail/checkout/other pages use query + detail bottom sheet.
  Same instance/state/VIN/filter/submit handlers; no second query/checkout form.
  Drafts survive close/reopen/resize;769+ original inline layouts remain.
-88 focused frontend navigation/auth/SSR/search checks and23 backend checkout/
  Meta/marketing checks pass; scoped ESLint/strict app vue-tsc pass. Real Vue click
  tests cover375/768/769, core boundaries320/768/769/1280, both checkout paths,
  product detail, one navigation and VIN. No full build/browser visual review,
  new tracking/provider events, DB/migration/ENV changes/commit/push/deploy.
- Deploy both repos, no migration. Google devices/new-user views unchanged.
  docs/CHECKOUT_META_MOBILE_SEARCH_2026-11-25.md records scope and verified access.

## Dedicated Payment Problems Page Prepared - 2026-11-25

- User requested direct access to payment failure investigation. New protected
  /business/payments appears as გადახდის პრობლემები under Our shop. Overview
  attention card/fact links point directly there. Login return whitelist/icon/
  route dispatch and Foundation fallback types include the new section.
- Reuses BusinessOperations payment mode and existing private operations API;
  no second payment report or backend endpoint. Payments page retains existing
  status filters, page controls, raw counts, grouped failures and collapsed full
  history/later paid order. Other operational sections appear only in Operations,
  which now has a direct payment-page link instead of the repeated payment list.
- Auth expiry/denial returns to the correct page; ordinary Operations default
  preserved.33 focused route/auth/SSR/payment/organization checks, scoped ESLint
  and strict app vue-tsc pass. No full build/browser/new tracking/DB/API/schema/
  migration/provider action/push/deploy. Frontend deployment required.

## Registered Cart Owner Display Prepared - 2026-11-25

- User explicitly requested whose account owns each registered current cart.
  Private current-contents rows add optional owner_account with account ID,
  saved first/last name and email. Frontend shows name/email under the cart;
  blank name falls back to email, then account ID. Guests remain unknown.
- Only existing dashboard permission/session/no-store report exposes this; no
  phone/address/auth data or inferred guest/order identity. Addition history and
  analytics storage/provider events remain unchanged. User data is prefetched in
  one bounded page query (4 total with accounts, existing guest-only case3), no N+1.
-9 focused backend source/cart/access checks and7 frontend organization/render
  checks pass, including guest privacy and HTML escaping; scoped ESLint/strict
  app vue-tsc pass. Both deployments needed; no migration, production read/write,
  build/browser/commit/push/deploy. Previous payment-layout edits retained.

## Payment Attempt Presentation Simplified - 2026-11-25

- User requested removing repeated payment failure/history text. Operations now
  groups failed sale rows without orders only when the backend supplies complete,
  identical matched checkout-history IDs. Missing/overlapping/limited histories,
  other states and already linked orders remain separate. Grouping is limited to
  the current fetched page; pagination, raw totals and status filters unchanged.
- Shared failure kind/code is shown once with an attempt count. One closed-by-
  default history retains each ID/status/time/amount/delivery and later paid
  order/refund settlement; different failure reasons remain attributable.
- Missing order label now explains that a failed attempt did not create an order.
  A paid sale without an order remains explicitly flagged for review; older or
  other actions use a neutral missing-number label. No person identity inference.
-12 focused operations/payment SSR/composable checks, scoped ESLint and strict app
  vue-tsc pass. Frontend deployment required; no backend behavior/schema/migration,
  financial calculation, payment action, build/browser/commit/push/deploy.

## Business Cart Addition Production Migration Applied - 2026-11-25

- User explicitly supplied production DB access and authorized migration. Fresh
  DB-enforced READ ONLY preflight confirmed business0003 and commerce0046 applied,
  business0004 absent and no business_cartaddition table. Exact forward plan only
  business0004_cart_addition; no other migration or backward step.
- Applied in one PostgreSQL transaction with 5s lock / 30s statement timeouts and
  normal Django migrate metadata handling. Fresh independent REPEATABLE READ READ
  ONLY connection verifies migration, exact columns, unique event key, positive
  quantity, cart/product foreign keys and context index. No event backfill, cart
  cleanup, order/payment/provider changes or deployment performed.
- Password entered through a non-echoing prompt, never persisted in helper or
  evidence. Guarded helper/safe result ignored in tmp/business-panel-20261125/.
  This supersedes production-migration-pending notes below. Schema verification
  does not prove frontend deployment, new event receipt or browser rendering.

## Business Cart Addition Local Migration Applied - 2026-11-25

- User explicitly authorized local migration. Verified configured target is only
  workspace db.sqlite3; exact plan only business0004_cart_addition forward.
  Backup saved in ignored tmp/business-panel-20261125 before applying.
- Applied successfully. Fresh read-only SQLite connections confirm migration,
  new empty business_cartaddition table/columns and unchanged original data.
  Only expected migration record, CartAddition content type and four standard
  Django permission rows added; existing metadata rows unchanged. No analytics
  events, production migration, push or deployment. User owns both deploys and
  production migration. This supersedes the earlier local-migration-pending note.

## Business Panel Source Reorganization Prepared - 2026-11-25

- Completed the approved ordered 20-step plan in docs/BUSINESS_PANEL_REORGANIZATION_PLAN.md.
  Separate shop/Google/Meta/diagnostics navigation; old routes and all financial,
  payment failure/attempt, checkout and VIN-demand details retained. Overview has
  six linked source-labelled metrics and at most three factual attention links.
- New private fixed-host GA4 audience report requests new/returning users directly,
  daily counts and first-user source; no subtraction or summing unique users.
  Meta objective/current status is optional metadata; failure retains existing
  spend/results. Attribution/currency/timezone and low-sample limits remain explicit.
- New business0004_cart_addition stores consented successful production cart
  additions with observation-ID dedup, public product snapshot and keyed context;
  no PII/raw guest token/VIN. Storage failure does not block shopping. Current
  contents, additions, product interest and existing checkout diagnostics differ.
  Exact bounded later-order evidence only; unknown is not lost revenue.
- 49 focused backend checks pass; broader148 passed143 with5 pre-existing
  setup/hardcoded-workbook-sheet failures documented in the plan. Frontend business
  checks, scoped ESLint/strict app vue-tsc and migration drift checks pass.
- No full build/browser/live events/local or production migration/ENV/provider
  changes/cleanup/commit/push/deploy. User owns both deployments and business0004
  migration (depends0003). Historic cart additions cannot be reconstructed.

## Admin Cart Contents Filter Prepared - 2026-11-24

- User requested meaningful cart visibility/nonempty filtering. Existing cart
  admin now filters All/With products/Empty alongside active; shows current
  product names/public FD codes/quantities, product+unit counts and account or
  explicit unknown guest. Default All remains; guest token kept in detail/search.
- At most5 preview products per cart, remaining-count cart link, batched user/item
  reads, escaped text, existing detail/permissions retained. Current contents,
  not addition history/unique buyers/online users/abandonment or purchases.
-5 new cart-admin +8 existing navigation/timezone checks pass in isolated memory
  SQLite; no per-row queries. Existing CKEditor/staticfiles warnings. No browser,
  frontend/migration/ENV/prod/cleanup/push/deploy. Backend deploy user-owned.
  Existing cleanup_carts command found; production schedule not established.
  docs/ADMIN_CART_CONTENTS.md records scope and validation.

## Facebook Public Access Increased; Missing Email Diagnosis Prepared - 2026-11-23

- User authorized Meta fixes. Published app1321658899670696 initially had email
  and public_profile Ready for testing. Increased both existing permissions;
  user completed password reauthentication. Both persist as Ready to publish.
  App stays published; no unpublish/re-publish, new scopes or credentials.
- Friend now reaches site missing-email error instead of Meta Feature unavailable.
  User confirms email exists and sharing was allowed. Exact token grant/Meta
  omission cause NOT established; do not claim friend declined or lacks email.
- Paired source adds missing-email-only read of /me/permissions, allowlisted enum
  diagnostic/no PII/token/raw payload; Georgian distinction for granted-but-absent
  email vs missing grant/check failure. Explicit user retry only missing grants,
  auth_type=rerequest/same scopes, signed retry context/no automatic prompt loop.
  No account/fake email/verification bypass on failure; no migration/new ENV.
- Source NOT deployed; BOTH repo push/deploy user-owned, then fresh friend attempt
  needed for exact diagnosis. Live DO backend/front healthy, managed Postgres and
  Valkey both DO; no production DB/ENV/provider data mutation. Data Use Checkup
  due2027-01-22 remains incomplete; no terms/policy attestation submitted. User
  confirms no national-security disclosure; internal policies still unknown.
- docs/FACEBOOK_LOGIN_EMAIL_2026-11-23.md contains evidence, scope and next check.

## Admin Tbilisi Time And Aggregate Device Statistics - 2026-11-20

- User requested Tbilisi admin times, plain payment failure explanations and
  mobile/desktop visits and purchases. No bank message authorized; none sent.
- New request-scoped AdminTimezoneMiddleware applies Asia/Tbilisi only under
  /manager-fd/ (including accountant), restores prior zone; visible admin header
  says UTC+04:00. Global TIME_ZONE=UTC/USE_TZ, stored timestamps and API clocks stay.
- New private business/devices report uses existing read-only GA4 reader, fixed
  property/host, existing period/session/no-store/cache rules. Bounded aggregate
  sessions/ecommercePurchases grouped mobile/desktop/tablet/unknown; no raw source
  labels, per-order inference, new tracking, cookies, model, migration or ENV.
  Paired frontend Users card gives separate counts/shares and coverage warnings.
- Actual GA4 Nov1-20 read:97sessions,84mobile/11desktop/2tablet; one desktop-category
  purchase, not an identified order. No financial completeness claim. Successful
  zero vs unavailable/stale/thresholded data remain distinct, zero-total share dash.
-8 admin/timezone/navigation +25device/page/analytics backend +16frontend checks,
  scoped ESLint/strict app vue-tsc pass. No full build/browser/push/deploy. Both
  deploys required, no migration. docs/ADMIN_TIMEZONE_AND_DEVICE_REPORT.md details.

## Payment Times Corroborated With Bank Callback UTC - 2026-11-20

- User questioned rejection cause and early-morning admin times. Fresh production
  READ ONLY confirms starts09:15:51/09:18:05/10:09:30 Tbilisi; rejection updates
  09:17:02/09:19:20/10:10:42. Bank signed callback request times agree within1sec.
  Success7 starts10:15:43, bank success callback/order2 creation/capture10:19:43.
  Admin uses hardcoded Django TIME_ZONE UTC (no activation override); business
  dates explicitly Asia/Tbilisi.06:15/06:19 UTC correspond10:15/10:19 Tbilisi;
  payment Created at is initiation, not completed purchase. No timezone edit.
- Official https://api.bog.ge/docs/payments/response-codes confirms108
  Authentication Declined, separate109 Technical Issue. Stored payment detail
  code_description repeats generic reason; no additional3DS/ACS/authentication
  fields found. Exact issuer/OTP/app/merchant subcause still NOT established.
  Local BOG credentials absent, so no fresh authenticated bank API read attempted.
- Prepared bank-support-request.txt with three bank order IDs/times in ignored
  personal-number-20261120 QA dir, no customer/card/password data. Not sent.
  No production write/provider action/source fix/deploy; only evidence/docs.

## Business Payment Reasons And Attempt History Prepared - 2026-11-20

- User requested visible failure explanations/checkout behavior and fast-service
  audit. Private Operations adds saved allowlisted bank reason, snapshot delivery
  type/product+delivery amounts, chronological attempt expansion and later paid
  order. Failed historical rows/counts remain unchanged, not unique/lost buyers.
- Conservative existing owner hash + exact source cart/Buy Now ID + identical
  product/quantity/unit-price/currency within24h. One bounded400-candidate SELECT,
  max12 entries, explicit limits. No PII/raw error/provider payload/identity digest
  in response, new collection/click tracking/persisted correlation. Unknown old
  snapshots stay unknown; refunds retain their current settlement label.
- New report verified against real production using DB-enforced READ ONLY and
  SELECT-only wrapper:4 SELECTs link failed4/5/6 to paid7/order2; old1 stays alone.
  Existing three bank108 Authentication Declined failures do not prove a fast
  delivery defect or that changing delivery fixed authentication. Selector edits
  do not set failed; bank callback does. Fast success/price confirmation test passes.
-39 backend +10 frontend render/composable tests, scoped ESLint, strict app
  vue-tsc, migration drift/whitespace pass. Existing CKEditor/staticfiles warnings.
  No browser/full build/prod write/bank request/reconciliation/push/deploy. No new
  migration/ENV. BOTH repos need deploy; user owns it. Details and matching limits
  docs/BUSINESS_PAYMENT_ATTEMPTS.md; redacted evidence in existing ignored QA dir.

## Failed Payment Attempts Diagnosed Read Only - 2026-11-20

- User asked about Operations failed payments. READ ONLY production snapshot:
  sales4/5/6 each79 GEL, verified saved bank callback rejected/code108/reason
  Authentication Declined; no order/capture, reservations released. Same entered
  phone and checkout owner fingerprint across4/5/6 and later successful sale7.
  This links checkout context, not independently verified person identity.
- Same FD-04-0383 item1x60 throughout. Failed attempts used fast delivery19;
  successful sale7 used standard9, total69, bank completed/code100 at10:19 Tbilisi
  and existing order2. Delivery price difference is not proof it caused rejection.
  Exact OTP/3DS/issuer subreason not established by generic authentication decline.
- Attention count4 includes old Oct19 sale1/279 GEL/reject_reason expiration.
  Panel's generic warning hides bank reason and is current snapshot, not a unique
  failed-buyer count. No source/DB/provider mutation/reconciliation/event replay.
  Redacted evidence/helper ignored under personal-number-20261120 QA directory;
  no names/phone/email/card/token/password in saved diagnosis. Password prompted
  without echo; no new bank API call. Public docs search gave no further cause.

## Buyer Details Production Migrations Applied - 2026-11-20

- User explicitly supplied production DB connection and authorized immediate
  migrations. Fresh READ ONLY preflight confirmed commerce0045/pages0086 present,
  commerce0046/pages0087 absent, no personal_number column or waybill notice.
- Exact forward plan ONLY commerce0046_order_personal_number and
  pages0087_personal_number_waybill_notice. Applied both in one PostgreSQL
  transaction with5s lock/30s statement timeouts and normal Django migrate
  metadata handling. All original order fields and unrelated CMS/launch-control
  hashes preserved; existing personal numbers blank. No payment/Wingo/provider
  action, fake identity, new deployment or ENV edit.
- NEW REPEATABLE READ READ ONLY connection verifies both migrations, non-null
  varchar(11) personal_number, exactly one privacy notice. This verifies schema,
  not live form rendering/new checkout or accountant download. Earlier pending
  production notes below are historical. Password read via non-echoing prompt;
  not saved in helpers/evidence. Safe evidence ignored under existing
  tmp/measurements-20261015/personal-number-20261120/.

## Buyer Details Local Migrations Applied - 2026-11-20

- User asked about local migration readiness before push/deploy. Verified actual
  configured target is ONLY workspace db.sqlite3, exact forward plan ONLY
  commerce0046_order_personal_number + pages0087_personal_number_waybill_notice.
  Backed up local SQLite in ignored QA folder and applied both successfully.
- NEW read-only connection verifies both migration records/new field/one privacy
  notice. Hashes of all original order/item/payment/Wingo/product/user/CMS rows
  unchanged; old personal numbers remain blank. No production/provider/deploy
  action. This supersedes earlier local-migration-pending status below.
- Existing frontend BaseInput renders personal-number field + Georgian waybill
  hint in both checkout paths; shared light/dark/responsive/error styles retained.
  No browser visual review performed. Production migration status remains to be
  checked after user deploy; configured Render build.sh already runs migrate.

## Checkout Personal Number And Accountant Buyer Details Prepared - 2026-11-20

- User requested mandatory individual personal number for transport waybills and
  buyer identity/address in accountant HTML/XLSX. Paired cart/Buy Now forms use an
  individual-only11 ASCII digit text input + Georgian purpose hint; legal company
  ID/VAT remains. Format validation only, no passport or identity verification.
- New commerce0046 adds blank-compatible Order.personal_number. Private original
  card checkout snapshot -> confirmed order and both COD paths retain it; changed
  number changes request fingerprint. Old blank fingerprints/bank snapshots and
  orders remain valid; no guessed/backfilled number or existing order edits.
- Private accountant blocks show saved names/contact, delivery address, phone,
  personal OR company ID/name. Excel adds one row per order on named მყიდველები
  sheet with explicit text IDs, complete filters/frozen order column; financial
  columns/calculations/refund signs unchanged. Existing report permission retained.
- Number excluded from API summaries/receipts/profile/browser drafts/analytics/
  bank/Wingo requests. Buyer-type switch clears it; account deletion clears new
  order field. pages0087 appends privacy purpose notice, preserving other content.
-160 targeted backend tests pass; final50 export/privacy/Wingo-accounting/menu
  checks (overlapping) +1 redaction pass. Frontend23 checks/scoped ESLint/strict
  app vue-tsc pass; migration drift/whitespace clean. Independent XLSX reader
  proves exact leading-zero IDs/text/filter/freeze. Artifact preview has numeric
  string rendering limitation; native Excel/browser/full build not run.
- No local/prod migration, live DB/provider action, order/stock/payment mutation,
  ENV, commit/push/deploy. BOTH repos + new commerce0046/pages0087 migrations
  required; migrate before new backend, frontend promptly for required input.
  Existing Render build.sh already runs migrate. User owns deploy. Current real
  order stays blank unless user obtains and enters genuine number in admin.
  docs/CHECKOUT_BUYER_WAYBILL.md has scope/rollout/limits; QA artifacts ignored.

## Order Admin Vehicle And Payment Display Prepared - 2026-11-20

- User requested both display fixes after sending the real order to Wingo.
  Order items now show all linked current catalog make/model/year/engine fitments
  and a product admin link. Explicit catalog label; not a snapshot or proof of the
  buyer's actual vehicle. Missing product/fitments have clear fallback text.
- PaymentTransaction string now shows Georgian provider/action/status plus public
  order number, replacing bog:sale:paid (internal order ID). Reservation fallback
  stays explicitly identified. Inline related data is fetched in batches.
- 57 Wingo shipment/admin/navigation tests pass, including an existing booked
  shipment -> improved order page -> same PDF label, no second booking and exact
  order/item/payment/shipment/product record equality. HTML escaping verified.
  Existing CKEditor/staticfiles warnings remain. No live browser/provider/DB,
  payment/stock/order action, frontend, ENV, push or deploy. Backend deploy needed;
  no migration. Existing Wingo label routes/permissions/client remain unchanged.

## Admin Navigation Labels English Then Georgian - 2026-11-20

- User found Georgian-only navigation confusing and explicitly requested English
  first, then Georgian. All configured app/model menu labels now use this format,
  e.g. Orders — შეკვეთები. Existing group/model order is unchanged; no route,
  permission, model identity, schema or frontend change. Backend deploy required.


## Admin Navigation Organized Without Identity Changes - 2026-11-20

- User explicitly authorized admin grouping/Georgian labels, Orders first, and a
  separate compact frontend select-clear X. AdminConfig now selects the minimal
  FlexDriveAdminSite; get_app_list calls Django first, then relabels/sorts only.
- Existing app groups ordered commerce/catalog/pages/accounts/auth/token_blacklist
  with Georgian names; all currently registered models get menu-only translations.
  Existing app/model labels, app/add/changelist/custom URLs, permissions, proxy
  models, index template/accounting shortcut and model metadata remain unchanged.
  Unknown future apps/models remain visible. No model/DB/migration/ENV change.
- Five DB-free tests compare all original registered menu URLs/actions/identities,
  app-specific filtering, restricted staff, accountant redirect/menu exclusion and
  metadata. Pass; only pre-existing CKEditor check warning. Frontend98 focused
  select/header/catalog tests pass. No full build/browser/production/push/deploy.
- User must deploy backend for navigation and frontend for compact clear styling.


## Report-Only Accountant Created In Production - 2026-11-20

- User explicitly requested production accountant with the same username/password
  as old staging. Fresh READ ONLY preflight confirmed username absent, existing
  commerce.view_accounting_report present, and requested password matched the local
  original hash. Reused original non-deliverable placeholder email; no mailbox.
- Created only accountant (id10), active/staff true, superuser false, no groups,
  exactly commerce.view_accounting_report in one bounded transaction. No other
  users changed; no admin/business/order/product/payment permissions granted.
- NEW READ ONLY connection verifies Django authenticate succeeds, original password
  matches, accounting access true/business access false, exact permission and other
  users unchanged. No browser login/session created, source logic/ENV/deploy change.
- Production DB and user passwords entered via non-echoing prompts, not saved in
  scripts/evidence. Safe result/helper ignored under tmp/measurements-20261015/
  accountant-prod-20261120/. Login at https://api.flexdrive.ge/manager-fd/ redirects
  to accounting via existing middleware; browser end-to-end not run this turn.


## TikTok Production Migration Applied - 2026-11-20

- User explicitly authorized production migration with the database connection.
  Fresh READ ONLY preflight: pages0085 recorded,0086 absent, tiktok_url absent.
  Exact Django forward plan ONLY pages0086_footersettings_tiktok_url; applied in
  PostgreSQL transaction with bounded lock/statement timeouts and standard migrate
  metadata handling. No other app/backwards migration, deployment or ENV edit.
- NEW REPEATABLE READ READ ONLY connection confirms0086 recorded and nullable
  varchar(200) tiktok_url exists. Existing one-row FooterSettings values and launch
  control hashes preserved exactly. New TikTok URL remains empty; user supplies
  real profile link in Footer Settings. No product/order/payment changes.
- Safe evidence ignored under tmp/measurements-20261015/tiktok-prod-20261120/.
  Password read via non-echoing prompt, not persisted in code/evidence. Schema
  verification does not prove a saved live TikTok link or rendered frontend icon.

## TikTok Footer Backend And Local Migration - 2026-11-20

- User authorized backend support and LOCAL migration after frontend TikTok icon
  work. Added optional FooterSettings.tiktok_url, admin Socials & Legal field and
  conditional socials entry type=tiktok/label=TikTok/url=saved URL. Both frontend
  footer/contact already consume this response. No new page, ENV or profile URL.
- New pages0086_footersettings_tiktok_url adds one nullable URL column. Verified
  local SQLite target and exact forward plan; local pages0085_launch_control was
  absent and required first. Applied ONLY0085+0086. Local access guard remains
  disabled; prerequisite singleton has public_open=false/preview_version=1.
- NEW local SQLite connection verifies both migration records/new column, all
  original footer values unchanged, TikTok URL empty. User supplies the real link
  in Footer Settings. Existing save signal invalidates footer cache.
-7 focused footer/cache/visibility tests and pages migration-drift/whitespace
  checks pass. Existing CKEditor/staticfiles warnings remain. No production DB,
  provider, deployment/push/build operation. User owns both deploys, then production
  migration0086 is still required; do not claim production schema applied.

## Vehicle Demand Production Migration Applied - 2026-11-18

- User reported red report-load error after a friend's search, then confirmed
  forgetting the migration and explicitly authorized applying it. Fresh production
  READ ONLY preflight: business0001 applied, business_vehicleinterest absent.
- Exact Django forward plan ONLY business0002_vehicle_interest, no backwards or
  other-app migrations. Applied in PostgreSQL transaction, no product/order/payment
  changes or new deployment/ENV. Standard migrate metadata handling retained.
- NEW read-only connection confirms business0002 recorded and new table exists,
  initially0 rows. This verifies schema, NOT a subsequent customer's collection
  or authenticated live report response. Earlier failed searches cannot be rebuilt.
- User screenshot's range ended Nov17; choose current month/today Nov18, refresh,
  then repeat a consented non-internal real VIN search. No fake analytics created.
  Safe results ignored under tmp/measurements-20261015/vehicle-demand-prod-20261118/.

## Meta Marketing Signals Completed In Code - 2026-11-18

- User requested useful missing Meta signals before both deploys; explicitly
  approved fbp/fbc async after automatic review required payload-specific consent.
  No ad/account/budget/provider event/production operation. Existing commerce
  ViewContent/AddToCart/AddToWishlist/InitiateCheckout/AddPaymentInfo/Purchase stay.
- Shared frontend useMetaMarketing owns VIN+part Search and Contact; part hook
  reuses successful catalog results/dedup, strips obvious private queries; Contact
  only after form API success, no submitted fields. Existing combined consent/
  internal/host guards and bounded Pixel wait. Do not duplicate in GTM. GA unchanged.
- Only existing consented validated fbp/fbc checkout headers -> marketing_context
  -> original bank snapshot -> Purchase CAPI, no fake click/new cookie/raw VIN.
  Added CORS two headers. Explicit denied header overrides stale grant cookie;
  outgoing existing Georgian local phone hash gains995. No DB phone edits.
- COD browser Purchase requires delivered, matching existing server rule; new
  unpaid placement no longer counts as sale. Card paid rule/IDs/SKUs/value/receipt/
  refund behavior unchanged. No new model/migration/ENV/job. Prior business0002
  still needed for earlier demand feature; user owns both deploys then migration.
-88 frontend +11 backend focused checks, scoped ESLint, strict typecheck and
  whitespace pass. No build/browser/prod DB/event/push/deploy. Live Meta receipt,
  dedup/attribution and optional VIN custom conversion remain post-deploy checks.
  docs/META_MARKETING_EVENTS.md records inventory, privacy and exact limits.

## VIN Search Meta Event Prepared - 2026-11-18

- User requested check/implementation of VIN marketing event, no ad launch. Fresh
  public live GTM-MVNFL9TH read confirms version10 commerce tags, no Search/VIN
  mapping. Frontend useVinSearchMarketing now sends standard Search through the
  existing GTM-installed fbq after a current explicit decoded VIN result only.
- Allowlisted make/model/year/search_type=vin/vin_outcome; never raw VIN/token/
  session/person/free text or fabricated product value. Both analytics+marketing
  consent/canonical host/GTM config/internal exclusion apply. Bounded10s in-memory
  wait for existing fbq, revoke/dispose clear, no later-consent replay, no second
  Pixel/CAPI initialization. This frontend hook is sole VIN Search owner; do NOT
  duplicate it in GTM. Existing checkout/product events/GA search unchanged.
- Own business vehicle demand remains distinct session-based first-party report,
  not Meta received-event counts. No Meta conversion/audience/ad account/campaign
  edits. Source check does not prove Meta delivery or campaign event eligibility.
- Frontend deploy needed; no NEW migration/ENV/backend functional change. Earlier
  demand feature still independently requires business0002. No build/real event/
  browser/prod DB/commit/push/deploy. docs/VIN_SEARCH_MARKETING.md has contract,
  source links and post-deploy receipt/custom-conversion steps.

## Vehicle Demand Business Section Implemented - 2026-11-17

- User requested own PostgreSQL demand history + clear make/model/year section
  and useful Georgian conclusions; explicitly no full builds/visual automation.
  /business/vehicle-demand uses existing private permission/session/date controls.
  Counts distinct search sessions, VIN-use/empty-result/missing-catalog signals;
  top100 combinations, factual leaders/ties/gaps and empty/small-sample states.
- New VehicleInterest model + business0002. Full VIN/search q/name/email/phone/IP/
  account IDs are not stored. Consent-gated canonical-host client collector uses
  random30min idle per-tab ID; server persists keyed digest. DB uniqueness/monotonic
  flags dedupe refresh/page/sort and VIN+manual contexts. Counts are interest,
  not ownership/people/conversions. No GA/Meta events/audiences added.
- VIN response signs ONLY decoded public vehicle attrs/outcome,15min lifetime;
  records missing catalog too. Public CSRF-protected30/min collector validates
  active scoped manual IDs/signed tokens and rejects extra fields. Failed/invalid
  VINs not guessed. Storage failures cannot block shopping. Authenticated staff,
  current business user/internal-browser flag and local/preview traffic excluded.
- Local SQLite exact business0001(unmanaged permission anchor)+0002 forward plan
  applied; empty table/no synthetic activity. No production DB/deploy/push/ENV/job.
  User must deploy BOTH repos and run migrate business0002_vehicle_interest on
  production. Existing product/order/payment records untouched.
-6 focused backend +5 collector checks pass; wiring run75 header/catalog tests
  passes, scoped ESLint and strict typecheck pass. NO full build/browser checks
  per user instruction. Visual review remains user-owned. docs/VEHICLE_DEMAND.md
  documents metrics, collection limits and deployment. Old VIN notes below remain.

## Supplier Version Mentions Prepared For Local Review - 2026-11-17

- User authorized reversible version hints from existing supplier names/generation
  notes, without requesting more supplier data. Clean bases backend1f86fa3 and
  frontendd797a6f. No production data/ENV/migration/import/deploy/commit/push.
- vPIC optional Trim/Trim2/Series/Series2 retained, identity cache v2. Canonical
  bounded variant query (or unspecified) accompanies exact make/model/year match.
  No model/engine/body/OEM guesses. Existing variant_hints.py controlled parser
  uses name + only matching-car/year notes, word boundaries, composite/negative
  handling. It is mention evidence, never exclusive/full compatibility proof.
- Recommended order promotes matching mentions within availability, preserves
  exact text/identifier relevance and explicit price/name/date order. No version
  mismatch/unknown/negative removes a product. Two lightweight metadata reads,
  no N+1 or persisted derived values. Existing pagination/pairs/SEO remain.
- Front preserves context across part search, sort/page/refinements/Back; manual
  car/year/engine change/reset clears it. Chip includes version. Cards replace
  full-compatibility claim with model/year match + mentioned version or check
  version. Removed lower VIN explanatory lines/button stay removed.
-46 backend +71 frontend tests, scoped ESLint/typecheck/isolated build pass.
  LOCAL SQLite query_only audit: Jetta2017 count117 unchanged; GLI grille
  FD-04-0250 and bumper FD-04-0328 rise first; other parts remain. No fixtures
  added. Browser verification not run (explicit request required); user reviews
  local URL in docs/VIN_VARIANT_HINTS.md. Both repo deployments needed later.

## VIN Search Prepared; Deploy Both Repositories - 2026-11-17

- User authorized VIN integration. Header recognizes full17-character VIN, calls
  new read-only POST /api/catalog/vehicles/vin/, then navigates with internal
  make/model/year filters and clears VIN text. Subsequent part search keeps car.
  Stale category/engine/refinement/page filters clear on a new vehicle. Existing
  catalog labels/removal remain. Explicit part-code escape handles17-char SKUs.
- Fixed official NHTSA vPIC endpoint, bounded timeout/body/no redirects/retries,
  strict ErrorCode0 + identity/year validation,10/min scoped throttle. SHA256
  cache keys; decoded identity7days, unrecognized5min, unavailable20sec. Internal
  active taxonomy/publication/fitment coverage resolves live. No fuzzy model,
  cross-market alias, engine/trim or OEM fitment guesses. Mercedes spelling alias.
- Failures/no coverage stay with visible explanation and manual choice. No VIN
  in normal catalog q/suggestions/analytics/history or explicit application logs;
  sidebar cannot accidentally apply an unsubmitted VIN draft. Provider disclosed.
-21 backend +66 frontend focused tests, scoped ESLint, strict typecheck and
  isolated production build pass. Public example live decoder returns Honda
  Accord2003/ErrorCode0. No customer VIN, prod DB/provider settings/ENV/migration/
  purchase/deploy/commit/push. User owns BOTH deploys. No new ENV/API key/cron.
- Browser verification not run (explicit request required). After deploy verify
  known VIN -> car -> cleared search -> part name within same car. vPIC/model
  naming coverage is limited; strict unsupported/ambiguous cases require manual
  choice. docs/VIN_SEARCH.md documents contract/limits/validation. Performance
  optimization remains deferred; prior SEO500fix is preserved.

## SEO Pinia 500 Fix Deployed And Live Verified - 2026-11-17

- User frontendcommit546a48adeployed Healthy/Live18:22:09Tbilisi. NewPSI18:24/
 18:26home+catalog mobile/desktop ALLnormalpages, no unsuccessfulHTTP/console
  erroraudit. Home89mobile/96desktop/SEO100both/LCP3.602s/1.002s; catalog88/87/
  SEO100both/LCP3.189s/0.834s. DesktopcatalogTBT250ms andmobileSI6.048s remain
  optimization candidates; labvariation, not fullrealuserCrUXassessment.
- FreshRuntimeLogs search public_page_failure givesNoresults. Ordinary anonymous
  home/catalog/product checks all200 (atmost2parallel, no stresstest). Separate
  CMS404andh3statusMessagewarnings remain; do NOT call allwarnings eliminated.
- This closes live verification for the reproduced SEO/Pinia500fix. No newsource/
  ENV/DB/provider/billing/deploychanges thisturn, no furtherdeployneeded. User
  tabs left open; nativeCUAkernelreset releasesframe. Full datedreport links in
  docs/PERFORMANCE_500_INVESTIGATION_2026-11-17.md; earlier pendingdeploy notes below
  arehistorical. Do notpromise futurezeroerrors orfixedLighthousescores.

## Reproduced Public 500 SEO Pinia Race Fixed Locally; Deploy Frontend - 2026-11-17

- User deployed diagnostics17:46Tbilisi. PSI root17:50:13mobile/desktop BOTH500;
  high89/98speed invalid(errorpages). NativeRuntimeLogs13:50:29UTC captured real
  public_page_failure/home/TypeError/missing_value and server.mjs3168:29→3229:3.
  Compared compiled production call chain; failure occurs when useSeoDefaults
  re-resolves useSiteSettings AFTER awaited fetchSiteSettings in SEO plugin.
- Real productionPinia3.0.4 regression reproduces exact Cannot read properties
  of undefined(reading '_s') when globalactivePinia disappears during await;
  overlappingrequest metadata isolation also failed before fix. Both now pass.
- FrontendONLY: plugin captures useSiteSettings(nuxtApp.$pinia as Pinia) BEFORE
  await, passes same request-owned store into required useSeoDefaults(store).
  Composable no longer accesses globalactivePinia. Existing title test adjusted.
  No indexing/canonical/metadata-policy/auth/checkout/price/backend/ENV/schema edit.
-26focusedSEO/error/diagnostic tests, scopedESLint/strictTypeScript/prodbuild pass.
  Actual isolated builtNuxt + loopbackfixture forciblyclears SAME outputPinia
  while settings reply returns: parallelroot/catalog BOTH200 with content/SEO,
  no public_page_failure/TypeError. Own3107/8128stopped; nativeCUA reset.
- Requires user FRONTEND push/deploy, then livePSI/log recheck. Backend already
  user-deployed analytics; no backend redeploy/migration needed for this fix.
  Do not claim live500eliminated before deploying. Diagnostics retained.
- Local devNuxt writes ordinary.nuxt during builds; isolated production mapping
  uses frontend/node_modules/.cache/flexdrive-performance-500 and ignored backend
  performance-20261117/nuxt-output. User devservices untouched. No production
  stress test/artificial500/order/refund/provider/configmutations.
  Full history docs/PERFORMANCE_500_INVESTIGATION_2026-11-17.md.

## Intermittent PageSpeed 500 Investigation; Cause Still Unproven - 2026-11-17

- First native Chrome PageSpeed home/catalog desktop runs returned real500/error
  pages; their98/94speed scores are invalid. Mobile85/88served normal pages.
  Fresh runs WITHOUT source/deploy changes: home desktop96/SEO100/LCP1.083s,
  catalog desktop97/SEO100/LCP0.661s; new mobile83/91SEO100. Thus500no longer
  reproduces in latest runs; do NOT call root cause identified/fixed.
- Anonymous requests root/catalog/product and Chrome/Headless/Mobile/Lighthouse
  suffix UAs all200. No stress test. Front RuntimeLogs visible sample has h3
  statusMessage warnings10:48UTC and CMS40411:01UTC, not conclusive500cause.
  Old PSI console audit only says document500. Official public PSI API429;
  no new keys/API/permissions/billing action. Native CUA reset releases capture.
- Paired frontend adds ONLY bounded server-side failure diagnostics: early Nuxt
  app:error + Nitro error hooks -> recordPublicPageFailure. Public home/catalog/
  product GET/HEAD500only, request dedup/20permin, max3causes/4buildlocations.
  No raw error messages/URLs/query/cookies/headers/bodies/stack/user data emitted;
  no response/checkout/auth/indexing/cache behavior change.5focusedtests/scoped
  ESLint/typecheck/production build pass. Actual built Nuxt + loopback500 fixture:
  two GETs home/catalog preserve500, emit exactly2deduplicated redacted records
  with real build-file locations; no private marker/upstreamURL in diagnostics.
  This validates diagnostics, NOT original root cause. Own3107/8128servers stopped.
- User owns deploy; frontend diagnostic deploy needed BEFORE real500canbe
  captured as public_page_failure. Previous analytics changes remain uncommitted
  across both repos. No migration/ENV/new infrastructure. Do not promise old
  missing stack will be reconstructed or silently change error to200/retry APIs.
- Evidence/helper ignored under tmp/measurements-20261015/performance-20261117/.
  docs/PERFORMANCE_500_INVESTIGATION_2026-11-17.md records exact old/newreports.

## Business Analytics Journey, Pages And Meta Status Prepared - 2026-11-17

- User authorized analytics plan sequentially. Current receipt fixes preserved.
  Google purchase chain passes isolated canonical-host browser/GTMv10/gtag test:
  exactly1 purchase, correct event_id/transaction/value/currency and G-CKQC30CKYJ
  outgoing collect request intercepted204; NO fake production event sent.
  Historical Nov16 real purchase still absent at14:00Nov17 (<24h), receipt unknown;
  do not claim received/root cause proven or processing delay definitely the cause.
- decisions.py normalizes exact alpha duplicate activeUsers headers with1or2equal
  values. Missing nonempty step is null, not zero; no fabricated drop/percentage.
  Overall3steps covers BuyNow; cart4steps and BuyNow3steps split begin_checkout by
  supported pageLocation. pagePath is NOT supported in funnel steps. All3actual
  API queries now200: overall/BuyNow6viewers/5checkout, purchase omitted.
- Added business/pages.py + private /api/business/pages/: fixed property/host,
 20public allowlisted pagePaths, views/users/engagement seconds per activeUser;
  private token/query URLs rejected. Independent cached read preserves existing
  core analytics. Real14rows confirmed. No individual clickstream/session recording.
- Meta existing reader gets Pixel id/name/last_fired_time200; stats event reads
  return400code100PermissionDenied. UI shows Pixel read + last event (not per-source
  purchase acknowledgement), boolean CAPI config (not delivery proof), Events
  Manager link. No new access/API keys/settings; no server_last_fired_time field.
- Paired frontend Users adds pages and3path selector; Marketing adds technical
  status.56backend/27frontend focused tests, scoped ESLint/typecheck/build pass.
 390/1440 built UI isolation: route selector/Meta link work,0JSerrors/0docoverflow.
  Existing CKEditor/local staticfiles/Node DEP0155 warnings remain unrelated.
- User owns push/deploy BOTH, no migration/ENV. Live new UI and historical GA4
  receipt after processing window remain. Plan/status docs/BUSINESS_ANALYTICS_COMPLETION_2026-11-17.md.
  QA processes/context stopped, native Chrome CUA node reset; no sale/refund/DB or
  provider-setting writes. Evidence ignored in test-sale-audit-20261117 folder.

## Guest Receipt Access Fix Prepared; Deploy Both - 2026-11-17

- User challenged leaving missing guest receipt unresolved; authorized fix.
  Reproduced lost-JS-storage API flow failing before change; real old Android state
  not reconstructed. Do NOT claim original historical device cause proven.
- Bank status/verified lookup now set per-order signed HttpOnly receipt cookie with
  existing API cookie flags/guest-token TTL; authorize accepts matching cookie OR
  existing header OR authenticated owner. Public summary returns receipt_available
  only, no credentials/receipt creation. No capability granted to arbitrary public
  summary readers. Cookie/header expiry/tampering/wrong-order protections tested.
- Front bank return loads status onMounted so browser receives Set-Cookie before
  navigation (SSR fetch doesn't automatically forward it). Success uses server flag,
  supports existing token/header, and retains issued receipt after refund. Missing
  access shows recovery link; fresh phone/order/reCAPTCHA lookup now renders PDF card.
  Stale restored lookup cannot authorize download without fresh lookup. No payment,
  refund, stock, pricing, ledger, analytics or email logic changes.
-101 backend receipt/callback/refund +44 frontend focused tests pass; scoped ESLint,
  typecheck and production build pass. Old test_card_payment_flow has29 PRE-API setup
  failures from old Published fixtures without internal_sku; unchanged and recorded.
- Real isolated Django/Nitro/SQLite browser QA:390px mobile +1440px desktop with JS
  sessionStorage disabled, bank-return simulation->visible receipt->real PDF download,
 0JS errors/overflow; lost-cookie recovery link works. No actual bank/provider call;
  request network blocked outside loopback. Own8127/3107 servers STOPPED. No production
  DB/provider/config/ENV/commit/push/deploy. User owns BACKEND then FRONTEND deploy;
  no migration/new ENV. Afterwards live existing refunded-order lookup/PDF check.
- docs/TEST_SALE_AUDIT_2026-11-17.md amended. Browser/SQL artifacts ignored under
  tmp/measurements-20261015/test-sale-audit-20261117/. GA4 purchase/funnel and buyer
  email features remain separate; do not silently mark them complete.

## First Real Test Purchase And Refund Audited Read Only - 2026-11-17

- User requested audit after friend Android Chrome/mobile-data bolt purchase and
  full admin refund; explicitly SKIP courier test. Production READ ONLY snapshot
  12:55 Tbilisi: ORD-20261116-000001, FD-08-0121, 1x3+9delivery=12 GEL. Sale paid
  21:43/refund refunded21:46 Nov16; order cancelled/refunded, no error codes.
  Supplier hold released order_cancelled; original external stock663/owned0;
  return not_purchased/not_required. No artificial owned lot or active hold.
- Actual application accounting ledger on separately READ ONLY PostgreSQL:
  +12/-12, net money/units/profit0. Live Sales1sold/1returned; Finance12/12/0.
  Operations pending0; displayed failed279 GEL attempt is OLD Oct19, not this sale.
- Receipt snapshot exists ~0.8sec after paid, compact-v1/hash-valid. Local in-memory
  generator renders54513-byte PDF from real saved snapshot; seller correct406559040
  and12 GEL. No PDF saved/receipt creation. UI hides guest receipt without stored
  session token AND hides after refund; no mobile CSS hide. User says missing
  BEFORE refund on success page. Exact original-device cause still UNCONFIRMED;
  do not claim fixed or blame Messenger/cache. Existing refunded page JS console empty.
- GA4 read-only Nov16-17 reports14sessions/12users, view_item6/begin_checkout3/
  add_payment_info1 and success pageview; purchase/transactionId EMPTY. No attribution
  of aggregate behavior to friend. Funnel HTTP200 has duplicate activeUsers headers
  with one metricValue and only first nonzero step; parse_funnel rejects Invalid
  funnel row. Known parser fix still pending; do not report tracking all healthy.
- Meta correct Pixel1020718363721235 live Events Manager: exactly1 Purchase from
  Conversions API, ~15h ago. Browser Purchase absent; dedup NOT practically verified.
  Marketing ads0 expected for direct/non-ad sale, different from pixel event total.
- Order has NO email; buyer order/refund email sending is NOT implemented in current
  commerce paths (auth/contact/reconciliation operator emails exist). No claim of
  failed email delivery. GA4 refund event sending absent; Finance net remains correct.
- docs/TEST_SALE_AUDIT_2026-11-17.md has exact panel links, evidence and next steps.
  NO functional source/config/ENV/production data changes, payment/provider actions,
  emails, event replay, migration/commit/push/deploy. CUA left usersNov16-17 then reset.
  Safe scripts/results under ignored tmp/measurements-20261015/test-sale-audit-20261117/.

## Public Launch SEO Checked; Google Robots Recrawl Sent - 2026-11-16

- User opened storefront themselves; live API confirms guard=true/public_open=true.
  Anonymous root/catalog indexable, robots Allow:/ plus business disallow/sitemap;
  XML1995 unique URLs:1979 products/8 categories/3 blogs/5 other, all URL shapes checked.
 36 selected routes tested, not all1995 fetched.6 Product and3 Article JSON-LD
  parse/identity/GEL checks passed. Private/search/filter/starter noindex and404
  policies hold.4 initial concurrent500 responses recovered on individual retries;
  root cause unresolved. Audit parser was corrected to ignore SVG logo title.
- GSC sitemap was prepared, then appeared submitted while awaiting user reply;
  agent did NOT observe its own Submit click. User approved sitemap submission.
  Last observed status Couldn't fetch/General HTTP error/0 discovered. Google's
  real sitemap LIVE TEST21:12 reports Blocked by robots.txt. GSC cached file is
  Nov15 22:56/26bytes, explicitly Disallow:/; live file already allows crawling.
- User explicitly approved robots recrawl. First attempt failed approval review
  due usage limit, action unexecuted. After user continued, clicked Request a
  recrawl for EXACT https://flexdrive.ge/robots.txt; green dialog confirms Recrawl
  request sent / Check back soon. Reload THEN confirmed Google fetched NEW robots
  Nov16 22:50/84bytes (old26bytes); content panel kept loading. User-approved exact
  sitemap resubmitted by agent, green Sitemap submitted successfully observed.
  List still showed Couldn't fetch immediately after submission. Product real
  LIVE TEST Nov16 22:55 FD-03-0297 then confirmed URL is available to Google /
  Page can be indexed; Product snippets/Merchant listings/Breadcrumbs each1valid.
  Merchant3optional: category invalid, missing hasMerchantReturnPolicy/shippingDetails.
  No invented data/source edits. Root real LIVE TEST Nov16 22:57 likewise confirms
  URL is available to Google / Page can be indexed. Old GOOGLE INDEX Nov14 noindex
  is historical, not current live failure. FINAL GSC Sitemaps row confirms Type
  Sitemap, Submitted/Last read Nov16, green Success,1,995 discovered pages,0videos.
  This closes cached-robots/sitemap launch blocker. Discovery/live availability
  does not mean indexed or ranked. CUA kernel reset releases capture.
- No functional source/ENV/DNS/CMS/DB/payment change; status docs only. Public PageSpeed API429 quota on root
  and catalog; no speed score. Product rich-result validity checked in GSC live. Report:
  docs/SEO_POSTLAUNCH_2026-11-16.md; safe ignored postopen*.json evidence.

## Header Search ID/Name Cleanup Prepared In Frontend - 2026-11-16

- User authorized the input id/name cleanup, explicitly no Computer Use needed.
  Frontend HeaderSearch adds5 lines only: Vue useId per instance, unique desktop/
  mobile suffixes and name=q. Existing draft/filter/submit/focus/autocomplete logic
  unchanged.55 existing search/filter/render tests, scoped lint/typecheck pass.
- No browser/production/DB/ENV/backend action or migration. User owns frontend
  push/deploy; live Chrome warning disappearance not yet tested. Existing business
  source-link change and all other user edits preserved. Details in frontend AGENTS.

## Pixel Local Block Resolved And Business Sources Verified - 2026-11-16

- User authorized Pixel fix and questioned disconnected-source cards. Chrome
  AdBlock popup showed active flexdrive.ge blocking/1 blocked request. Agent only
  inspected; user personally clicked Pause on this site and confirmed. After
  reload, Console ERR_BLOCKED_BY_CLIENT disappeared; actual fbevents.js network
  row200/script/disk-cache432kB proves loader no longer blocked. No blocker bypass,
  extension/privacy/consent setting or GTM/Meta tracking code changed by agent.
- Existing business login still valid. Live /business/users shows genuine GA4
  fetched19:19 Tbilisi plus Search Console empty result. /business/marketing
  shows current/previous ads, FB/IG profile/activity fetched19:20; ads empty/0.
  Connections already operational; do not claim new accounts/permissions created.
- Screenshot card/modal were hardcoded obsolete placeholders in frontend
  BusinessReport.vue. Replaced both with explanatory links to existing users and
  marketing reports, preserving selected date period; no extra API requests or
  fake health badge.56 existing business tests/scoped ESLint/Nuxt typecheck pass.
  User owns frontend push/deploy; source-card change NOT yet live. No backend ENV,
  migration/deploy or production DB action required. No real purchase/CAPI/browser
  purchase-dedup/Meta ingestion verification. CUA reset on marketing page.

## CSS/JS Cache Verified In Production - 2026-11-16

- After user confirmed deployment,18 anonymous live HTTP checks passed at18:32
  Tbilisi. Current CSS +2 actually deployed JS URLs return correct MIME/year/
  immutable, CDN MISS->HIT and ETag304. HEAD correct; no Vary Cookie on assets.
  Mutable latest.json stays private/no-store; buildIDc0a07522-53cb-45d8-93c4-b753b6af2b85.
- Anonymous root/catalog/business/preview and protected API keep no-store;
  backend guard=true/public_open=false. Unknown hashed file404 isn't immutable.
  CUA real preview homepage reload shows multiple CSS disk-cache hits; catalog
  and product FD-04-0446 render with photos/380GEL, no new app JS/hydration errors.
- Browser is NOT completely clean: one Meta fbevents.js ERR_BLOCKED_BY_CLIENT
  and one Chrome autofill improvement (input missing id/name; HeaderSearch source
  lacks these). No code/privacy-extension changes made; do not claim zero issues.
  Exact offending node not inspected. Payment/login/full cross-browser not tested.
- Initial local-build JS probe404 was a stale DIFFERENT build filename, not a
  broken deployed reference; final tests used actual browser-observed live JS.
  Safe evidence ignored under tmp/measurements-20261015/static-cache-20261116/
  production-http.json. No DB/provider/config/public-open action. DevTools closed,
  Disable cache unchecked for test, CUA reset. Stop after this verification.

## Cross Motors 18:01 Failure Diagnosed Read Only - 2026-11-16

- User reported failed sync. Live DO Jobs invocation965dc6c0-ba1e-44ba-99bd-8951cc419d1e
  in backend app9f8af0f7-ff7e-493c-8238-a51b8e27947f shows Scheduled/Failed,
  start18:01:34/end18:02:08 Asia/Tbilisi. Exact error is ConnectTimeout to
  portal.crossmotors.ge:443 on stock page1/limit1000, connect timeout30seconds.
- Failure occurs before catalog write phase in import command. No feed fetched
  or product import applied by this invocation; failure report saved as expected.
  Log does NOT distinguish supplier outage from network/routing/filtering issue.
- Hourly schedule unchanged. No manual rerun, supplier probe, DB/source/ENV/config
  change, support message or public opening. CUA reset after leaving failed log
  open. If repeated, inspect next scheduled invocation/network before changing code.

## Hashed CSS/JS Cache Prepared In Frontend - 2026-11-16

- User authorized only the main CSS/JS caching priority; other audit fixes deferred.
  Paired frontend guard response hook now permits year/immutable only current
  hashed CSS/JS present in Nitro's build manifest, GET/HEAD200/304 and correct MIME.
  Unknown/mutable/error/private responses are excluded; no access/indexing change.
-41 focused tests, scoped ESLint, Nuxt typecheck, production build and15 real
  built-Nitro loopback checks passed using a mock backend. Temporary own servers
  stopped. No DB/provider/browser/ENV/production action, commit or push.
- Frontend-only deployment pending, user owns push/deploy. No backend migration
  or deploy required. docs/CACHE_AUDIT_2026-11-16.md has implementation status;
  frontend docs/STATIC_ASSET_CACHE.md records exact scope and post-deploy checks.

## Production Sale Prices Rounded Up To Whole GEL - 2026-11-16

- User confirmed REAL product sale prices in production DB must round UP, e.g.
  122.10->123, not display-only rounding. Read-only preflight2214 products found
  219 fractional sale prices, all Published;1995 existing integer prices unchanged.
- Applied exact219-ID plan in one guarded transaction after durable original-row
  backup. New price=ceil(old price); recalculated individual markup to10 decimals
  from unchanged supplier cost so admin arithmetic reproduces the new amount.
  All selected costs positive, rates within0–1000%, no promotional old_price
  conflicts and no selected pending supplier-price reviews. Review state unchanged.
- ONLY price/markup_percent_override changed. All2214 products' other columns
  preserved, including supplier costs, status, stock,11kg fender weights, dimensions,
  old_price and timestamps. All1995 untargeted prices/rates preserved. Six order/
  item/payment/checkout/review/sync-report tables checksum-identical in transaction.
- Committed then independently verified via NEW REPEATABLE READ READ ONLY
  connection at16:29:49 Tbilisi: all2214 current product prices are whole amounts,
  all219 new markups reproduce rounded prices exactly to cents. No historical
  order/payment repricing, local DB/code/ENV change, migration or deploy needed.
- Evidence/rollback originals ignored under tmp/measurements-20261015/whole-sale-prices-20261116/.
  Desktop price-history workbook remains its explicitly dated earlier snapshot;
  its14:53 sale-price values were NOT silently refreshed after this operation.

## All Actual Fender Courier Weights Set To 11kg In Production - 2026-11-16

- User explicitly authorized all actual fenders, excluding brackets/moldings/
  liners/accessories, to use11kg and requested count. Exact frozen144-ID list
  matches all144 previously reviewed actual fenders;128 Published/6 Draft/
  10 Archived. Preliminary commentary count146 was corrected BEFORE applying.
- Old values:128 at31kg,14 at3kg,2 missing. ALL144 now11.000kg. Scope includes
  unpublished actual fenders per user's "ყველა" instruction; statuses unchanged.
- Backed up exact original rows/weights before writing; one guarded transaction
  updates ONLY catalog_product.shipping_weight_kg on explicit IDs. No product
  triggers. Before/after checks preserve every other column of all2214 products
  and all2070 untargeted weights. Committed then verified through a NEW READ ONLY
  connection at16:21:26 Tbilisi. No price/stock/name/status/dimensions/order edits.
- Safe backup/selection/commit/verification evidence is git-ignored under
  tmp/measurements-20261015/fender-weights-11kg-20261116/. No local DB, provider
  call, source functional change, migration or deployment required/performed.

## Published Stocked Products Image Audit Read Only - 2026-11-16

- User requested current production check for Published + in-stock + no image.
  Fresh PostgreSQL REPEATABLE READ READ ONLY snapshot16:12:23 Tbilisi confirms
  1979 Published,1299 with customer-available stock (owned + max(stock-5,0)).
  ZERO of those1299 lack all four original/desktop/tablet/mobile image fields.
-241 Published products have no attached image and zero customer-available stock;
  two of these have positive raw supplier-backed quantity within reserve5. This
  uses sellable availability, not raw supplier quantity. File/URL accessibility,
  photo content and correctness were not tested; no provider/asset requests.
- No data/source/config/deploy changes. Read-only connection rolled back/closed.
  Safe product-only evidence ignored under tmp/measurements-20261015/stocked-missing-images-20261116/.

## Desktop Price Workbook Models And Years Added - 2026-11-16

- User requested model/year columns in the existing Desktop price workbook.
  Fresh production PostgreSQL REPEATABLE READ READ ONLY at15:49:45 Tbilisi matched
  all282 product supplier/FD SKUs; all have one fitment, none missing. Read current
  vehicle make/model/year bounds only; original price snapshots remain unchanged.
- Updated SAME Desktop/FlexDrive_Price_Changes_2026-11-16.xlsx. Products: modelJ/
  yearsK; original notes moved K->M with blankL. History: modelK/yearsL. Native
  table ranges extended to include the new sortable/filterable columns.
- Artifact Tool imported/edited/exported and rendered both affected sheets.
  Independent XLSX comparison verifies every original value/formula/number format,
  notes, pane/row heights/conditional rules; all new models/years match production.
  Native Excel read-only check confirms282 rows, Subaru XV/2012–2017 and unchanged
  price213.16. Desktop overwrite guarded by original SHA256; copied hash verified.
- Original backup before-fitments.xlsx and evidence remain in ignored price-history
  folder. No production DB/provider action, price refresh or app-code change.

## Two Hood Delivery Price Read-Only Check - 2026-11-16

- User asked whether delivery doubles for two51kg hoods; assessment only. Quote
  code sums unit weight times quantity and selects ONE total-weight band, rather
  than multiplying parcel/unit delivery prices. No dimension/volume multiplier.
- Fresh production PostgreSQL REPEATABLE READ READ ONLY at15:43:34 Tbilisi reads
  production Wingo tariff snapshot synced Nov15 23:17:35.51kg uses50.01–100kg
  band7: Tbilisi standard57/fast93, surroundings62/region78/highland88 GEL.
  102kg uses100.01–150kg band8: standard63/fast120, surroundings68/region88/
  highland103. These are CARRIER tariffs; live production buffer ENV not inspected.
- Existing quote function verified against those production bands in8 cart/
  buy-now/service/quantity scenarios without DB/provider calls. A configured
  delivery buffer is added once per order (checked with2.50 example).
- No functional code/config/DB edits, courier requests, shipment, migration or
  deploy. Safe evidence ignored under tmp/measurements-20261015/hood-quantity-delivery-20261116/.

## Restocked Products Without Images In Sync Reports - 2026-11-16

- User requested a sync-report warning when an imageless product returns to stock.
  Added back_in_stock_without_image: "მარაგში დაბრუნდა, სურათი არ აქვს" with
  name/supplier SKU/saved FlexDrive SKU. Published effective supplier stock must
  cross above reserve5, or a supplier-archived stocked product return to Published.
  Unchanged stock, Drafts and quantities at/below5 do not emit repeated warnings.
- supplier_snapshot annotates one Exists query over nonempty original/desktop/
  tablet/mobile image fields; no image downloads or per-product queries. Report
  group retains ALL affected products, not first50; other groups' limits unchanged.
  Admin truncation notice now reflects actual saved item count, preserving old
  capped reports. Later photo uploads do not rewrite historical reports.
-44 report/supplier-sync/price-review tests pass, including both import paths,
  empty/secondary/variant images, threshold/hidden/restored states, repeat syncs
  and >50 retained/rendered photo items. No new migrations; whitespace check passes.
  Backend deploy needed. No production DB/provider calls, price/stock changes,
  backfill, commit/push or deploy. docs/SUPPLIER_SYNC_APP_PLATFORM.md updated.

## Production Price History Excel On Desktop - 2026-11-16

- User requested read-only production supplier-price history over last3–4 weeks,
  old/new supplier and sale prices, Excel saved directly on Desktop. Direct TLS
  PostgreSQL snapshot at14:53:31 Tbilisi, explicit REPEATABLE READ READ ONLY and
  default_transaction_read_only=on; rollback/close, no production writes.
- Retained reports for Oct19–Nov16 count286 changes but store only66 event details
  (62 unique products). Nov15 00:01 report59 counts270 but caps details at50. Full
  per-event sale prices were never stored; do not invent these or call current
  markup calculations historical facts.
- Reused verified PRODUCTION snapshot Oct26 16:34:30 (2185 rows), not local SQLite.
  Replayed retained events with zero cost-chain mismatches;220 further distinct
  product cost differences reconcile the truncated report. Combined282 products:
  280 Published/2 Draft. Exact timestamps for those220 aren't retained.
- Desktop/FlexDrive_Price_Changes_2026-11-16.xlsx has Products (282 rows, actual
  Oct26 versus Nov16 cost/sale snapshots, change formula, status, both SKUs) and
  History (66 retained events, old/new supplier cost, unknown event sale prices
  explicitly "არ ინახება", current sale separate). Snapshot sale isn't necessarily
  the sale immediately preceding each event; this limitation is prominent.
- Artifact Tool authored/rendered both tabs; independent XLSX XML verification
  checks every SKU/currency/date/formula and filters/frozen panes. Desktop copy
  hash verified. Native Excel opened READ ONLY, confirmed282 rows, Tbilisi date
  20.10.2026 00:01 and current sale213.16; closed without save. No credential saved.
- Safe evidence/helpers under ignored tmp/measurements-20261015/price-history-20261116/.
  No queue entries, price/status/stock edits, supplier calls, migration or deploy.

## Adjacent Left/Right Catalog Pairs Prepared - 2026-11-16

- User authorized matching opposite-side products consecutively in recommended
  browsing. Explicitly KEEP15 items per frontend page; splitting a pair over the
  last/first position of adjacent pages is acceptable. No pagination changes.
- recommendations.py groups only unambiguous one-left/one-right candidates with
  same side-neutral name, category, brand, placement, universal flag and full
  model/engine/year/notes fitments within one availability/family tier. Missing
  compatibility, conflicts and duplicate candidates stay independent. Steering
  and variant differences retained. Pair consumes one family turn (DenseRank).
- Default catalog/make/model browsing uses groups; exact/text search and explicit
  price/name/date orders retain existing behavior. No added/hidden products or
  price/stock/name mutation. Local read-only sample1995 products/547 consecutive
  pairs; default/Subaru/Forester API200. Docs CATALOG_RECOMMENDATIONS.md updated.
-60 focused backend tests pass (12 recommendations + SEO/admin pricing). No
  migration needed. Backend-only change, user owns push/deploy/local review;
  no production action or commit/push performed.
- Existing localhost8000 responds200 but still returns the previous order; the
  running user backend needs restart to load this change. New-source behavior was
  verified with Django test client/local read-only queries. User services untouched.

## Sync Report Admin Uses Tbilisi Time - 2026-11-16

- SupplierSyncReportAdmin scopes its views and deferred template rendering to
  Asia/Tbilisi. List/detail dates, date hierarchy/filter boundaries and report
  titles use the same local time, including existing reports. Model string uses
  the active time zone. Other admin pages/global TIME_ZONE remain unchanged.
- All10 supplier-report tests pass, including UTC midnight rollover to next-day
  Tbilisi filtering, detail/list display, unchanged stored timestamps and restored
  request time zone. No migration or scheduler/data changes. Backend deploy needed;
  no production action, commit or push performed.

## Ordinary Local Catalog 500 Fixed - 2026-11-16

- User reported localhost3000 catalog/wishlist500 after restarting backend.
  Reproduced BOTH on actual localhost8000: no such column
  catalog_product.supplier_price_review_pending. Original local SQLite was at0030;
  previous review only migrated the isolated copy, making earlier restart-only
  instructions incomplete. New recommendation query itself was not the cause.
- Backed up ORIGINAL local db.sqlite3 into ignored catalog-recommendations folder,
  confirmed plan ONLY catalog0031+0032, applied both to original local SQLite.
  All2037 original product rows/columns and24 commerce tables hash-preserved.
  Pending review flags0/new review rows0. No production/.env/source logic change.
- Real localhost8000 catalog/wishlist/Forester now200. Actual browser at
  https://localhost:3000/catalog/ renders15 mixed products, console0 errors0 warnings.
  User should reload this ordinary local URL. Own temporary3001/8001 servers stopped;
  original3000/8000 services left running. Older review-server notes now historical.
  Backup+verification: original-local-before-schema-fix.sqlite3 and
  original-local-schema-fix.json in ignored recommendation evidence folder.

## Mixed Recommended Catalog Prepared For Local Review - 2026-11-16

- User authorized stable mixed primary-part ordering for default catalog and
  make/model filters; inspect locally first, user owns later push/build/deploy.
- catalog/recommendations.py classifies whole part nouns into9 primary families,
  ordinary and small tiers; stock first, round-robin family row numbers and
  stable SKU hashes before pagination. Accessories (incl "წინა ფარი სალასკა")
  remain small. No products filtered out, no price/stock/eligibility mutation.
- views defaults/explicit recommended use new order; text/OEM/SKU relevance and
  explicit price/name/date order preserved. Filtered IDs deduplicated before
  windows to prevent fitment/image joins duplicating products. Facets retained.
-56 focused backend tests pass incl8 recommendations. Browser default/Subaru/
  Forester + page1/2/Back (zero overlap, same restored order) +390px width pass.
  No migration required. docs/CATALOG_RECOMMENDATIONS.md contains exact rules.
- Local frontend https://localhost:3001/catalog (exec84390), isolated backend
  https://127.0.0.1:8001 (exec69732), ignored clone preview.sqlite3 under
  tmp/measurements-20261015/catalog-recommendations-20261116/. Only clone received
  existing0031/0032 prerequisites; original local/production DB and .env untouched.
  Original8000 service was not stopped. Review servers left running for user.

## Frontend Cleared Search Draft Fix Prepared - 2026-11-16

- User reported deleting header query then switching Legacy->Forester restores
  deleted text. Fixed paired frontend HeaderSearch/ProductCatalog with shared
  request-safe text draft; next filter action applies cleared/edited q, while
  API/results keep applied q until navigation. No backend/data/migration change.
-89 relevant frontend tests, scoped ESLint/typecheck/production build pass. User owns frontend
  push/deploy; live browser check remains after deployment. Details in frontend
  AGENTS.md. Current financial price-review behavior was not changed here.

## Google Audience And 100-User Cap Clarified Read Only - 2026-11-16

- User asks if branding removes100 limit. Read current Auth Audience: In production,
  External. UI still shows1user/100user cap and explains cap for unapproved sensitive/
  restricted scopes. Data access lists no configured rows in all3scope categories.
- Actual local customer auth accounts/google_auth.py GOOGLE_OAUTH_SCOPE is fixed
  openid email profile. Official Google Manage App Audience15549945 confirms basic
  identity/sign-in exception and production external public access. Thus100 cap
  does not apply to our basic sign-in; branding publication is name/link display,
  not a new audience change. Do not claim cap number disappeared or was edited.
- No scope/audience/client/ENV edits or real login test. Kernel reset. Ordinary
  friend login remains practical verification; storefront public guard separate.

## Google Branding Verified And Published - 2026-11-16

- After live DNS/Owner Verified recheck and explanation of old ownership issue,
  user explicitly authorized I have fixed the issues -> Proceed. Submitted exact
  reverification in Google Auth FLEXDRIVE/flexdrive-494109. Within ~20sec console
  said branding verified but not shown, Publish branding within7days.
- User said continue. Published existing approved branding (FLEXDRIVE + existing
  root/privacy/terms links). Console green status: Your branding has been verified
  and is being shown to users. Full reload reconfirmed exact status; Publish button
  gone. This closes Google Branding approval/publication, not real Google login test.
- No logo uploaded (form remains without logo); do not promise logo on consent.
  No support/developer email, domains, OAuth credentials/scopes/audience/client,
  source/ENV/DNS/deploy or storefront public-open action. Store opening separate.
- Kernel reset releases Computer Use; stop after branding. Older pending/retry
  Branding notes are historical. Real ordinary-user Google/FB login remain pending.

## Google Ownership Reconfirmed Live - 2026-11-16

- User questioned ownership proof/additional requirements; read-only recheck only.
  Both authoritative ns1/ns2.namespace.life return existing CNAME
  saz7zcmidlok.flexdrive.ge -> gv-op4ax32ama2c5k.dv.googlehosted.com.
- Existing Search Console Users/permissions sc-domain:flexdrive.ge shows user's
  kenchoshvili.alexander1@gmail.com Owner / Verified. This EXACTLY matches Google
  Auth Cloud account observed in previous status check. Reader remains Restricted;
  2 users, no permission edits. Thus ownership currently verified, not just old proof.
- Previous Branding issues panel lists ONLY old homepage ownership issue +24h wait.
  No new retry/submission/approval occurred in this recheck. Do not guarantee approval
  or invent additional current requirements. Return next to user for reverification.
- Chrome briefly occluded by VSCode; explicitly activated Chrome before inputs.
  No terminal/VSCode interaction. Kernel reset; stop after ownership check.

## Google Branding Status Read Only; Reverification Needed - 2026-11-16

- User asked whether Google branding answered and what next. Gmail connector
  search failed Unknown tool; do not claim mailbox searched/no email received.
  Existing signed-in Chrome Google Cloud FLEXDRIVE/flexdrive-494109 Branding
  explicitly says Your branding is not being shown to users; resolve issues and
  verify again. View issues says Issues found from PREVIOUS verification attempt:
  homepage https://flexdrive.ge not registered to you, verify ownership then wait24h.
- This is old-attempt issue, not evidence of fresh rejection after completed
  ownership proof. Prior domain ownership verified Nov14 and24h wait has elapsed;
  next action I have fixed the issues -> Proceed requests reverification.
  No radio selection, Proceed, submission, app/client/ENV edit or upload performed.
  Branding fields have expected root/privacy/terms URLs; logo upload appears empty.
  Do not promise automatic approval or that24h alone triggers a new review.
- Cancelled issue panel and verified closed. Kernel reset. User owns next retry
  authorization; stop after status check. Do not call branding approved/pending review.

## Brevo And Cloudinary Read-Only Review - 2026-11-16

- User opened both tabs and authorized retry, review only, no provider edits.
  Brevo signed in: daily emails300 left/300. Transactional statistics default
  Nov9–16 shows0 sent; realtime last30min0. Do NOT infer delivery failure or live
  successful sending from empty stats. No test email sent. FlexDrive account
  confirmed by only sender FLEXDRIVE/noreply@flexdrive.ge Verified, DKIM green,
  DMARC configured; Domains flexdrive.ge Authenticated.
- Cloudinary dbjebtzcm (UI Test label), sole Free cloud, matches existing backend
  App Spec service CLOUDINARY_CLOUD_NAME (native existing raw-spec tab read; no
  hidden API/credentials). Current30day credits3.96/25=15.84%, storage1.63GB,
  bandwidth82.55MB, transformations556, assets28.23K. Old66.88% is historical.
- Error Reports explicitly Advanced-plan-or-higher only; disabled demo data below
  paywall is NOT actual customer errors. No error-log success/failure claim.
  No paid upgrade needed merely to view those logs; none attempted.
- No settings/API key/DNS/ENV/notification/plan/billing/assets edits or test sends.
  Safe aggregate tmp/measurements-20261015/providers-20261116/review.json ignored.
  Returned to Brevo authenticated Domains page, reset kernel. STOP after this item.
  Real email delivery, quotas' existing notification settings remain untested;
  infrastructure-wide row not wholly complete. Monitoring item1 deferred by user.

## Brevo/Cloudinary Review Requested; UI Policy Stop - 2026-11-16

- User explicitly skips remaining-monitoring item1 (defer after opening), moves
  to item2, requests only Brevo and Cloudinary current readiness/usage/quota check.
  User offers to open Chrome tabs; no settings/billing/notification edits requested.
- Fresh Chrome inventory showed no Brevo/Cloudinary tabs. Ctrl+T action caused
  explicit Computer Use URL-confidence policy stop. No later UI input; kernel reset.
  Neither provider inspected yet; do not claim current quota/auth/delivery health.
  On user retry use user-opened provider tab with known URL rather than new blank tab.
- Keep review narrow. Stop after provider checks; no payment/backup/monitoring work.

## PostgreSQL Backup Availability Read-Only Check - 2026-11-16

- User authorized only backup date/status inspection then stop. Existing Chrome:
  Managed Databases -> flexdrive-prod-db b47a861f-f3e2-4af7-9d4d-6852d2de565d,
  green status,1GB/1vCPU/10GiB/PostgreSQL18/FRA1. Actions -> Restore from backup
  opens enabled Latest Transaction and PITR options, states7day transaction restore.
- PITR date dropdown includes Nov16(today),Nov15 and earlier daily options.
  Selected Nov16 in UNSUBMITTED form only; UI showed01:04:19/GMT+4 default.
  This is restore-point availability, NOT explicit full-backup completion timestamp
  or successful restore evidence. No standalone last-backup-success status exposed
  in these UI views. Do not claim restore tested or exact full-backup creation time.
- Cancelled form, confirmed dialog closed. NEVER clicked Restore to New Cluster;
  no paid cluster/job/restore/upgrade/DB/config changes. Kernel reset; stop here.

## Bank Scheduled Invocation Verified; Stop - 2026-11-16

- User authorized ONLY quick read-only last automatic bank job check then stop.
  DO Jobs shows successive green scheduled bog-payment-reconciliation executions
  around00:02/00:16/00:31/00:46 Tbilisi. Opened latest invocation
  13691d99-47ee-4dc3-99ad-81c89376d105: Success, Scheduled, Every15minutes
  (*/15 * * * *), start00:46:47/end00:46:52 Nov16 Asia/Tbilisi (5sec).
- Exact result resolved=0 pending=0 review=0 failed=0 skipped=0. Existing CKEditor
  warning only. No manual run/config/deploy/payment/DB action. Candidate recovery
  and email delivery remain untested; this closes first scheduled invocation gap.
- Computer Use kernel reset; stop here. Cleanup to remain manual per user request,
  no new cleanup cron authorized. Heartbeat/backup remain separate pending topics.

## Price Review Migration Applied In Production - 2026-11-16

- User reported deploying price code (local commit ef038fd feat:prices) and
  explicitly requested production migration; search issue FD-08-0007 deferred.
- Direct TLS1.3/read-only preflight found exactly catalog.0032 pending. Backed up
  product and migration/contenttype/permission rows, captured schema and62 table
  checksums in ignored tmp/measurements-20261015/price-migration-20261116/.
- Applied only catalog.0032 plus its one content type/four permissions in one
  transaction. All2214 products' original columns and59 original data tables
  preserved by checksums; only3 expected metadata tables changed. Review rows0,
  pending product flags0, all-app pending migrations0. Fresh read-only connection
  independently confirmed committed schema/migration. One-off helper removed.
- Existing95 equal-price Published products were NOT changed/backfilled; the
  currently stocked FD-08-0007 still needs user decision. Search/live admin UI and
  first real supplier change through the new queue remain unverified. No price,
  stock, order, payment, publication, provider API or storefront opening action.

## Production Published Price Audit; Read Only - 2026-11-16

- User stopped Computer Use and supplied production DB specifically for read-only
  published-price audit. Node kernel reset; direct PostgreSQL TLS1.3 / explicit
  REPEATABLE READ READ ONLY with read_only=on. No writes/migrations/provider calls.
- Snapshot00:13 Tbilisi:1979 Published,1300 customer-stock-positive. No below-cost,
  missing/nonpositive cost/sale, invalid old_price, missing company SKU or inactive
  category. All current sale prices match stored percentage arithmetic to cents.
-95 equal-cost products:94 have supplier/owned stock0; ONE currently sellable:
  product375 / CM-000404 / FD-08-0007, წინა გიტარა (LH), AJSparts,140→140 GEL,
  supplier stock23, customer available18. Do not change without user price decision.
- Two under10% positive markups (both no stock);23 at least200% (21 stocked), max525%.
  Screening flags aren't confirmed commercial errors. No market price comparison.
- Prepared0032 NOT applied. Existing pending flags default false: deploying alone
  does not block these95 equal prices; user must decide price/status/review handling
  before launch/restock. User owns push/deploy, then will request migration.
- docs/PRICE_AUDIT_2026-11-16.md records findings + financial verification checklist.
  Detailed product-only evidence in ignored tmp/measurements-20261015/price-audit-20261116/.
  No credentials stored. Keep new DB credentials out of docs/logs/output.

## Bank Job Configured And Verified; Stop Here - 2026-11-15

- User explicitly approved paid512MB bank job and failure-email notification in
  async answer: create and fully configure. Created exactly one
  bog-payment-reconciliation in backend app. Reused same web DB binding,14BOG,
  DATABASE_CONN_MAX_AGE and5META component ENV (21total), existing encrypted secrets.
  Original app fields preserved by parsed-spec comparison before upload. Native
  editor set_value inserted rather than replaced; corrupted UNSAVED draft was
  replaced through Upload File with validated YAML. No corrupted spec saved.
- Readiness deployment37edaf99-b69a-4c78-8b1f-0d95b825e582 Success/Live,
  logs Eligible payments in batch:0. No API calls,writes or emails.
- Real command deployment1f8c1484-16fe-48d3-8989-babbec6cb813 Success;
  exact log resolved=0 pending=0 review=0 failed=0 skipped=0.
  Command python manage.py reconcile_bog_payments --limit100 --min-age-minutes10
  --retry-minutes15 --max-seconds600 (actual argv contains spaces after flags).
- Final schedule */15 * * * *, optional timezone left default, job timeout12m.
  Final schedule deployment367ce7fc-5113-4a49-ac30-5d3489fcc0ab confirmed Live.
  Component reload showed exact cron and real command. First SCHEDULED bank
  invocation not observed yet; user asked urgent bounded verification then STOP.
- App-level Failed Job Invocation enabled with existing DO account email
  kenchoshvili.alexander1@gmail.com; saved and reload-confirmed alert in summary.
  Payment-specific alert support@flexdrive.ge remains global. No test alert/email.
- Cross new hourly invocation18:01:14 Success (green Jobs list),
  0c9ae1e6-4a34-42fa-a6d1-477bb2703c65. No extra supplier manual run.
- Safe final-job-result.json ignored under tmp/measurements-20261015/jobs-20261115/.
  Temporary encrypted-config upload YAML deleted; node kernel reset releases CUA.
  No source code, commit/push, new charge/refund/shipment or public opening.
  Real purchase/recovery-with-candidate, first bank scheduled run and missed-run
  heartbeat remain separate; do not call those tested. Stop, no next checklist task.

## Jobs Rollout Continuation; URL Policy Stop - 2026-11-15

- User asks complete BOG every15min and Cross hourly plus monthly cost. Cross
  command/schedule saved earlier; Activity now explicitly confirms Live config
  deployment Nov15 17:19:23. Latest inspected invocation00:01:35–00:01:53 Success,
  import applied,18sec, OLD daily/parity config. New hourly execution unverified.
- BOG wizard draft tab5 remains UNCREATED,512MB,$0.007/hr,dry-run POST_DEPLOY.
  Removed only invalid UNSAVED DATABASE_URL binding row. Current component ENV empty.
  Actual global keys35, backend47; clone/reuse14BOG+5META and correctDB safely.
  BOG_CLIENT_SECRET masked in editor; never copy masks or move secrets global.
- Last tab App Settings App Spec editor opened read-only, no spec edit/save.
  Native View raw click caused explicit URL-confidence policy stop. NO later UI
  inputs; node kernel reset. New user retry permits fresh inventory/continuation.
  Never create duplicate via both wizard/spec. No new bank job/payment/email/alert.
- New paid resource final create and new Failed job invocation notification need
  action-time confirmation per Computer Use confirmations[11]/[10]; not yet asked,
  prepare exact review before asking. Existing alerts deployment/domain only.
- 30day rounded-rate examples: Cross720runs,1min ~$0.22/5min ~$1.08;
  BOG2880runs,1min ~$0.34/5min ~$1.68. Runtime cost, not fixed12+5. Bank unmeasured.
  Full status docs/JOBS_ROLLOUT_2026-11-15.md; safe cross-last-execution.json ignored.
  Store remains CLOSED. Finish dryrun/scheduler/alerts/actualruns before completion.

## Jobs Setup In Progress; Cross Hourly Saved; BOG Draft Only - 2026-11-15

- User authorized full BOG reconciliation DO configuration + Cross Motors every
  hour (was alternate-day wrapper). Follow docs/JOBS_ROLLOUT_2026-11-15.md for exact
  remaining steps; do not call complete or create duplicate job blindly.
- Cross run command saved as direct committed bulk import/page1000/sample0/
  archive-missing. Cron saved0 * * * *, Asia/Tbilisi retained. Reload confirms both.
  Existing1GB/1sharedvCPU/1container plan unchanged. Last observed deployment was
  Building job; Success/Live and actual new job execution remain unverified. Alerts
  empty. Safe original/configured JSON in ignored tmp/measurements-20261015/jobs-20261115/.
- BOG new resource wizard DRAFT only: same repo/main/root/autodeploy off; name
  bog-payment-reconciliation, Job,512MB/1sharedvCPU/1container. UI $0.007/hr runtime,
  $0–$5/month range for NEW resource. First command reconcile_bog_payments --dry-run;
  trigger still default POST_DEPLOY, not real15minute scheduler yet. Added only
  DATABASE_URL=${flexdrive-prod-db.DATABASE_URL} binding; BOG/Brevo/app-env inheritance
  still to inspect. Local .env DATABASE_URL isn't prod, no remote connection used.
- No Add resources, no new paid job, dry-run, provider request or email performed.
  Need action-time cost approval before new-resource final Add (skill confirm11),
  new alert subscription also confirm10. Prepare full review first. After approval
  first readiness dry-run, then real command+*/15 schedule and actual run evidence.
- Payment problems already stored per-payment in admin + business Operations
  issue/checked_at, not a SupplierSyncReport for every payment batch. DO run history
  needed. Missed-run heartbeat still distinct from failed-job notification.
- Computer Use stopped on browser-URL confidence during Alt+Enter opening Cross
  settings in NEW tab. Outcome unknown, prior BOG draft expected to remain in old
  tab. No further input; node reset. New retry should inspect fresh tabs/state.
  Do not treat interruption as permanent blocker; never open storefront.

## Valid Preview SEO Protection Verified - 2026-11-15

- User generated/entered their preview code themselves and said entered. Existing
  Chrome displays full homepage with products and populated /catalog/. Inspected
  actual document responses in DevTools Network via Computer Use only: both200 OK,
  X-Robots-Tag=noindex,nofollow and Cache-Control=private,no-store. This completes
  prior missing authorized-preview check; anonymous preview form is separate.
- Independent cookie-free GET /catalog/ still holding/noindex; API status remains
  guard=true/public_open=false/preview_allowed=false. No code/cookie copied, no
  account login automation, new code generation, source/ENV/DB or public opening.
- DevTools closed, node kernel reset to release capture. Safe aggregate evidence
  valid-preview-result.json and anonymous-after-preview.json in ignored SEO folder.
  Canonical checklist/audit updated. Stop this SEO prep stage; next public opening
  and post-open URL/canonical/schema/sitemap/GSC checks require user's timing.
  Extra SEO content/photo/landing-page improvements remain deferred by user.

## SEO Production ENV Live; Closed Checks Passed - 2026-11-15

- User reported both source deployments, then authorized explained SEO rollout.
  DO source hashes match local: backend886ca82, frontendbbcb00c; both Healthy.
  Backend deployment cd3d11f4-2101-4792-bbea-bcb43ef4255f. New robots/text and XML
  responses prove frontend SEO source is active before indexing ENV change.
- In signed-in user Chrome, frontend app has0 app-level envs and9 component envs.
  SITE_URL=https://flexdrive.ge, INTERNAL_API_URL=https://api.flexdrive.ge/api and
  guard=true already correct. Changed ONLY NUXT_PUBLIC_ALLOW_INDEXING false→true,
  retained Run and build time scope.36 UI fields compared, only1 differs; reopened
  saved editor exactly matches all36. No secrets/credentials/other app/backend edit.
- Config deployment af1b30e3-acf9-41d1-86c3-1d3bdb25f4de Success / Live, Healthy.
  Post-deploy14 live GET/HEAD checks on real/starter domains pass: root/catalog/
  preview form200 noindex/no-store, robots text blocked, sitemap XML0 URLs. www308
  preserves /catalog?page=2. API guard=true/public_open=false. One earlier batch
  timed out; result-recording retry had all14 pass on first attempt.
- Full AUTHORIZED preview page remains untested live: current browser storefront
  tab is holding (no valid preview access). No code generated or public launch.
  User must enter valid preview code then agent can verify full-page response.
  Do not claim anonymous preview form test equals full preview catalog test.
- Source/ENV prep is done; post-open canonical/schema/indexing/GSC checks remain.
  Do not submit sitemap/open store or start deferred content/keyword/photo work.
  Docs updated; no new functional code/push/deploy needed. Safe ignored evidence:
  env-result.json, deployed-before-env.json, deployed-after-env.json in SEO folder.

## SEO Extras Deferred; User Deploying Prepared Code - 2026-11-15

- User explicitly deferred extra category copy/curated landing pages/guides and
  other growth improvements until later. Do not implement or reopen them now.
- User clarifies missing photos belong only to out-of-stock products, will add
  when restocked; almost all in-stock products have photos. This is user-reported,
  not agent-verified stock/image cross-check. Do not treat256 missing image rows
  as an immediate launch blocker or insist on another photo audit.
- User now owns push/deploy of prepared backend then frontend code. Next after
  their completion: verify both releases/live closed SEO resources, inspect DO
  frontend SEO ENV, prepare indexing flag only with new guard code deployed,
  maintain public_open=false and verify closed/preview/starter remain noindex.
  User owns final opening after payment; post-open sitemap/GSC checks stay pending.

## SEO CMS Saved And Inventory Reviewed; Deploy Needed - 2026-11-15

- User retry succeeded. Saved ONLY contact5/blogs3/catalog2 noindex=false; native
  admin confirmed exactly3 pages changed successfully. Full reload confirms all3
  unchecked;120 other AX editable values equal. Guard still true/public false,
  anonymous root holding/noindex. Current production robots/sitemap still holding
  HTML since new frontend source is not deployed. Never claim deployed fixes yet.
- Read-only admin exact filters: published products1981/noindex0; categories13/
  noindex0; nonempty canonical overrides0 in both. BlogPost3/noindex0. No extra
  catalog flags changed.256 of1981 published products have no ProductImage row;
  remaining images' accessibility/genuineness/alt not individually verified.
- Source/test status below remains valid. Front AGENTS handoff added via approved
  patch. docs/SEO_RELEASE_2026-11-15.md gives rollout: user BOTH pushes/deployments
  backend then frontend, no migration; only after verified release prepare indexing
  ENV true while keeping public_open=false and verify live closed/preview/starter.
  DO login user-owned; no production ENV/DNS/opening action performed.
- User must provide deployment completion next. Later post-open Search Console/
  Rich Results/mobile performance and real content/photo work remain. Preserve
  phone/address policy and no automatic OEM/SKU title changes. Evidence ignored
  in SEO folder: cms-result.json, after-cms-http.json, catalog-inventory.json.

## SEO Implementation Prepared; Previous CMS Save Unverified - 2026-11-15

- User now explicitly authorized the full sequential SEO plan; this supersedes
  the earlier assessment-only stop. Stop when their help is needed. Never open
  storefront; user owns both pushes/deployments and later launch/test purchase.
- Paired frontend SEO guard/host/private-path/strict ENV/robots/sitemap fixes,
  category H1/description and regression harness prepared.79 front tests, scoped
  ESLint/typecheck/production build pass. Built Nitro10 scenarios +4 outage checks
  pass, including runtime true/false, closed/preview/open/starter/reclosed.
- Backend Product.public_canonical_url now avoids duplicate FD public SKU on
  manual legacy slugs and rewrites only exact old paths. Regression fixtures/tests
  updated.48 backend tests pass,1 SQLite locking skip. No migration or DB edit.
- Production Pages: prepared ONLY contact5/blogs3/catalog2 SEO noindex unchecked.
  SAVE OUTCOME UNVERIFIED. Save was attempted but success/persistence not observed;
  user video PiP covered Save. Fresh AX still showed same list.120 other editable
  values identical; no blanket flags. Next turn FIRST inspect current saved state,
  do not blindly click Save or assume complete. main/about-us already unchecked;
  legal/help/private settings left as-is. Guard last confirmed true/public false.
- Computer Use stopped on browser-URL confidence policy; no further UI actions,
  node kernel reset to release capture. User new retry is needed. DO session also
  previously signed out; no production ENV inspected/changed, no commit/push/deploy.
- Full inventory/product/category flags/photos, actual ENV, deployed checks and
  post-opening Search Console/Rich Results/performance remain. See updated
  docs/SEO_PRELAUNCH_AUDIT_2026-11-15.md and canonical checklist. Don’t claim all SEO
  complete. Backend/frontend source deploy BEFORE enabling indexing ENV; public
  opening remains separate. Existing phone/address/OEM-title decisions preserved.

## SEO Prelaunch Audit Prepared; No Indexing Change - 2026-11-15

- User plans friend real test payment tonight, then public opening, with Monday
  Nov16 intended start; no reporting start-date configuration changed. Asked first
  for a clear SEO inventory/gaps/plan, including improvements. Prepared detailed
  docs/SEO_PRELAUNCH_AUDIT_2026-11-15.md, linked from canonical checklist.
- Read current paired code and prior SEO reports; user personally logged into
  production Django admin. Pages list read-only confirms catalog/blogs/contact
  SEO NOINDEX checked; main/about-us unchecked. No CMS/ENV/source/runtime edit.
- Eight anonymous GETs confirm launch false/guard true, holding200 noindex header
  and meta, www308 preserving path/query. robots.txt/sitemap.xml currently holding
  HTML due guard; starter hostname also200 holding/noindex, no root redirect.
- Identified prelaunch work: selected CMS flags, valid robots/XML responses under
  guard, host-based noindex/redirect for shared starter before global indexing,
  ENV/launch-switch coordination, live canonical/schema/sitemap URL validation and
  Search Console submission. Actual DO ENV not inspected (session signed out).
  Full production product/category/photo flags/counts and performance not audited.
- Existing39 scoped frontend SEO tests:33 pass/6 fail, all missing alias resolution
  of useProductGalleryPreload in old standalone test harness. Source module exists;
  do not claim production module missing or all tests green. Log+public HTTP JSON
  ignored under tmp/measurements-20261015/seo-prelaunch-20261115/. Helper removed.
- Frontend remains clean. Computer Use reset. Stop at assessment; do not start
  changes/indexing/public opening or unrelated tasks without next user direction.
  Preserve existing phone/address policy and no automatic OEM/SKU title decisions.

## GA4 Internal Traffic Filter Activated - 2026-11-15

- User explicitly authorized finishing internal traffic exclusion. In existing
  signed-in Chrome confirmed GA4 property538949234, account395725413, stream
  14944216860 / https://flexdrive.ge / G-CKQC30CKYJ (Development name retained).
- Existing single rule FlexDrive — სახლის ინტერნეტი uses exact IP equals and
  traffic_type=internal. Read current browser public IPv4 through api.ipify.org;
  it EXACTLY matches the previously user-supplied fixed home IP. No IP/rule edit.
  Prior actual GA4 collect request had tt=internal (2026-11-14 recorded check).
- Existing only filter Internal Traffic was Exclude / traffic_type exactly internal
  / Testing. Changed ONLY state to Active, saved, accepted Activate filter dialog.
  Final list shows Internal Traffic / Exclude / Active, verified after full reload.
  No new GTM version, scopes, credentials, source/ENV/DB/deployment or public opening.
- This excludes matching future processed analytics, not past data/DB orders or
  Meta events. Different internet/mobile/friend IP is not automatically excluded.
  Activation processing can lag; post-activation report/event delivery was not
  tested and no real purchase made. Stop after this item; kernel reset completed.

## Meta Domain Ownership Verified - 2026-11-15

- User authorized completing domain verification and personally logged into
  Namespace. Added flexdrive.ge to existing Meta business1761419678356905,
  domain asset1008682372284281. Chose DNS TXT verification.
- In existing cPanel Zone Editor added ONLY root TXT
  facebook-domain-verification=lxikzj6b34eksn4xpvr1lnzl8jdg3z, TTL14400.
  Zone rows31->32. Both authoritative ns1/ns2 independently confirm the new TXT;
  all31 query groups match before/after except root TXT addition and SOA serial.
  Original SPF/Brevo/root TXT, mail/web/API and Google ownership CNAME preserved.
- Clicked Meta Verify domain; green Verified status confirmed and survives reload.
  Keep this TXT permanently. No partner/person/asset permission grant, source/ENV,
  deployment or storefront opening. Facebook app publication is unchanged; real
  ordinary-user login test and Google branding remain separate. Stopped here.
- Safe evidence ignored under tmp/measurements-20261015/meta-domain-20261115/:
  before/after-ns1/ns2.namespace.life.json, comparison.json, verification-result.json.
  One-off DNS helper removed; Computer Use kernel reset to release capture.

## Meta Domains Read-Only Check: No Domains Added - 2026-11-15

- User requested Computer Use check only. In existing Chrome, opened business
  portfolio flexdrive.ge /1761419678356905, Settings -> Brand safety and suitability
  -> Domains. Page explicitly says No domains added; flexdrive.ge is not registered
  in this portfolio's Domains section and no Verified status is present.
- No Add/create/verify click, DNS/source/ENV/provider mutation or public opening.
  Domain addition/ownership verification remains pending, separate from completed
  business verification and Facebook app publication. Computer Use kernel reset.
- First previous turn ended at URL-detection policy stop; user's new retry worked.
  Do not treat that intermittent issue as a permanent access blocker.

## Facebook App Published Successfully - 2026-11-15

- After concrete Publish review, user explicitly authorized activating Facebook
  Login for other users and will ask a friend to test tomorrow. Clicked final
  Publish for Meta app1321658899670696. Initial spinner resolved after reload:
  Published status, Unpublish button and success modal explicitly confirm app
  was successfully published and is now available for public use. Dismissed Done.
- No new permissions/scopes, credentials, source/ENV/deploy or storefront-opening
  action. Public store remains closed under the existing launch guard. Friend
  must first get preview access in their own browser, then test Facebook login.
- Ordinary-user end-to-end login remains untested/deferred to the user. No claim
  publication alone proves login works. Google branding remains a separate item.
  Computer Use kernel reset to release capture session.

## Meta Business Verified; Publish Available Read-Only Check - 2026-11-15

- User supplied Meta success email and requested checking Publish only. Opened
  app1321658899670696 in existing signed-in Chrome. Dashboard shows green business
  verification, customization and testing requirements; app remains Unpublished.
- Publish page explicitly says all required app settings are complete and its
  final Publish button is enabled. Inspected Facebook Login use case: email and
  public_profile each show0 calls/Ready for testing; other permissions not added.
- Did not click final Publish, change settings/permissions or perform real login.
  This is availability/readiness evidence, not app publication or ordinary-user
  login success. Public storefront opening unchanged. Node Computer Use reset.

## Wingo References Handed To User; Next Google/Meta - 2026-11-15

- User will download Wingo prices/references in admin themselves and report any
  failure. Do not insist on checking Wingo now. ENV/account remains completed by
  user confirmation; reference/pricing item is user-owned, not agent-verified.
- Current next canonical configuration item is Google/Meta login external
  readiness: Google branding outcome/logo, Meta business review and subsequent
  Facebook app publication/review requirements. User only asked what comes next;
  no live inspection or new provider action authorized in this turn.

## Wingo Production ENV Closed By User Confirmation - 2026-11-15

- User explicitly confirms filling ALL previously instructed production Wingo ENV
  fields and considers that configuration resolved. Canonical checklist now marks
  Wingo production ENV/account complete on that confirmation; no new live audit.
- Next sequential item is Wingo production references/pricing: cities/locality
  mappings, services, current production tariff snapshot and storefront quote.
  Real shipment/status/cancellation/return tests remain separate later checklist
  work. Do not reopen completed ENV fields without a concrete new finding and do
  not skip this next item to Google/Meta or begin checks without user direction.

## Wingo Production Merchant ID Found - 2026-11-15

- User authorized continuing read-only discovery of the production merchant ID.
  Wingo profile's stored account ID/uid is
  b6972896-070a-4061-bf53-41b137f2c274. GET /api/v1/users/{id} returned200;
  id, business email and API key exactly match the signed-in FlexDrive account.
  This is the production WINGO_MERCHANT_USER_ID, not the historical TEST ID.
- Production API key works: GET orders returned200 with zero orders, and merchant
  tariffs returned200 with15 rows. No shipment/order was created, no provider
  profile/ENV/source/deployment changed. User owns entering the ID in backend ENV.
- Safe evidence: ignored tmp/measurements-20261015/wingo-production-20261115/
  lookup-result.json and profile-id-result.json; no credentials retained there.
  Wingo configuration stage remains incomplete: remaining production ENV values,
  production references/snapshot and real workflow still need separate verification.

## Wingo Production ENV Setup In Progress - 2026-11-14

- User reports entering the new production API key and is filling the remaining
  Wingo ENV fields. Do not mark the Wingo configuration stage complete yet; live
  production values/account identity/reference refresh remain unverified.
- At user's explicit request, read ONLY local ignored .env WINGO_MERCHANT_USER_ID
  and WINGO_ACCOUNT_MODE: local account remains test. No API key/password/phone
  or address printed. Internal merchant userId is distinct from dashboard
  username/password and public customerId; historical test ID came from GET orders.
- Explain PICKUP_TITLE is FLEXDRIVE, PICKUP_ADDRESS is the physical courier pickup
  location, PICKUP_PHONE is courier contact. Receipt/Terms contact policy unchanged.
  WEBHOOK_SECRET is optional for explicitly agreed HMAC signing; do not invent a
  value or clear an existing agreed secret. Public webhook URL already recorded.

## Receipt And Terms Items Closed By User Decision - 2026-11-14

- User explicitly instructed marking prelaunch items1(receipt) and2(public
  company information/Terms) complete. Their policy: receipt links to the website;
  website email/social channels are the intended contact methods. They do not
  want their detailed house/apartment address or phone displayed, avoid calls,
  and want automated service. Phone is intentionally hidden per their account.
- Canonical docs/PRELAUNCH_CHECKLIST_2026-11-14.md now checks both items complete
  by user decision. Do not reopen them, insist on address/phone, or reveal/change
  those fields without a new user request. No ENV/PDF/CMS/legal audit or source
  change was performed in this decision step. Prior pending notes are historical.
- Next sequential item is Wingo production ENV/account. Do not begin its review
  automatically; preserve the user's one-step-at-a-time workflow.

## Follow Canonical Prelaunch Checklist Sequentially - 2026-11-14

- User explicitly adopted docs/PRELAUNCH_CHECKLIST_2026-11-14.md as the canonical
  plan. Follow its first configuration item onward, slowly, mark actual completion,
  and stop after each item for user confirmation. Do not jump to another topic.
- Historical initial item (subsequently closed by user decision above): receipt seller address/phone necessity, discussion only. User
  explicitly requested no inspection now; do not inspect ENV/site/provider/legal
  sources in this step. They recall removing these ENV values because the store
  is online. Absence/printed result/fallback behavior/legal acceptability are not
  verified. Do not mark complete merely on that recollection or claim omission is
  legally harmless. Explain company registered address/contact vs our order PDF
  and bank receipt; agree next action before any check. Document status is pending.

## Categorized Prelaunch Checklist Prepared - 2026-11-14

- User requested a precise split of remaining ENV/config, manual real-world
  tests, automation/infrastructure readiness and useful business-panel gaps
  while they push the code. Prepared docs/PRELAUNCH_CHECKLIST_2026-11-14.md,
  linked from the companion cutover plan. Plan only; no source/runtime/provider
  action, deployment or public opening.
- Existing Operations already exposes payment issues, shipment/return/stock
  facts and supplier latest/last-success reports; do not call them unimplemented.
  Recommended unified daily attention summary, all-job heartbeat/run history,
  genuine source health/email delivery, concise infra alerts and future actual
  operating-cost view. These recommendations were NOT implemented/authorized
  as new features by this planning request. GA4/Meta/GSC work is already prepared.
- Differentiated launch essentials, feature-dependent public Facebook Login,
  before-ads event/dedup validation and later SEO/data/dashboard enhancements.
  Old provider/quota/job observations require current verification, not blind
  reconfiguration. Existing migrations/domain/callbacks/readers are not redone.
  User owns both pushes/deployments; next stage needs their step-by-step direction.

## Search Console Business Reporting Connected And Prepared - 2026-11-14

- User requested clear Search Console data inside their business panel. Added
  private /api/business/search-console/ using existing business auth/no-store/date
  contract, fixed sc-domain:flexdrive.ge and webmasters.readonly. Reuses validated
  GA4 reader key via with_scopes; GA4/customer Google OAuth credentials unchanged.
- Enabled Search Console API in FLEXDRIVE/flexdrive-494109 via user's Chrome.
  Existing property owner confirmed in Settings. Prepared Restricted reader grant,
  explained it when user asked, then user explicitly said "გასაგებია. დაამატე".
  Added only flexdrive-analytics-reader@flexdrive-494109.iam.gserviceaccount.com
  as Restricted; UI verified owner+reader/Restricted, 2 users. No new key/ENV/DNS.
- Actual reporting query now HTTP200; complete current/previous/daily/query/page
  reads all succeed with genuine empty finalized Nov1-11 data. position null,
  not0. Aggregate evidence ignored under tmp/measurements-20261015/search-console-20261114/.
  One-off helper removed. Computer Use via node_repl/sky; kernel reset after grant.
- Front BusinessSearchConsole in overview(compact)/users(full), separate explicit
  website-internal search label. Clicks/impressions/CTR/position with definitions,
  previous comparison, daily lazy chart/table, top50 queries/pages and limitations.
  Fixed PT days, final-only, conservative3day exclusion and16month retention;
  actual effective dates shown and comparison uses them. Separate source totals,
  no summing tables/averaging positions, no adding GSC clicks to GA4/orders.
-65 network-blocked backend tests +43 frontend report tests pass; typecheck,
  scoped ESLint and production build pass. New UI visual/mobile review after deploy
  remains; no dev server/rendering browser started. No sitemap/indexing/public-open,
  bank/provider mutation, tracking event, real purchase/ad, commit/push/deploy.
- User owns BOTH new pushes/deployments, backend first. No migration/ENV/key needed.
  Scope/rollout documented in docs/BUSINESS_SEARCH_CONSOLE.md. Existing Google
  Branding/Meta business reviews and launch checklist remain separate.

## Decision Reports Prepared Before Test Purchase - 2026-11-14

- User requested preparing missing decision analytics before the real test sale.
  Added private /api/business/decisions/{all|google|meta}/ with existing business
  auth/date validation/no-store. Fixed GA4 reader/property/production-host scope;
  new current/previous ecommerce totals, source+campaign purchases/revenue GEL,
  closed ordered view_item/add_to_cart/begin_checkout/purchase active-user funnel.
  Private business/admin/manager-fd events excluded. No ledger/event/DB writes.
- Independent cached Google core/funnel and current/previous Meta Ads reads, max3
  workers, bounded timeouts/backoff/dated stale snapshots. Existing Ads cache reused
  without social rereads. Meta action parsing additionally exposes link_click and
  landing_page_view, preserving purchase alias/fractional attribution handling.
- Paired frontend BusinessDecisionPanel on overview(compact)/users/marketing:
  comparison cards, sources/campaigns, ordered steps/drop-off, CPA/ROAS, campaign
  revenue and clear Georgian explanations/status times. Never mix GEL and USD,
  infer profit from ROAS, sum attributed sales into ledger, or divide by zero.
  Stale/incompatible comparisons suppressed; unmount/period change cancels reads.
-54 isolated network-blocked backend tests +36 frontend analytics/report tests,
  scoped ESLint/typecheck and production build pass. Existing CKEditor/staticfiles/
  Browserslist/Vue warnings only. No dev server/browser for this implementation.
- Actual read-only API check Nov1-14: Google ready/1session1user0purchase/1 source;
  funnel ready/valid empty; current/previous Ads valid empty USD/Asia-Tbilisi.
  Google v1alpha returned duplicate activeUsers headers in its empty response;
  parser supports exact shape, nonempty duplicate metrics require equal values.
  Regression covers ambiguous differing values. Nonempty live purchase/campaign
  and new UI desktop/mobile visual review remain after deployment/testing.
- No ENV/credential/permission/migration/production config, provider mutation,
  real payment, tracking event, ad, commit/push/deploy or public opening. User owns
  BOTH pushes/deployments, backend first; no new ENV/migration needed. See
  docs/BUSINESS_DECISION_REPORTS.md; ignored aggregate live-read evidence under
  tmp/measurements-20261015/business-decisions-20261114/. One-off helper removed.

## Business Analytics Production Read Verified - 2026-11-14

- User requested a quick Google/Meta dashboard coverage audit and a path for
  missing decision metrics, not implementation. Reviewed backend analytics.py/
  marketing.py and frontend BusinessUsers/BusinessMarketing plus their contracts.
- User personally logged into https://flexdrive.ge/business/users. Production
  Google report for Nov1-14 fetched12:51 Tbilisi:1 session,1 user,0 search/zero-result
  views; direct source1. Google connector and deployed UI work on the new domain.
- Production /business/marketing fetched12:52: Ads USD/Asia-Tbilisi, valid empty
  period ($0,0 impressions/clicks/purchases); Facebook3 followers/2 views/0
  interactions; Instagram1 follower/0 reach/views/interactions/posts. No displayed
  source errors. This proves reporting reads, not live Purchase event delivery.
- Existing UI has period filters, daily charts/tables, source/search tables,
  campaign results and Georgian summaries/status/update times. Missing priorities:
  ordered ecommerce journey/drop-off; source/campaign-attributed purchases/revenue;
  purchase CPA/ROAS and link/landing-page clicks; previous-period comparisons and
  concise action-oriented overview. Ad purchase value exists in the API contract
  but campaign table currently omits it. Do not mix USD spend and GEL revenue or
  add attributed purchases to financial ledger totals. No code/env/provider/DB
  changes, login automation, purchase or advertising action. CUA completed/reset.

## Pixel Connected To Existing Ad Account - 2026-11-14

- User requested connecting the existing advertising account now to prepare for
  later ads. In their Chrome, selected FlexDrive Web Pixel1020718363721235,
  owned by flexdrive.ge/business1761419678356905. Connect assets search by exact
  ad account1462913205812039 returned FlexDrive; selected only that account.
- Add succeeded: "Assigned business assets — 1 ad account has been added to the
  dataset." Connected assets visibly shows one connected asset, Ad account
  FlexDrive, with Disconnect control. No person/partner/token grant, campaign,
  ad publication, budget, payment, ENV/source/DB or storefront-opening action.
- Browser event delivery, direct CAPI Purchase and browser/server deduplication
  remain untested as previously deferred. CUA completed/reset. Stop after task.

## GTM And Pixel Domain Configuration Reviewed - 2026-11-14

- User requested GTM/Pixel checks after domain cutover, then selected settings-only
  when the browser blocked fbevents.js with ERR_BLOCKED_BY_CLIENT. Later resumed
  this exact review through their Chrome. Real payment/Purchase remains deferred.
- Live root after cookie acceptance loads GTM-MVNFL9TH and GA4 G-CKQC30CKYJ with
  HTTP200; actual page_view to google-analytics.com/g/collect returned204 with
  dl=https://flexdrive.ge/ and tt=internal. GTM workspace has0 pending changes.
  Added ONLY flexdrive.ge to diagnostics Monitored domains; saved table confirmed.
  Container diagnostics became Good; remaining advice is another administrator.
- GTM Meta Pixel Base uses1020718363721235 with PageView/Initialization-All Pages.
  Meta owner and dataset ID match. Current Traffic permissions has Create allow
  list, no configured domain restriction list. Connected assets explicitly says
  "You don't have any connected assets"; advertising account link remains needed.
  No Meta grants, credential generation, publishing or settings edits performed.
- After user personally signed into DO, read-only editors checked all37 app-level
  and47 backend-component key names. Component META_CAPI_ENABLED=true,
  META_PIXEL_ID=1020718363721235, access token configured/masked (never revealed),
  graph v25.0/timeout2. App-level FRONTEND_BASE_URL=https://flexdrive.ge and no
  CAPI override. Older Oct10 audit's missing-production-CAPI finding is historical.
  Meta's "Conversions API with Meta — Connection pending" is its separately
  offered connection and does not establish failure of our direct integration.
- No ENV values changed or saved/deployed. Editor closed, app Healthy, CUA
  completed/reset. Actual browser Pixel delivery, direct server Purchase and
  deduplication remain unverified. User asked to stop after this check. Plan rows
  D14/D16 updated. No bank/provider/DB/source operation, commit or push.

## Facebook Domain Settings Fixed; Business Verification Pending - 2026-11-14

- User authorized checking Facebook and correcting routine settings. Confirmed
  Meta app1321658899670696 matches backend FACEBOOK_APP_ID. Meta already allows
  https://flexdrive.ge/auth/facebook/callback; Client/Web OAuth, HTTPS and strict
  redirect mode enabled. Existing old/local redirects and permissions preserved.
- Changed ONLY backend component FACEBOOK_OAUTH_REDIRECT_URI to that root callback;
  all188 UI fields compared, exactly one value changed. Config deployment
  0d31c64a-0d55-450b-8336-3dd396a8bc72 is Success/Live, app Healthy.
- Meta Basic: privacy -> https://flexdrive.ge/privacy-policy; terms ->
  https://flexdrive.ge/terms; deletion instructions -> own privacy URL (was extra.ge).
  Exactly three fields changed, saved and reload-verified. Public privacy actually
  includes Facebook account/data deletion instructions. No callback type change.
- App remains unpublished; Publish disabled because business1761419678356905
  verification is Incomplete. Security Centre shows Verification for FLEXDRIVE,
  started Jul08, Pending submission. Continue opens intro requiring business
  name/address/phone/email/website, connection confirmation and possibly documents.
  Intro closed; no details entered, documents uploaded or verification submitted.
  email/public_profile are Ready for testing (0 API calls); real login not tested.
- No source/DB/credential/scope/role change, commit/push, bank/provider operation
  or public store opening. CUA completed/reset. Next Facebook stage needs actual
  business verification details/user involvement, then inspect testing/review/
  publication requirements and test ordinary-user login. Google real login still
  untested; branding/logo deferred to next day as recorded below.

## Google Callback Environment Fixed And Live - 2026-11-14

- User explicitly authorized fixing the one env after read-only check. Updated ONLY
  backend component GOOGLE_OAUTH_REDIRECT_URI to
  https://flexdrive.ge/auth/google/callback. Compared all188 UI fields before/after:
  exactly one value changed, all other values/scopes/encryption retained.
- Config deployment d0325823-7c6e-499a-86f1-161cdf17c960 is Success/Live, app Healthy.
  Existing Google OAuth client already allows this redirect and root origin; no
  Google client/credential/Facebook/source/DB changes. No user push/deploy needed.
  Real Google login not performed. CUA completed/reset and stopped as requested.

## Google Callback Read-Only Check - 2026-11-14

- User requested quick Google callback check only and stop before Facebook.
  Same OAuth client ID confirmed in DO backend component and Google FLEXDRIVE WEB.
  Google client already allows https://flexdrive.ge origin and
  https://flexdrive.ge/auth/google/callback redirect (old/local URIs retained).
- DO backend component GOOGLE_OAUTH_REDIRECT_URI STILL points to
  https://flexdrive-prod-front-pdzcv.ondigitalocean.app/auth/google/callback.
  Required next change is this one env to https://flexdrive.ge/auth/google/callback.
  User asked check only, so no edits/save/deploy/login attempt performed. Backend
  env editor closed without edits. Facebook/branding untouched. CUA completed/reset.

## Public Legal Pages Live And Google Domain Ownership Verified - 2026-11-14

- User confirmed both deployments. Anonymous live root/privacy-policy/terms return
  200; both documents contain full sections. Catalog still holding200/API403;
  launch guard true, public_open false, preview false. No-store/noindex preserved.
- Google Auth Branding Verify branding automated check rejected ONLY unverified
  homepage ownership and explicitly requires verifying ownership then waiting24h
  before retry. No false "fixed" confirmation/review request was submitted.
- Created Search Console Domain property flexdrive.ge under the same Google account
  as OAuth project. TXT save attempts failed/hung (first TTL mismatch, corrected
  attempts never published). Used Google's offered CNAME alternative successfully:
  saz7zcmidlok.flexdrive.ge -> gv-op4ax32ama2c5k.dv.googlehosted.com, TTL14400.
  Search Console displayed green "Ownership verified". KEEP this CNAME permanently.
- Both authoritative NS show the CNAME; all30 original DNS query groups identical
  except SOA serial, including original root TXT (NO Google TXT added), mail/web/API.
  Evidence in ignored tmp/measurements-20261015/api-domain-20261114/public-information/:
  live-check.json, google-before/after-*.json, google-dns-comparison.json,
  google-ownership-result.json. CUA completed/reset so frame removed.
- Clock observation after success:2026-11-14 00:33:08 UTC (04:33 Tbilisi). Next retry
  no earlier than2026-11-15 04:35 Asia/Tbilisi: Google Auth Platform -> Branding ->
  View issues -> I have fixed the issues -> Proceed; inspect outcome and only publish
  branding if approved/appropriate. Do not call ownership proof brand approval.
  Other Google callback/env/login/reCAPTCHA tasks remain untouched. Search Console
  sitemap/indexing/general SEO still deferred. Stop after this verification stage.

## Public Legal Pages For Google Branding Prepared - 2026-11-14

- User authorized preparing public information pages and proceeding toward Google
  brand verification while the shop stays closed. Prepared paired backend/frontend
  source changes only; user owns BOTH pushes/deployments, backend first. No migration.
- New safe-only api/launch/information/{privacy-policy|terms}/ projection exposes
  only enabled matching legal component text and matching policy_section/terms_section
  items, sanitized with existing CMS sanitizer. General CMS/catalog/auth APIs remain
  blocked. No unlock cookie or LaunchControl mutation. No policy text/DB/env edit.
- Front closed holding page describes FlexDrive and links both documents/contact.
  Only GET/HEAD exact legal paths render script-free HTML from the dedicated API;
  query params cannot select data; no auth/cookies forwarded for legal projection.
  Existing preview/public behavior, noindex, private/no-store and fail-closed remain.
-24 backend launch/legal/sanitization tests and18 front guard HTTP tests pass,
  plus scoped lint/typecheck/production build and built-Nitro local mock smoke.
  Evidence ignored in tmp/measurements-20261015/api-domain-20261114/public-information/.
  No production action,
  Google submission, browser session, commit or push occurred in this stage.
- Next: user deploys both, verify homepage/privacy/terms anonymously and shop still
  closed; then check Google brand-verification prerequisites (domain ownership,
  actual policy coverage/authorized domains) and submit when ready. Do not claim
  Google verification complete or start unrelated launch tasks.

## Google Branding Links Saved Only - 2026-11-14

- User explicitly requested one step at a time and stopping after this task.
  Scoped to Google Auth Platform Branding/App domain in project flexdrive-494109.
  Filled only three formerly empty URLs: https://flexdrive.ge,
  https://flexdrive.ge/privacy-policy, https://flexdrive.ge/terms.
  Native console displayed "Branding changes saved." and disabled Save afterward.
- flexdrive.ge already present in authorised domains; domain list/name/contact/logo
  unchanged. Console still says branding needs verification; Verify branding was
  not clicked. No callback/client/env/audience/scopes/login/reCAPTCHA action.
  Computer Use completed/reset. D07 partial progress recorded; STOP here pending
  user's confirmation, do not advance to another task automatically.

## Bank Domain Environment URLs Live - 2026-11-14

- User requested ONLY bank env review/fix through Computer Use, then stop; real
  payment explicitly deferred until tomorrow. Changed backend component only:
  BOG_FRONTEND_SUCCESS_URL=https://flexdrive.ge/checkout/payment/success and
  BOG_FRONTEND_FAIL_URL=https://flexdrive.ge/checkout/payment/fail.
- Callback already correct on api.flexdrive.ge/api/commerce/payments/bog/callback/.
  Reviewed other BOG component settings and app-level reconciliation alert email.
  All188 component UI fields compared: exactly two URL values changed; all other
  values/scopes/encryption preserved. No app-level edit, credential change, source,
  DB, bank/provider request or real transaction. Frontend result routes exist.
- Config deployment9123394c-ce5a-4669-8c2f-841a424f907b Success/Live, app Healthy.
  Evidence ignored in tmp/measurements-20261015/api-domain-20261114/bank-env-urls.json.
  Bank account restrictions and actual payment/callback/return flow remain untested.
  No user push/deploy needed. Computer Use completed/reset; do not start other tasks.

## API Subdomain Live - 2026-11-14

- User explicitly chose api.flexdrive.ge for the existing backend. Added external-DNS
  custom domain to DigitalOcean backend and one Namespace CNAME to the old backend
  starter hostname, TTL300. Both authoritative NS snapshots preserve all29 earlier
  query groups except SOA serial; mail/root/www records unchanged. API domain Active.
- Updated only backend app-level ALLOWED_HOSTS/CSRF_TRUSTED_ORIGINS/Wingo callback,
  backend component BOG_CALLBACK_PUBLIC_URL and frontend NUXT_INTERNAL_API_URL.
  Full before/after UI field comparisons preserve all other values/scopes/encryption.
  Old backend hostname stays allowed. Both config deployments completed; no source
  code, DB/migration, provider/bank call, commit/push or public opening.
- Admin is https://api.flexdrive.ge/manager-fd/ using the same account, fresh login
  on the new hostname. Launch control appends pages/launchcontrol/. API TLS validates
  on both ingress IPs; status200/guard true/public false, root403, login/static200,
  empty login CSRF POST200 verified. After frontend deployment, user's existing
  preview cookie opens homepage and populated catalog; unauthenticated guard remains.
- Front config deployment a4d121ce-2f43-40ef-96cb-922775b9bfe5 Success/Live;
  backend b96be326-851a-4708-845d-58beb6852a9c healthy. Evidence ignored under
  tmp/measurements-20261015/api-domain-20261114/. Plan updated in cutover docs.
  Provider account/callback operational checks, OAuth/BOG frontend URLs and other
  launch checklist items remain separate. Computer Use completed and reset.

## Launch Form Referrer Policy CSRF Fix Prepared - 2026-11-13

- User's repeated preview-code POST403 was caused by our launch admin response's
  Referrer-Policy:no-referrer. Native browser form POSTs then send Origin:null,
  which Django correctly rejects. The same header affected the front preview form.
  Earlier advice to reopen the page did not address this cause.
- Changed both pages to same-origin. Explicit CSRF token/origin verification stays
  active.18 backend launch tests and17 frontend HTTP/SSR/redirect tests pass,
  including secure rendered-form token submission/null-origin rejection and the
  front form response policy. Scoped ESLint passes. Isolated Chromium mocked HTTPS
  form test confirms old policy sends null Origin, fixed policy sends real origin.
- User owns BOTH source pushes/deployments. Real production code generation and
  entry must be rechecked after those deployments. No migration/env/DB changes.
  Storefront remains closed. CUA log inspection ended and reset.

## Restricted Domain Cutover And HTTPS Verified - 2026-11-13

- Added flexdrive.ge primary and www to the front DO app using external DNS.
  Root A now162.159.140.98/172.66.0.96 TTL300; www CNAME points directly to the
  starter front hostname TTL300. Both NS exact diffs verified, ignored evidence
  under tmp/measurements-20261015/domain-cutover-20261113/web-*.
- Removed root SPF +a, retained mx/mail IP. Four CalDAV/CardDAV SRVs now target
  cp4.de.namespace.life, the same136.243.25.146 server with verified TLS2080.
  The existing cpcontacts/cpcalendars hosts failed certificate verification.
 21 other query groups including MX/mail/DKIM/DMARC/Brevo preserved. User reported
  mail delivery before web cutover; postcutover mail flow still needs confirmation.
- Front component NUXT_PUBLIC_SITE_URL changed to https://flexdrive.ge only.
  Back app-level FRONTEND_BASE_URL changed, CORS/CSRF origins append root/www
  while retaining the starter. All37 app rows preserved except these3 values.
  New origins confirmed in live CORS headers. Config deployments saved in DO.
- Live root/preview200 private/no-store/noindex, API403 without code, www308
  preserves paths to root. Valid certificates verified on both ingress IPs for
  both names. Backend status enabled/closed/no-preview. public_open remainsFalse.
  Evidence production-domain-live.json. User owns real code creation/entry next.
- CUA ended/reset. Several earlier CUA URL-detection stops required new turns.
  Do not treat those as a permanent blocker. No new source change or push.
  Provider/bank/OAuth final account/runtime checks remain later work. Update
  docs reflect DNS/HTTPS completion. Do not publicly open without user direction.

## Production Launch Guard Applied, Frontend Holding Fix Pending - 2026-11-13

- User confirmed both deployments and supplied the production DB. Verified SSL
  identity, backup and rollback preview; applied only pages0085. Fresh read-only
  verification confirms61 original tables' schemas/data preserved, closed row,
  one migration/content type and four permissions added, zero pending migrations.
  Full logical backup/evidence is ignored under
  tmp/measurements-20261015/launch-access-20261113/production-*.
- Enabled paired runtime guard flags through DigitalOcean UI, preserving all
  original8 frontend/46 backend component env rows. Live backend status confirms
  enabled/closed/no-preview; direct API403 and admin login200 private/no-store.
  Front preview form200, but DO replaces our planned503 holding page with504
  (x-do-orig-status503). Fixed LOCAL frontend planned holding response to200,
  retaining no-store/noindex and all API/cookie guards. Genuine failures stay503.
- Follow-up17 frontend tests, scoped ESLint, typecheck, production build and built
  Nitro loopback smoke all pass, including dynamic open/close and outage denial.
- User owns frontend push/deploy for this small follow-up; recheck live holding
  page and real preview access afterward. WebDNS/custom domains/public opening,
  mail flow test and final provider settings remain pending. No bank/provider
  mutation. Public_open remainsFalse. CUA completed and reset to remove frame.

## Restricted Storefront And Launch Button Prepared - 2026-11-13

- User requested preparing the restricted domain cutover and evening public opening.
  Added pages.LaunchControl singleton and0085 migration with public_open defaultFalse.
  Superuser-only admin /manager-fd/pages/launchcontrol/ generates24h signed tester
  codes, revokes them, and has explicit CSRF-protected audited open/close buttons.
  Codes never enter DB/admin logs and do not grant user/admin/payment permissions.
- Backend guard protects direct API routes with the preview cookie. Existing admin
  authentication and exact registered BOG/Wingo POST callbacks retain their checks.
  New GET/HEAD /api/launch/status/ exposes only the access verdict. Missing state or
  DB failures deny access. Separate CMS caches cannot control public access.
- Paired frontend guards all storefront hostnames, provides the holding/code page,
  forwards preview cookies through SSR/API/OAuth, and forces private/no-store after
  SSR and streaming proxy responses. Strict same-origin form POST, bounded body,
  production Secure/HttpOnly/host-only/SameSite=Lax cookie,24h verification/revocation.
- Activation flags defaultFalse: backend STOREFRONT_ACCESS_GUARD_ENABLED and frontend
  NUXT_STOREFRONT_ACCESS_GUARD_ENABLED. Malformed activation cannot silently disable
  protection. Both deployments,0085 application and live gate checks precede webDNS.
  The final public opening then uses one DB button without another deployment.
- Verified221 backend tests in isolated network-blocked SQLite (162 launch/auth/
  business/Wingo/accounting +59 BOG separately),17 frontend HTTP/SSR/redirect tests,
  migration drift, Nuxt typecheck, scoped ESLint and production build. Built Nitro
  loopback smoke confirms two closed hostnames, secure-cookie access, API privacy,
  dynamic opening/closing and outage denial. Evidence is ignored under
  tmp/measurements-20261015/launch-access-20261113/.
- Local implementation is ready. No business DB migration, production env change,
  commit/push/deploy or webDNS cutover was performed in this implementation step.
  User's deployment workflow is the next handoff. Apply only pages0085 after the
  backend is deployed and the DB target/backup/pending list have been verified.
  Full rollout steps are in docs/STOREFRONT_LAUNCH_ACCESS.md.

## Domain Mail DNS Separated - 2026-11-13

- User explicitly authorized the two prepared mail DNS changes. Namespace confirmed
  mail IP136.243.25.146 and temporarily enabled full cPanel Zone Editor for this
  mail-only hosting package. Changed mail.flexdrive.ge from root-CNAME to A at that
  IP, then root MX to mail.flexdrive.ge/priority0; both TTL14400. cPanel success and
  exact28-row before/after comparison confirm only these two edits.
- Both authoritative ns1/ns2.namespace.life independently verify final mail A/MX.
  All26 other queried record groups match; SOA serial changed normally. DNS answer
  ordering normalized for TXT/NS comparison. Before/after JSON snapshots cover all
  28 editor records plus NS/SOA under ignored
  tmp/measurements-20261015/domain-cutover-20261113/.
- Root website A still136.243.25.146; actual inbound/outbound mail test remains.
  Temporary full DNS access is still needed for the coming website DNS edits.
  User owns support communication. CUA completed
  and js_reset clears the persistent yellow capture border.
- Current companion plan docs/FLEXDRIVE_GE_CUTOVER_2026-11-13.md. Original D01-D21
  audit remains outputs/production-cutover-audit-20261102/. Restricted-access gate
  must precede website DNS exposure, including direct hosting URLs/callback needs.

## Production Hood Courier Weights - 2026-11-13

- User authorized51kg for published actual hoods only. Reviewed seven exact hood
  names and applied a frozen73-ID allowlist. Hinges, locks, rods, moldings,
  brackets and six unpublished actual hoods remain unchanged.
- Old weights backed up; rollback preview, guarded transaction and independent
  read-only SSL postcommit verification passed. Only shipping_weight_kg changed;
  all2202 product rows otherwise match and61 table fingerprints excluding that
  field match. Prior31kg product updates are preserved. No app/deploy action.
- Evidence is ignored under
  tmp/measurements-20261015/production-hood-weights-20261113/.
  One-off helper removed and transient connection store cleared after verification.

## Production Bulky Product Courier Weights - 2026-11-13

- User authorized31kg for published doors/fenders/bumpers, explicitly including
  lower bumpers and excluding unpublished products/accessories. Reviewed names,
  SKUs/categories and ambiguous photos. Applied an exact257-ID allowlist:18 doors,
  128 fenders,111 bumpers.256 weights changed,1 was already31kg. Bumper corners,
  grilles, slides, moldings/brackets and draft/archived products remain excluded.
- Read-only SSL identity check, old-weight backup, full rollback preview, guarded
  single PostgreSQL transaction and fresh read-only postcommit verification passed.
  Only catalog_product.shipping_weight_kg changed; all2202 product rows otherwise
  match and61 table fingerprints excluding only that field match. No order,
  payment, price, inventory, application/env/provider or deployment action.
- Credential-free selection, photos, before-preview/before-apply weights and
  committed/postcommit evidence are ignored under
  tmp/measurements-20261015/production-courier-weights-20261113/.
  One-off helper removed and transient connection store cleared after verification.

## Local Wingo Reverse Demo Preparation - 2026-11-12

- User requested a fresh attempt: Order82/TEST-WINGO-20261112-03 is now the active
  reverse demo to submit manually. Previous Order81 was already created in Wingo
  as999-1000186/status1; left intact. Same TEST/local guards, backup, offline
  payload/admin-form validation and63-table preservation passed for new Order82.
  No provider/bank/inventory action. Evidence demo-03-created.json in the same
  ignored directory below. Never execute a real bank refund on either demo.
- User authorized one new LOCAL order for reverse-return testing: Order81,
  TEST-WINGO-20261112-02, bumper3kg/160+9=169 GEL. TEST key/snapshot and local
  SQLite identity verified; backup, rendered admin/prepare form and offline payload
  checks pass. Original data in all63 tables unchanged except one new Order/Item.
- No provider call/shipment, bank transaction/refund, stock decrement, production
  or application code change. User will submit via admin and ask Wingo to mark
  the test shipment delivered before panel reverse booking. No real bank refund
  or inventory receipt on this synthetic order. Evidence ignored under
  tmp/measurements-20261015/wingo-reverse-demo-20261112/.
- Earlier cancellation demo999-1000185 was subsequently verified by authenticated
  GET: canonical status10/Cancelled, no courier, matching frozen identity,
  updatedAt2026-11-12T13:04:03.330Z. This supersedes the earlier status1 observation
  for that shipment; public webhook delivery still untested. User owns manual sync.

## Second Local Wingo Cancellation Demo - 2026-11-12

- Provider asked user to repeat cancellation after investigating404. User authorized
  one new LOCAL demo: Order80, TEST-WINGO-20261112-01, bumper3kg/160+9=169 GEL.
  Verified TEST key/snapshot and SQLite identity; consistent backup before write.
  Rendered admin/prepare form and frozen payload pass; existing63 tables' original
  data unchanged except adding one Order/OrderItem. No WingoShipment created yet.
- Simulated paid only: no PaymentTransaction, real charge/refund, stock decrement,
  provider request, production/env/code/push/deploy action. User will submit via our
  admin, cancel via Wingo panel, then POST manual status check. No local callback URL.
  Evidence/backup ignored under tmp/measurements-20261015/wingo-demo-20261112/.
  Do not assume provider fix works until authenticated canonical status is verified.

## Wingo Uncertain Submission Admin Recovery - 2026-11-11

- User authorized fixing confusing submission warnings after the local demo POST
  created a provider order but lost its response. Admin now automatically attempts
  GET-only recovery after uncertain submission: max2x100 list rows and canonical
  detail,2/4s connect/read timeouts. Complete search, unique match and all frozen
  identity checks remain mandatory; manual recovery retains its10-page bound.
- Confirmed/recovered creation shows a green Georgian success message and existing
  label controls. Still-unverified creation shows explicit possible-created/no-resend
  wording plus a persistent admin recovery link. Known refusals remain retryable;
  normal success does not search. Concurrent verified recovery cannot show failure.
- All193 Wingo/CMS/return/migration tests pass on disposable SQLite with network
  blocked, including8 new regressions. Migration drift/whitespace pass. Backend
  only; no migration, frontend, business DB/env, real provider/bank operation,
  browser/server, commit/push/deploy. User owns backend push/deployment.

## Local Wingo Manual Demo Order - 2026-11-11

- User authorized creating one visible LOCAL test order, leaving provider submission
  to them. Created Order79, TEST-WINGO-20261111-01, one bumper/3kg,160+9=169 GEL.
  Payment is simulated as paid; NO PaymentTransaction/bank call, inventory decrement,
  provider submission or production write. Never execute a real bank refund for it.
- Verified SQLite identity, test key matches Desktop test-key file, TEST snapshot,
  payload without HTTP, actual rendered admin/send form and enabled submit button.
  Existing data in all63 tables unchanged except the one added Order/OrderItem.
  SQLite backup/evidence ignored under tmp/measurements-20261015/wingo-demo-20261111/.
  Local public webhook URL is empty; use manual tracking check for this demo.
- User subsequently submitted via admin: create call ended with unknown outcome,
  but GET proved exactly one matching TEST shipment999-1000184/status1. Used existing
  recover_submission with GET-only client after SQLite backup; identity verified,
  state created, booked fee9, label/tracking buttons verified, no duplicate POST.
  Original transport failure detail was not retained; exact cause unconfirmed.
- After user clicked cancellation in Wingo's panel, authenticated GET for the same
  shipment returns404 and complete orders list has94 instead of95 rows, with no
  matching ID/number/supplier ID. No canonical status10 was received. Panel may
  remove/hide cancelled orders; provider confirmation is needed. Do NOT interpret
  404/absence as verified cancellation or release refund/stock guards. These were
  GET-only observations; local shipment/payment/inventory were not changed.

## Wingo Production Migrations 0044/0045 Applied - 2026-11-11

- User confirmed both applications pushed/deployed and explicitly requested the
  production migrations. Verified the DigitalOcean database identity and SSL;
  only commerce0044 and0045 were pending. Old RedCap shipments and sync reports
  were empty; one old tariff snapshot was backed up before its table was removed.
- First preview stopped and rolled back on a JSON representation difference;
  normalized the read-only comparison, then a full rollback preview succeeded.
  Applied0044/0045 together in one guarded PostgreSQL transaction. Added the two
  nullable return/cancellation fields, removed only the three retired courier tables
  and their3 content types/12 permissions. Original values in60 retained data tables
  matched through the transaction; no old admin log entries referenced those types.
- A fresh read-only SSL connection independently verified both migration records,
  new columns, absence of retired tables/permissions and no pending migrations.
  All60 retained table fingerprints also matched the committed transaction.
  Evidence/backed-up retired tariff data is ignored in
  tmp/measurements-20261015/wingo-production-20261111/. Temporary scripts removed.
- No provider/bank/env action, app push/deploy, browser or public HTTP check.
  Real Wingo account credentials/reference refresh and live workflow verification
  remain separate. Prior production-pending notes below are historical.

## Wingo Reporting And Retired Courier Removal - 2026-11-10

- User explicitly authorized removing the retired courier after choosing Wingo's
  panel for cancellations/returns. Migrated shared stored courier facts, business
  operations/finance, accountant HTML and XLSX to WingoShipment and numeric statuses.
  Customer price/quote/buffer/booked price/difference remain separate; booking period,
  unknown-price handling and cancelled possible-charge review remain explicit.
  Private reverse tracking number appears in business shipments. Reads stay SELECT-only.
- Removed old client/reference/quote/booking/tracking/admin modules, commands,
  settings, templates, sync-report UI and obsolete provider-only transport tests.
  Preserved/transferred shared money/report tests to Wingo. New test runner is
  _qa/run_finance_tests.py; historical migrations and frozen payment decoders remain.
  Two legacy provider string checks/types remain read-only compatibility, no API.
  Supplier sync remains; Wingo uses existing webhook/manual checks, no invented cron.
- New0045 guards against nonempty old shipments BEFORE any DDL, then drops three
  retired tables and their content types/permissions. Local backup confirmed all
  three empty. Applied ONLY0045:62 remaining data tables verified against exact
  expected original rows;3 obsolete content types/12 permissions removed, no other
  schema/data changes. Evidence ignored in
  tmp/measurements-20261015/wingo-cleanup-20261110/. Unrelated business0001/catalog0031
  remain pending locally. Prior0044 already applied locally; production0044/0045 pending.
- Final185 Wingo/CMS/receipt/migration +283 bank/refund/report/business tests pass
  on disposable SQLite with network blocked.53 frontend business tests pass (changed
  six rerun with reverse-number assertion), typecheck/scoped ESLint/migration drift/
  whitespace pass. No browser/server, real bank/provider action or production/env
  mutation. User owns BOTH backend/frontend push/deploy. Do not push for them.
  Real panel-cancellation->GET/webhook verification remains operational work.
- Current setup/limits: docs/WINGO_REPORTING_CLEANUP.md. Removed old courier env
  keys are no longer consumed; deployed env/jobs were not inspected or modified.

## Wingo Platform Cancellation And Manual Reverse Returns - 2026-11-10

- User chose Wingo's own panel for cancellation and reverse booking and authorized
  our admin/financial cycle. No speculative cancel/reverse API or provider mutation.
- Authenticated exact canonical10 before physical dispatch records a verification
  timestamp and releases the existing pre-dispatch refund guard. Status4, unknown
  creation, stale/conflicting/foreign reads, failed checks, in-flight checks and
  unverified pending callbacks cannot release it. Picked/delivered goods still
  require a physical return. No automatic refund/order cancellation/stock action.
- Wingo return-start requires the panel-created NEW return number and explicit
  confirmation. Number is unique, immutable through the action, private and shown
  on order/return admin/search/history. Same-number replay is idempotent. Existing
  historical return cases/pending money terms remain valid without backfilling it.
- Actual return cost stays in the existing signed refund preview (blank initial
  Wingo cost, explicit0 allowed); no second expense ledger/source. Shared accounting
  now recognizes Wingo for allocations:110 paid /10 outbound /10 return =>90 customer
  refund, or110 merchant-pays with10 separate expense. Full booked-price/shipment
  reporting conversion and RedCap removal remain a later stage.
- New0044 adds only OrderReturn.wingo_return_tracking_number and WingoShipment.
  cancellation_verified_at. Applied locally after consistent SQLite backup:
  65 data tables' original column values unchanged,66 original tables retained.
  Unrelated pre-existing business0001/catalog0031 pending migrations untouched.
  Evidence ignored under tmp/measurements-20261015/wingo-platform-returns-20261110/.
- 184 network-blocked Wingo/CMS/return tests and340 financial regressions cover actual
  admin HTML, CSRF/permissions, verified cancellation,90/110 bank scenarios,
  accountant/business/XLSX parity and one stock receipt. Migration drift checked.
  See docs/WINGO_PLATFORM_RETURNS.md. No frontend/env/production/browser/server,
  real provider/bank action, commit/push/deploy. Production0044 awaits user deploy
  and explicit migration request; real panel-cancellation->GET10 still needs an
  operational check. Return labels/tracking remain in Wingo's panel.

## Wingo Public Copy Production Migrations Applied - 2026-11-10

- User explicitly requested production migrations after the push/deploy sequence.
  Read-only SSL preflight verified the supplied DigitalOcean target; exactly pages
  0083_wingo_delivery_choices_copy and0084_wingo_delivery_copy_complete were pending.
- Applied only those two data migrations in one guarded PostgreSQL transaction.
  Schema unchanged across64 tables. Four public CMS items21/22/23/112 changed only
  description/editor/updated_at; component5 changed only subtitle/updated_at.
  Two migration records added; all61 other data table fingerprints unchanged,
  including products/orders/payments and accepted order terms snapshots.
- Fresh read-only SSL verification at18:29:34 Tbilisi confirms commit, zero pending
  migrations and the exact same guards. Credential-free CMS before/after backups,
  fingerprints and verification are ignored in
  tmp/measurements-20261015/wingo-services-20261110/production-*-pages-0083-0084.json
  and production-pages-0083-0084-*.json. Production item IDs differ from local IDs;
  target identity was checked by content grouping/title, never assumed from local.
- No provider/bank/env/cache edit, app push/deploy, browser/server or public HTTP
  verification. Existing production CMS cache can retain old copy for its15min TTL.
  Earlier production-pending notes below are historical.

## Wingo Next Working Day Fast And Complete Public Copy - 2026-11-10

- User explicitly authorized fast remaining selectable after12:30 for next working
  day, weekend->Monday. Same-day remains workdays before12:30, provider cutoff13.
  Standard public estimate1–2 working days; region3–5. Summary no longer duplicates
  the card estimate. Backend price/service binding and delayed-bank snapshots remain.
- Fast booking now submits documented deliveryDate from the frozen schedule, also
  for12:30–13:00 early booking. Response date is verified in creation/recovery/GET;
  ignored/missing date leaves unknown and prevents duplicate POST. Expired frozen
  fast deadline still blocks; no silent date/price/payment change. No live POST.
- Added pages0084 after0083: prior update missed compact description timing variants.
  Updated description/editor/intros/FAQ/subtitle, preserved unrelated copy and accepted
  terms snapshots. Applied ONLY locally after backup:4 items/1 component changed,
  63 other tables unchanged; no old13/14 promise in public shipping CMS. Local content
  cache group invalidated. Production0083/0084 need user's deploy/request later.
- 162 Wingo/CMS +340 financial/courier tests and39 frontend checks pass; typecheck,
  scoped lint, migration drift and whitespace pass. Regression details and unrelated
  broad-pages fixture failures are documented in
  docs/WINGO_DELIVERY_CHOICES.md. No browser/server, production/env, provider/bank
  mutation, commit/push/deploy. Prior same-day-only fast notes below are historical.

## Wingo Standard And Fast Checkout Choices - 2026-11-10

- User authorized backend first then paired frontend; selected12:30 fast checkout
  cutoff with30min preparation. New WINGO_PREPARATION_MINUTES default30. Only true
  Tbilisi fastID2 uses fastTbilisi; other localities standardID1. Weekdays/UTC+4,
  processing/cutoff/weekends give estimates; late fast next-day remains unconfirmed
  and unavailable. Regional estimate3–5 working days, no invented exact date.
- Signedv4 quote binds service/price/location/weight/revision/schedule/expiry.
  Legacyv3 standard validation and v1-v3 paid-snapshot decoding preserved.
  Fast changes idempotency fingerprint; standard historical hash stays unchanged.
  Frozen service/deadline goes in existing Order JSON; no commerce schema migration.
  Booking passes saved1/2; overdue/missing fast deadline blocks, overdue standard
  requires explicit customer-agreement checkbox logged by admin. No automatic refund.
- Shared frontend BaseChoiceCard/native radio supports delivery and existing payment
  wrapper using current Tailwind tokens. Both checkouts show options/prices/estimates;
  summary/success/profile show saved service and actual delivery fee (fixed preexisting
  hardcoded free labels). Draft service only, synchronous race invalidation, relative
  server expiry, and no silent switch from expired fast to standard. Frontend is paired.
- New pages0083 updates only known legacy delivery timing copy, delivery subtitle
  and specific shipping FAQ. Accepted order terms remain frozen. Applied locally
  after backup:3 ContentItems/1 Component changed;63 other tables unchanged.
- 152 Wingo/CMS +340 prior financial/courier tests +2 shipping/terms endpoint tests
  pass on disposable SQLite with network disabled.37 relevant frontend tests,
  typecheck/scoped ESLint/migration drift/whitespace checked. No live viewport;
  user will review. No server/browser, real provider/bank action, production write,
  env edit, commit/push/deploy. Production pages0083 awaits user's deployment/request.
  See docs/WINGO_DELIVERY_CHOICES.md; prior standard-only notes are historical.

## Wingo Tracking Production Migration Applied - 2026-11-10

- User explicitly requested production0043 after discussing the runtime webhook
  URL. Verified the supplied DigitalOcean target over read-only SSL; only0043 pending.
- Applied0043_wingo_tracking in one guarded transaction: exactly nine tracking
  columns on commerce_wingoshipment. PostgreSQL18 also creates two expected
  NOT NULL metadata constraints for tracking_error/history. First strict preview
  rolled back on these additional constraints; verified them in an always-rollback
  preview, then committed with an exact allowlist. No application migration edit.
- All64 original table schemas checked: original columns/constraints/indexes
  unchanged. Original-column fingerprints of63 data tables match before/after,
  including a fresh read-only postcommit connection at03:35:02 Tbilisi. Pending0,
  shipment rows0; Wingo references/region/locality mappings remain0 as planned.
- No production env, provider/bank action, public webhook test, app change,
  browser/server, push/deploy performed. Real public callback activation/delivery
  still requires runtime/account setup and later operational verification.
  Credential-free evidence is ignored under
  tmp/measurements-20261015/wingo-tracking-20261110/production-0043-*.json and
  production-before-0043.json. Earlier production-pending notes are historical.

## Wingo Webhook And Canonical Tracking - 2026-11-10

- User authorized explaining/implementing the next status stage. Added private
  per-order HMAC URL in callback_url (WINGO_WEBHOOK_PUBLIC_URL), webhook receiver,
  canonical authenticated GET verification, Georgian admin check/history/pending.
  Optional agreed WINGO_WEBHOOK_SECRET enforces raw-body SHA256 HMAC when set.
  No new cron/worker/thread. Production booking requires public URL; TEST can
  operate locally with manual check. Public callback activation still awaits deploy.
- Exact resolved Wingo callback view is CSRF-exempt in custom API middleware;
  other paths remain protected. Incoming status/timestamp never authorizes a write.
  Provider identity/frozen request and current updatedAt/status are verified;
  short2/4s HTTP outside row locks,60s lease/CAS, bounded history and pending markers.
  Busy/failure returns503 for provider retries, not a false successful ack.
- Order status advances2=>processing,3/5/6/7=>shipped,9=>delivered only while paid
  and not returning/cancelled.4/8/10/11 require attention; no money/stock/cancel
  actions. Old/equal-conflicting/final-regressing responses cannot undo good state.
  Canonical9=>11 is recorded for review, without undoing delivered/payment state.
  Unknown creation can be resolved from a private callback's exact verified ID.
- 135 Wingo +8 existing CSRF +339 prior regressions pass on disposable SQLite,
  network blocked. Actual guest/profile detail/list/public APIs reflect new status;
  existing Nuxt badges/steps already support them. No frontend edit or live UI.
  Read-only existing TEST order + callback emulation in ephemeral memory succeeds;
  not an actual public provider push. No new provider order/status mutation/bank call.
- Applied local0043 after backup;65 tables' original column values unchanged.
  Production remains0042. No production env/DB/provider change, server/browser,
  push/deploy. User owns backend deployment and will request production0043 later.
  See docs/WINGO_TRACKING.md; real public delivery and recovery after exhausted
  Wingo retries need operational checking, with the manual button as fallback.

## Wingo Outbound Production Migration Applied - 2026-11-10

- User explicitly requested production migration0042. Read-only SSL preflight
  verified the previously supplied DigitalOcean target and only0042 pending.
- Applied commerce0042_wingo_outbound_shipment in one guarded PostgreSQL
  transaction. Created only commerce_wingoshipment and its normal content type
  (no permissions, per model). All63 pre-existing table schemas and server-side
  fingerprints of60 original data tables remained identical.
- Fresh read-only SSL connection confirms commit at02:57:44 Tbilisi, zero pending
  migrations, valid constraints, new shipment rows0 and original data unchanged.
  Wingo references/mappings remain empty as planned; production runtime credentials
  and later reference refresh are still separate. No provider/bank/env operation,
  app change, server/browser start, push or deployment performed by agent.
- Credential-free preflight/schema/fingerprint/postcommit evidence is ignored in
  tmp/measurements-20261015/wingo-outbound-20261110/production-0042-*.json and
  production-before-0042.json. Earlier stage3 production-pending notes are historical.

## Wingo Manual Outbound And Labels - 2026-11-10

- User authorized backend-only stage3: paid-order manual booking, Georgian prepare
  form with package count1 and explicit prepared confirmation, standard type1/COD0,
  saved provider ID/number/fee/state and private A4/small PDF proxy. Nuxt untouched.
- New0042 WingoShipment freezes request/account/UUID before network outside locks.
  One order lock/attempt prevents duplicate POSTs. Only documented validation/auth
  refusals allow retry; timeout/invalid/foreign/ambiguous success stays blocked.
  Recovery reads max10x100 unfiltered pages (provider ignores search filters),
  requires exactly one supplier match and validates GET detail against frozen data.
  Late replies cannot overwrite a recovered result; unknown never auto-expires.
- Booking does not change order/payment/stock/charged tariff. Actual fee remains
  separate, nullable and discrepancy-labelled. Shared local courier guard blocks
  pre-dispatch refund/stock receipt for active/unknown Wingo while preserving
  historical RedCap and received-customer-return behavior. No bank logic rewrite.
- 94 Wingo tests plus339 prior regressions pass on disposable SQLite with network
  blocked. Includes actual admin HTML, CSRF/perms, PDF/privacy, duplicate/race/recovery
  and bank guard checks. Migration drift/whitespace pass. Read-only live check on
  an EXISTING TEST order validates detail and both PDFs; no new live POST/order.
- Local0042 applied after backup;62 pre-existing tables' data unchanged. Local
  ignored .env adds TEST merchant ID and user-approved pickup name/address/phone;
  restart backend to load. Production unchanged: user owns push/deploy, then must
  request0042 separately. No browser/server, bank/provider mutation, push/deploy.
- Tracking/webhook/cancel/reverse returns and Wingo financial-report integration
  remain later stages. Cancellation API contract still unresolved; active booking
  guard has no manual-clear bypass. docs/WINGO_OUTBOUND.md describes limits/rollout.

## Wingo Checkout Production Migration Applied - 2026-11-10

- User confirmed backend deployment and authorized the previously agreed0041.
  Read-only SSL preflight verified the correct DigitalOcean production target and
  only commerce0041_wingo_checkout_locations pending after0040.
- Applied exactly0041 in one guarded PostgreSQL transaction: two mapping tables,
  Order.delivery_provider_data JSONB default{}, and snapshot-based mapping backfill.
  All61 pre-existing schemas match except that authorized new column; original
  columns/rows in25 commerce/product tables have identical server-side fingerprints.
- Fresh read-only connection confirms commit/tables/field at01:46:51 Tbilisi.
  Production references remain empty as planned; mapping rows are0/0. User will
  attach real Wingo credentials and refresh references later. No env/provider/
  bank change, reference import, commit/push or app deployment performed by agent.
  Frontend deployment can now proceed. Credential-free evidence is ignored in
  tmp/measurements-20261015/wingo-checkout-20261110/production-0041-*.json.

## Wingo Standard Checkout Backend Then Frontend - 2026-11-10

- User authorized the next paired step, backend first, then frontend using existing
  reusable components/Tailwind. ONLY standard Wingo type1 is allowed; no customer
  service choice/date grid/new buffer. Product shipping weights remain operator-owned.
- Active delivery_quotes now uses Wingo/local tariffs. Stable numeric WingoRegion/
  WingoLocality mappings bridge string provider IDs; refresh updates mappings and
  snapshot atomically without reusing IDs. Availability flags are separate from
  weekdays; orders are not blocked just because today isn't a delivery weekday.
- v3 signed quotes bind source/items/raw weights/rounded total/locality/revision/
  standard price. Both cart/buy-now payments freeze price and external IDs; bank
  confirmation decodes without current references. Legacy v1/v2 decoding retained
  in delivery_quote_data.py. New private Order.delivery_provider_data stores only
  four booking reference values, not included in public serializers.
- New0041_wingo_checkout_locations creates two mappings and order JSON field,
  backfills an existing snapshot without HTTP. Applied ONLY to local SQLite after
  backup;60 pre-existing tables' original values verified unchanged;12/2865 mappings.
  Production remains at0040; user owns push/deploy and will request0041 separately.
- Paired frontend uses two existing searchable BaseSelects in the shared checkout,
  canonical city names, request-ID/sync invalidation, safe draft provider marker.
  Old courier draft contacts/address survive; overlapping location IDs are cleared.
- 52 Wingo tests and337 prior regressions pass on disposable SQLite with network
  blocked;52 frontend tests, typecheck, scoped lint and migration drift pass.
  No browser/server, provider/bank call, production DB/env, commit/push/deploy.
  Booking/PDF/webhook/status/cancel/returns and Wingo financial reporting remain
  future stages. See docs/WINGO_CHECKOUT.md; earlier phase1 limits are historical.

## Wingo Phase 1 Production Migration Applied - 2026-11-10

- After the user reported pushing and explicitly requested production migration,
  verified the previously supplied DigitalOcean PostgreSQL target over SSL with a
  read-only preflight. Only commerce0040_wingo_reference_data was pending.
- Applied exactly0040 in one guarded PostgreSQL transaction. Created only
  commerce_wingoreferencedata and standard content-type/four permission records.
  All60 pre-existing table schemas and server-side fingerprints of24 existing
  commerce/product tables remain identical. New Wingo snapshot table is empty.
- A fresh read-only connection verified the committed migration/table/permissions
  at00:58:58 Tbilisi. Credential-free preflight/schema/fingerprint/result evidence
  remains ignored in tmp/measurements-20261015/wingo-phase1-20261110/.
- No production Wingo env edit, reference import, booking, provider action,
  application push/deploy, or browser/server action. Runtime Wingo configuration
  and initial admin reference refresh are still needed to populate that table.

## Wingo Phase 1 Local Admin Preparation - 2026-11-10

- User requested local admin verification and reserved production migration until
  their own push/deployment. Verified default database is workspace db.sqlite3.
  Local pending0037-0039 were prerequisites; applied0037-0040 after a consistent
  SQLite backup. All original columns/rows in56 pre-existing business tables match
  the backup;0038 adds only its two expected order metadata columns plus new tables.
- Configured only local ignored .env WINGO_API_KEY/BASE_URL/ACCOUNT_MODE=test from
  the user-provided Desktop key, never printed it. Existing running Django process
  needs restart to read these env settings. Loaded12 regions/2865 localities/15
  test tariffs with reference-only GETs into this local database. No provider action.
- Backup and local verification remain ignored in
  tmp/measurements-20261015/wingo-phase1-20261110/. No production DB/env change,
  server/browser restart, commit, push or deployment. User owns push/deployment;
  production migration must wait until they confirm the deployed backend is ready.

## Wingo Phase 1 References And Admin Only - 2026-11-10

- User authorized ONLY phase 1: reference-only Wingo client, atomic private
  WingoReferenceData snapshot, manual refresh and read-only Georgian tariff admin.
  New migration0040_wingo_reference_data creates the singleton table only.
  WINGO_API_KEY/BASE_URL/ACCOUNT_MODE and HTTP timeouts are backend runtime settings;
  default mode is test, key empty. Account mode is an operator label, not API identity.
- Stores exact external IDs, detailed locality weekdays/active/operational and
  nullable address requirement, weight ranges, both delivery types and five prices.
  Full locality/weight/tariff cross-checks precede one transaction. Failed or stale
  refresh cannot overwrite the previous data/success time. No network under locks.
  Admin GET is local-only; refresh requires change permission, POST and CSRF.
  No Save/Add/Delete on snapshot. Secrets/provider raw errors are not persisted.
- 34 new tests and all337 prior courier/payment/refund/report regressions pass on
  disposable SQLite with network blocked; migration drift passes. Captured full
  references also validate. Live check used16 reference-only GETs and disposable
  in-memory SQLite:12 regions/2865 localities/15 bands/2 services, tariff HTML passes.
  Credential-free evidence is ignored under tmp/measurements-20261015/wingo-phase1-20261110/.
- Active checkout/provider, RedCap paths/admin, frontend, quotes, product weights,
  booking/PDF/status/webhook/cancel/return/refund and finances are unchanged.
  Delivery type/cutoff remains undecided. Future stages need separate authorization.
  No business DB migration/write, env/scheduler/server/browser/provider mutation,
  booking, commit/push/deploy. Backend deployment, runtime configuration, migration
  and initial manual refresh are still needed. See docs/WINGO_PHASE1.md.

## Separate Outbound And Return Delivery Deductions - 2026-11-07

- User authorized the admin customer-pays choice to deduct both paid outbound
  delivery and actual return shipping: total110/delivery10/return10 refunds90;
  merchant-pays refunds110 and separately records return expense10. Uses frozen
  Order.delivery_price including any paid buffer, never today's/booked tariff.
  No new customer-facing fee instructions; existing public refund amount stays
  accurate. Existing agreement/reason and explicit signed bank preview remain.
- Version2 settlement freezes both fees independently. Version1 historical and
  pending requests retain their original amounts, UUIDs and terms. Outbound-only
  deductions use the partial-bank endpoint even when return expense is zero.
  Actual bank/provider actions, production writes and return booking are excluded.
- Shared allocation reverses goods fully and only the refunded delivery amount;
  retained_delivery_fee is informational within net delivery, never extra income
  or another courier expense. Accountant HTML/XLSX and business finance/operations
  separate both fees. Expense remains once on first-attempt date, retention on
  bank-confirmation date. SKU filtering excludes all order-wide fee amounts.
- 337 backend tests pass on disposable SQLite with network blocked, including15
  new calculation/admin/bank/history/cross-month/HTML/XLSX/public API regressions.
  52 relevant frontend tests pass after the user-authorized checkout test update:
  removed obsolete text assertions and checked all five zones, selected values
  and separate destination inputs. Checkout application code unchanged.
  Typecheck, scoped ESLint and migration drift also pass.
- Requires paired backend/frontend deployment; no new migration. No browser,
  server, DB/env/scheduler/provider change, refund, commit, push or deploy.
  Pre-existing frontend docs/HOMEPAGE_FAQ.md edits were preserved.

## RedCap Business Panel And Shared Reporting - 2026-11-03

- User authorized the six-point business-panel plan. Unified finance replaces
  separate internal-Tbilisi UI; zero buffer card stays hidden. Checkout tariff,
  customer delivery, buffer, booked RedCap price and discrepancy are separate.
  Bookings use submitted_at; unsent requests are excluded, missing price stays
  unknown, cancellations are excluded with explicit possible-charge review.
  courier_payable is a historical private API key, NOT an invoice balance.
- Shared commerce/courier_reporting.py feeds business, accountant and Excel;
  shared commerce/return_costs.py records one expense per received return from
  the FIRST frozen refund attempt, independently of bank result. Rejected/unknown
  attempts retain the expense in its first month; changed-cost retries reject.
  Confirmed retained return fees remain on bank-refund date. Unknown costs stay
  unknown. Informational per-refund costs/booked prices are never added twice.
- Operations adds paginated shipment filters, tracking/check time, sanitized
  price/state warnings and return money details. Payment error_code now enters
  attention even after confirmed refund. Report refresh is SELECT-only with no
  provider calls; last saved sync report does not prove scheduler activation.
- Accountant and XLSX show informational booking price/difference and separate
  booking/expense period totals. Excel has independent cost and booking sheets;
  SKU filtering excludes order-wide fee sheets. No invoice-payment ledger added.
- 322 backend tests pass on disposable SQLite with network blocked, including
  booking-month separation, unknown/cancelled/mismatched prices, rejected retries,
  cross-month cash/expense, actual accountant HTML/XLSX parity, privacy and bounded
  queries. 51 frontend tests pass, including actual new Vue components, filters,
  pagination and buffer/missing-price states. Typecheck, scoped ESLint, migration
  drift and whitespace pass. No browser/viewport/live-provider verification.
- Requires paired backend/frontend deployment; no new schema migration beyond
  prior pending0039. No business DB/env/scheduler/provider write, server/browser
  start, commit, push or deployment. docs/REDCAP_INTEGRATION.md has the limits.

## Whole Order Return With Agreed Partial Cash Refund - 2026-11-03

- User authorized extending the existing Georgian refund form: after receipt of
  all customer-returned goods, record return-delivery payer/cost and agreed reason.
  Server-signed preview precedes the explicit amount-bearing bank action. Paid100,
  customer return fee10 means refund90; merchant-pays means refund100/cost10.
- Frozen refund_request.settlement preserves original order total and separates
  cash refund, retained return fee and operator-recorded return-delivery expense.
  BOG uses the same refund endpoint with amount for partial refunds. Only matched
  verified final evidence completes it. Duplicate/unknown retries retain UUID/key
  and terms; late responses cannot undo confirmed money, stock receipt is once.
  Unplanned/additional external refunds remain manual-review cases.
- Accountant HTML/Excel and business finance reverse all returned goods, separate
  fee/expense from product profit, preserve unknown historical return costs and
  exclude order-level fees under SKU filtering. Customer profile/list, guest
  lookup and public order summary show confirmed amounts; pending/rejected are
  distinct. No partial item/quantity returns or automatic RedCap reverse booking.
- Final314 backend tests pass on disposable in-memory SQLite with network blocked;
  33 paired frontend tests, Nuxt typecheck, scoped ESLint, migration drift and
  whitespace checks pass. Browser/viewport and live bank checks were not performed.
- Needs backend/frontend deployment and new0039_order_partial_refund_status
  migration. No business database migration/write, actual refund/courier action,
  env edit, server/browser launch, commit, push or deployment performed here.
  docs/REDCAP_INTEGRATION.md records operational limits and rollout.

## Compact Product Compatibility UI In Paired Frontend - 2026-10-28

- User authorized the paired frontend to replace separate large fitment cards
  with a compact model/year table in Specifications, removing repeated generated
  vehicle/generation rows there while retaining legacy fallback and useful notes.
  Follow-up keeps labels/values side by side on mobile too; fixed responsive
  first columns align both sections and keep years near model names, with text
  wrapping. No backend/data/API/SEO logic change.
- Nine actual component/page SSR tests, frontend typecheck, scoped ESLint and
  whitespace checks pass. User explicitly will perform real viewport review:
  no server or browser started. This UI needs frontend deployment; the separate
  multiple-fitment SEO/suggestion change below still needs backend deployment.

## Multiple Fitments In Automatic SEO And Search Suggestions - 2026-10-28

- User authorized SEO first, then header search suggestions, to display all saved
  model/year compatibilities on one product. Automatic SEO now lists every active
  model and its exact ranges; suggestions return all labels in the existing
  fitment_summary string, including when the query matches only one model.
- Shared grouping de-duplicates engine variants of the same model/range, preserves
  gaps and separate model ranges, orders deterministically and has no 2/4-model
  limit. Existing single-range title/summary formats, manual SEO title overrides,
  manufacturer/side handling, URLs, SKU privacy and suggestion ranking/limit stay.
- Nine new regressions plus updated multi-fitment expectations cover four models,
  multiple makes, gaps/engines, active visibility, either-model queries, zero extra
  prefetch queries and real admin additions surviving both mocked CM import paths.
  Final 155 focused SEO/fitment/search/header/refinement/performance/internal-SKU
  tests pass on disposable in-memory SQLite with network disabled. Python parse
  and whitespace checks pass.
- Backend deployment is required; no migration or product data rewrite. Paired
  desktop/mobile HeaderSearch already wraps the summary in scrollable result
  panels; frontend code unchanged. No business DB/provider/env edit, server or
  browser start, push/deploy or live HTTP verification. docs/CATALOG_SEARCH.md.

## Final 13 Published Fitment Year Ranges Completed - 2026-10-28

- User authorized all 13 filled E/F ranges from Desktop/
  FlexDrive_13_Products_Years_2026-10-27 (1).xlsx, SHA256
  2003ae4912bb6003fc82392f9d75e0b59a4725e1c5d9da2df9e0d66685bc60b9.
  All 13 original IDs, supplier/company codes, active make/model/category,
  Published status and prior single years rechecked on fresh production data.
  Every supplied start/end is valid and different; user-entered ranges are exact.
- Same existing fitment/admin functions previewed on isolated SQLite, then one
  guarded production transaction updated 13 fitment ranges/notes, short/full/SEO
  descriptions, 26 generated specs and both name/fitment protection flags.
  Names did not change. Normal updated_at values changed on affected rows.
- Independent READ ONLY verification at 01:04:13 Tbilisi on 2026-10-28 confirms
  all 13; exactly ZERO Published single-year products remain. All categories
  were active. 2178 untargeted products, all other target fields (including
  prices/markup, stock, status, codes, OEM, slugs), untargeted fitments/specs and
  29 other catalog/commerce tables unchanged. Current total products: 2191.
  Fresh-data automatic SEO titles and all related content/protection match preview.
- Efficient target-only reads/backups were used (13 products, 13 fitments,
  66 existing specs; about 100 KB preflight). Untargeted data was fingerprinted
  inside PostgreSQL with one batched query; no full catalog download. This is the
  preferred method for future small imports, following the user's speed feedback.
- No source workbook, local business DB, application/schema/env, supplier/provider,
  migration, server/browser, push or deployment change. No deployed HTTP check.
  Removed 13 temporary helpers/data files after success. Credential-free targeted
  before/after backups, approved inputs/plan and verification remain in ignored
  tmp/measurements-20261015/production-years-13-20261028/
  year-transfer-13-backup-and-verification.zip, with completion.json beside it.
  The Desktop 13- and 52-product pending workbooks are now historical snapshots.

## Another 39 Production Fitment Year Ranges Completed - 2026-10-27

- User authorized exactly 39 valid ranges from Desktop/ფლექს.xlsx, SHA256
  accc7b3ae77a7278a2de90fc7ac4da810e3963919d065ec8800151f41f4a0b47,
  from the previously reviewed 52 Published single-year products. Fresh preflight
  reconfirmed both codes, publication, active vehicle/category and existing years.
- Same existing fitment/admin text functions ran on a disposable SQLite clone
  before one guarded production transaction. Updated 39 fitment ranges/notes,
  short/full/SEO descriptions, 78 generated specs and both name/fitment protection
  flags; names did not change. Normal updated_at values changed on affected rows.
- Independent READ ONLY verification at 18:43:52 Tbilisi confirms all 39, 2146
  untargeted products (including the prior 1226), all other product fields and
  29 other catalog/commerce tables unchanged. Exact target full values plus
  database full-row hashes verified; current-data automatic SEO titles and related
  content also match the preview. No deployed HTTP/browser check. Totals unchanged:
  2185 products, 1981 Published; exactly 13 Published single-year products remain.
- Remaining 13: 9 malformed/reversed ranges (including Mercedes FD-03-0503 with
  2016-20219), 3 equal endpoints and absent BMW X7 FD-03-0647. New Desktop file
  FlexDrive_13_Products_Years_2026-10-27.xlsx contains these exact 13, with blank
  yellow E/F start/end input cells. All 12 columns, 13 identities, 26 blanks and
  visual layout verified. The earlier Desktop 52-product file is historical.
- Source workbooks and local business DB preserved; no application/schema/env
  change, supplier/provider call, migration, server/browser start, push or deploy.
  Removed 23 temporary helper/preview files after success. Credential-free exact
  before/after backups, approved plan, source review and workbook verification
  remain in ignored tmp/measurements-20261015/production-years-39-20261027/
  year-transfer-39-backup-and-verification.zip, with completion.json beside it.

## Production Fitment Years Completed From Workbook - 2026-10-27

- User authorized the 1226 Published single-year products with valid full ranges
  in the supplied updated Desktop price workbook (SHA256
  fd0b45b0fdd979190ac2801218a17bba1b138eb1b2da4cdeef42d949d6edfdb7).
  Both supplier/company codes, active make/model/category and existing years
  rechecked on fresh production data. Already-ranged products, Drafts/Archived
  and the reviewed 52 exceptions were excluded.
- Existing corrected_notes/year_replacements/replace_years and admin description/
  spec regeneration ran first on a disposable in-memory catalog clone. One guarded
  production transaction then applied those exact values: 1226 fitment ranges and
  notes, short/full/SEO descriptions, 2452 generation/vehicle specs and both manual
  name/fitment protection flags. Only 2 names contained old short year tokens and
  changed. Normal updated_at values changed on these affected rows.
- Separate READ ONLY verification at 17:52:30 Tbilisi confirms all 1226, all other
  fields (prices/markups, stock, status, SKUs, OEM, slugs), 959 untargeted products
  and 29 other catalog/commerce tables unchanged. Total 2185; Published 1981.
  Fresh rows rechecked with existing SEO code: all 1226 automatic titles and related
  text/spec/protection values match the preview. No deployed HTTP/browser check.
- Exactly 52 Published single-year products remain: Excel has 40 single years,
  3 equal endpoints, 8 malformed/reversed ranges and 1 absent BMW X7 FD-03-0647.
  Desktop/FlexDrive_52_Products_Years_2026-10-27.xlsx contains these 52; yellow
  E/F are blank start/end entry fields. Do not import them without new user values.
  The extra malformed Subaru!H846 (FD-03-0134, 2017–20222) was already ranged in
  production and was not changed by this operation.
- No application/schema/migration/deployment, local business DB or source workbook
  change, supplier/provider request, server/browser start or push. Existing 48
  fitment/SEO tests passed on disposable SQLite with network disabled. Protection
  applies to both Cross Motors import paths; manual SEO title overrides remain.
- User authorized cleanup after success. Temporary audit/import helpers, renders
  and duplicate CSV/reports were removed; Desktop workbooks preserved. Exact
  credential-free before/after backups, approved plan and verification are retained
  in ignored tmp/measurements-20261015/production-years-import-20261027/
  year-transfer-backup-and-verification.zip, with completion.json beside it.

## Screen Support Parts Moved To Body Parts - 2026-10-26

- User authorized moving the51 reviewed Published ეკრანი/support-related products
  from Electrical(category11) to existing active Body Parts(category8), production
  only. Guarded transaction changed only category_id; original SKU/internal SKU,
  prices/markups, status, stock, content and all other fields were preserved.
- Independent read-only verification at18:13:15 Tbilisi confirms all51 moved,
  2134 untargeted products and31 other catalog/commerce tables unchanged, total2185.
  Electrical has no ეკრან-named products remaining:4 Published (2 fuse boxes,
  LH/RH fender cameras) and1 Archived steering clock spring.26 screen-named products
  already outside Electrical were not part of this operation.
- Both Cross Motors import paths preserve an existing product's category in the
  inspected code. No code/schema/migration/deployment, local DB or provider change.
  No live HTTP/browser check; category count cache may retain its prior TTL.
  Credential-free pre-change backups and verification records are local-only in
  ignored tmp/measurements-20261015/screen-category-audit-20261026/.

## Subaru Competitor Price Research - 2026-10-26

- User requested prices only; no stock quantities in the report. Read production
  Published/active-category Subaru with customer_available_qty>0 as the population.
  Compared 139 products through 183 verified public offers from Autopia, CarParts
  and Parts Corner. No production/local DB writes, app/env changes or deployment.
- Final workbook is Desktop/FlexDrive_Subaru_Competitor_Prices_2026-10-26.xlsx;
  Summary, Comparison and Offers are Georgian sheets. Product prices, percentage
  differences, company summaries, blank unmatched cells, numeric dates and all359
  native hyperlink targets verified. The project XLSX deliverable was moved out.
- Matches are catalog-compatible analogues, not a universal identical-OEM/quality
  claim. Only23 offers explicitly name the same maker. Same maker takes priority,
  then price. Ambiguous side/material/trim/restyling matches excluded; source stock
  unavailable/in-transit notes retained. Repeated bogus OEMs and photo-confirmed
  mislabeled tow cover were not used as identity proof.
- Selected offers: Autopia108 products (28 cheaper here/80 dearer), CarParts18
  (4/14), Parts Corner47 (4 cheaper/2 equal/41 dearer). Across139, our price is
  below the selected competitor minimum on30 and above on109. Research evidence,
  public HTML snapshots, builders and audits are ignored/local-only under
  tmp/measurements-20261015/subaru-competition-20261026/.

## Seven Zero Markup Products Archived In Production - 2026-10-26

- User explicitly archived all seven original-workbook equal-cost/selling-price
  products: IDs60/61/75/80/83/84/381, company SKUs FD-04-0021, FD-04-0022,
  FD-04-0029, FD-04-0030, FD-04-0031, FD-04-0032, FD-08-0009. Fresh production
  reads confirm all seven have supplier stock0; cost/price/markup were preserved.
- One guarded production transaction set only status=archived and
  supplier_missing=false (manual archive). Independent read-only verification at
  16:34:38 Tbilisi confirms all seven, all other product fields unchanged, 2178
  untargeted products unchanged and 31 other catalog/commerce tables unchanged.
  Totals now2185: Published1981, Archived49, Draft155. Published prices completed
  now1887; deferred94 Tesla remain Published. The ignored7 absent products are a
  separate group from these seven newly archived products.
- This production-only follow-up did not archive these seven locally. Local
  pricing stays deferred; source workbooks unchanged. Credential-free backup and
  archive-seven-* verification records are ignored/local-only in
  tmp/measurements-20261015/remaining-prices-1801-20261026/.
- Price/archive database changes already exist in production and require no code
  deployment or migration. The compact company-SKU search patch separately needs
  backend push/deployment only, with no migration. No push/deploy, provider call,
  server/browser start, schema/env edit or live HTTP verification performed here.

## Remaining Original Workbook Prices Imported - 2026-10-26

- User authorized the remaining 1801 Published products from the original Desktop
  FlexDrive_Prices_Paired_dc6dfa1d-cc6f-4415-b2a5-1163839e0057.xlsx. J is supplier
  cost; P is final selling price including VAT. Workbook SHA256 remains
  ce8e981f0387754d5db6b6fb15c143ae662894531def9b7fdf9db56b981425a6.
- Fresh preflight confirmed all 1801 dual-code identities, Published status and
  supplier costs equal J. Imported exact P prices and individual markup
  (P/J-1)*100 at 10-decimal precision, with exact cents roundtrip. 1794 products
  changed; 7 already had the intended selling price and explicit 0% markup, so
  were verified without rewriting. No skipped products; markup range 0–525%.
- Guarded production transaction changed only price/markup_percent_override.
  Independent read-only verification at 16:27:30 Tbilisi confirms all 1801 prices
  and markups, all supplier costs/other product fields unchanged, 384 untargeted
  products unchanged and all 31 other catalog/commerce tables unchanged.
  Production totals remain 2185: Published1988, Archived42, Draft155.
- This completes 1894 Published product prices (1801+87+5+BMW). Prior 93 prices,
  42 archives and 155 Drafts were preserved. The 94 zero-stock Tesla products
  absent from the original workbook remain deferred; the 6 Tesla products present
  in the authorized 1801 were included. The 7 absent production products remain
  ignored. Local prices and both source workbooks were not changed.
- Credential-free plan, pre-change backup, fingerprints and commit/verification
  records are ignored/local-only under
  tmp/measurements-20261015/remaining-prices-1801-20261026/. No app/schema/env edits,
  supplier requests, server/browser start, live HTTP check, push or deployment.

## Compact Company SKU Search Without FD - 2026-10-26

- User authorized only adding bare compact numeric company-code search:
  030647 must find FD-03-0647 alongside fd030647/fd-03-0647/03-0647.
  Shared _company_search_code gains four lines; only full ASCII numeric queries
  with a two-digit group and at least four product digits get the extra canonical
  code. Leading zeroes and longer sequences retained; short numbers unchanged.
- Five new regressions exercise both listing and suggestions, original formats,
  category/leading-zero isolation, long sequences, raw OEM/name coexistence,
  supplier SKU privacy, explicit category/public visibility, exact ranking and
  suggestion limit. Reproduced the user's missing form before the patch. All 98
  search/internal-SKU/performance/header-filter/refinement tests pass on disposable
  in-memory SQLite, network disabled; Python parse and whitespace checks pass.
- No frontend/model/migration, business DB/price/env/provider changes, server or
  browser start, push or deployment. User owns backend deployment; this patch is
  not live until deployed. See docs/CATALOG_SEARCH.md. Test helper is ignored in
  local-docs/search/run_compact_sku_tests_20261026.py.

## BMW Priced And 94 Tesla Prices Deferred - 2026-10-26

- User deferred all 94 zero-stock Tesla products from the 95-row workbook. Do not
  price, archive or otherwise change them without further instructions.
- Explicitly priced the one BMW: production ID1912 / FD-03-0647 / CM-004063,
  supplier cost850 unchanged, selling price1050 GEL, markup23.5294117647%.
  One guarded transaction changed only price/markup_percent_override; independent
  read-only verification at 16:04:51 Tbilisi confirms 2184 untargeted products and
  all 31 other catalog/commerce tables unchanged. Stock/status unchanged.
- Production pricing completed now 93 products (87+5+BMW). Remaining original-file
  Published prices:1801; the 94 Tesla prices and155 Drafts are deferred. Local
  prices remain deferred. Desktop95 workbook is the earlier blank-entry snapshot;
  do not reapply blank BMW entry. Credential-free bmw-pricing-* records are in
  ignored tmp/measurements-20261015/user-price-review-20261026/.

## 95 Published Products Pricing Workbook Prepared - 2026-10-26

- User requested a Desktop workbook for the 95 Published production products
  absent from the original full workbook, with current supplier cost/stock,
  identities, names, vehicle fitments, years, brand, category and OEM. A fresh
  read-only production snapshot at 15:50:50 Tbilisi confirms exactly these 95:
  94 Tesla Model 3 and one BMW X7 (FD-03-0647). Tesla stock is all 0; BMW stock is
  5. Existing 5-unit reserve makes customer-available quantity 0 for all 95.
- Final file: Desktop/FlexDrive_95_Products_Prices_2026-10-26.xlsx. D contains
  verified supplier costs; yellow E is intentionally blank for all 95 user selling
  prices including VAT; F calculates individual markup only after numeric E entry.
  A is company SKU, M supplier SKU, R product ID. One row per product, all fitments
  present. Saved file verified against every ID/code/cost/stock/fitment and reviewed
  visually; its project XLSX copy was moved to Desktop, not retained in the repo.
- No product/price/stock/status or source workbook changes, supplier requests,
  local DB changes, app code/schema/env edits, server/browser start or deployment.
  Export data/helper records are local-only under ignored
  tmp/measurements-20261015/unpriced-95-20261026/. User price entry/import is pending.

## Five Mechanical Pricing Corrections In Production - 2026-10-26

- User explicitly replaced the five original-workbook selling-price errors with:
  FD-04-0049=20 GEL (100%), FD-03-0326=35 (75%), FD-08-0058=25
  (66.6666666667%), FD-04-0473=70 (100%), FD-03-0258=50 (117.3913043478%).
  These verbal approvals supersede the original Excel P values 140/350/345/600/550.
  Do not overwrite these five when importing the remaining workbook products.
- Committed only price/markup_percent_override in one guarded production
  transaction. Independent read-only verification at 15:46:19 Tbilisi confirms
  exact five prices/rates, unchanged supplier costs and other fields, 2180 other
  products (including the prior 87) and 31 other catalog/commerce tables unchanged.
- Total production pricing completed: 92 products (87+5). Remaining original-file
  Published prices: 1801; the 95 Published no-workbook products need a later Desktop
  workbook with a blank selling-price column. User explicitly ignores the 7 absent
  production products, defers 155 Drafts and defers all local price updates.
- Source workbooks unchanged; no app code/schema/env/provider/deployment changes.
  Credential-free five-pricing-* snapshots/rollback/verification files are local
  only in ignored tmp/measurements-20261015/user-price-review-20261026/.

## Approved 87 Product Prices Imported To Production - 2026-10-26

- User authorized production pricing for exactly 87 Published products. Latest
  edited Desktop/FlexDrive_87_Price_Review_2026-10-26.xlsx is authoritative:
  G is the supplier cost; J now contains the user's FINAL selling amounts.
  This supersedes the earlier original-workbook-markup/proposed-price approach.
  Workbook SHA256: 7c498f5552c131133ea6e1ccada54cac4195473702a428807f9f2c17dfb16414.
- All 87 dual-code identities, Published status and supplier costs verified first.
  Saved exact J amounts in price and derived (J/G-1)*100 individual markup with
  10-decimal ROUND_HALF_UP precision. Same model calculation reproduces every
  amount exactly to cents. No zero/negative rates; range 16.6666666667–191.6666666667%.
- One guarded production transaction changed ONLY price/markup_percent_override.
  Separate read-only verification at 15:29:39 Tbilisi confirms all 87 values,
  unchanged supplier costs and every other product field, 2098 untargeted products
  and all 31 other catalog/commerce tables unchanged. Total remains 2185:
  Published 1988, Archived 42, Draft 155. The remaining 1901 Published prices are
  not part of this import; Drafts and the 95 no-workbook products remain deferred.
- Final corrections included FD-04-0054 cost165/sale210; FD-03-0591 cost850/sale1050;
  Audi FD-03-0411 cost690/sale930. Earlier 0%/negative review flags are historical.
- Local product PRICES were not changed (the earlier 42 local archives remain).
  Source workbook unchanged. No app code, migration, provider request, server or
  browser start, environment edit, push or deployment. No live HTTP/browser check.
- Credential-free plan, exact pre-change product backup, table fingerprints and
  commit/verification records are local-only under ignored
  tmp/measurements-20261015/user-price-review-20261026/.

## Zero-Sale-Price Products Archived In Production - 2026-10-26

- User authorized archiving exactly the products whose P selling-price column is
  zero in FlexDrive_Prices_Paired_dc6dfa1d-cc6f-4415-b2a5-1163839e0057.xlsx.
  Matched both supplier/FlexDrive codes: 42 products (41 Subaru, 1 Audi).
- Production update committed in one guarded transaction: status=archived and
  supplier_missing=False, following manual archiving. Supplier sync must preserve
  these manual archives. No supplier block/deletion or price changes requested.
- Independent read-only verification confirms all 42 manually archived; all other
  product fields and 2143 untargeted rows unchanged. Total 2185: published 1988,
  archived 42, draft 155. Source workbook unchanged. No local business DB change,
  supplier request, server/browser start, push or deployment.
- Prior read-only pricing audit (14:09 Tbilisi) found 1942 workbook rows, 1935 exact
  dual-code matches, 1848 equal supplier prices, 87 differences (80 lower in DB,
  7 higher), 7 missing workbook products, 250 DB products absent from workbook
  (95 published/155 draft). All production markups were 0%; no selling prices have
  been imported. Remaining price decisions are explicitly deferred step by step.
- Credential-free snapshots, exact archive rollback data and verification are
  local-only under ignored tmp/measurements-20261015/pricing-audit-20261026/.
  Earlier output workbook is an unchanged pre-archive audit snapshot, not a live
  status report. No live HTTP/browser visibility check was performed.
- User then authorized the same local archives. Matched by both codes (local IDs
  differ) and committed all 42 to repository db.sqlite3 with supplier_missing=0.
  Separate read-only verification: 2037 total, 1995 published, 42 archived; all
  other product fields, 1995 untargeted rows and 59 other tables unchanged. Full
  local DB backup and exact verification records are in the same ignored folder.
  Workbook and production unchanged by this local-only follow-up; no server start.
- Pricing follow-up excludes Drafts and defers the 95 Published products absent
  from the workbook. Fresh read-only Published-only audit: 1988 total, 1893 workbook
  matches, 1806 equal supplier costs, 87 differences (80 lower/7 higher).
- Earlier review-only direction for these 87 was to preserve original workbook markup
  from P/J, then recalculate selling price using the current production supplier
  cost. This supersedes the earlier proposal to preserve P as a fixed selling
  amount when J is stale. This was superseded by the final J-column import above.
  All 87 production markups were 0% at that earlier review. User moved the review out
  of the project: it is now Desktop/FlexDrive_87_Price_Review_2026-10-26.xlsx;
  the project XLSX copy was removed. Audi FD-03-0411 (CM-003028) has J=750/P=100,
  negative markup -86.6666666667%; its arithmetic 92 GEL at current cost 690 is
  flagged during that earlier review; the user later corrected it to 930 GEL.

## Product Shipping Measurements - 2026-10-21

- User-filled desktop workbook was imported into production only: 2183 products
  from 267 complete groups. Hoods are individual rows. Front fenders use two
  groups: a current name containing ალუმინ means aluminum; all others mean steel.
  Final counts are 24 aluminum and 116 steel, including current-name correction
  for product 1638. Workbook and local business database were not modified.
- User authorized filling the remaining two products in their normal shipping
  fields, without extra annotations: 2107 / CM-004157 / KB7W-52-150 uses packaged
  30 x 20 x 15 cm and 0.700 kg; 1940 / FD-03-0648 / 1081674-99-H uses packaged
  150 x 112 x 33 cm and 5.300 kg. Independent read-only production verification
  confirms all 2185 products have four positive measurements. Only these four
  shipping fields changed; other fields and untargeted rows stayed identical.
- Category measurement fallback is disabled in code; only each product's own
  measurements feed quotes. Category defaults remain stored for compatibility
  but are hidden in admin. Missing product measurements reject both internal
  and regional quotes. New supplier products need operator-filled measurements.
  Admin explains kilograms/centimeters and no longer offers category fallback.
- 87 focused product/admin/location/quote/shipment/payment callback tests pass
  on disposable SQLite with network disabled; migration drift and whitespace
  checks pass. No migration needed. Backend push/deploy remains user-owned;
  the fallback removal takes effect after deployment. No live courier/order,
  supplier request, environment edit, server/browser start, push or deploy.
- Credential-free import backups and verification records are local-only under
  existing ignored tmp/measurements-20261015/production-shipping-import-20261021/.

## Catalog Refinement Choices - 2026-10-17

- Fixed brand/placement/side dropdowns losing alternative choices after selection.
  Product results still apply all filters. Each refinement facet excludes only its
  own explicit selection while respecting the other refinements, public visibility,
  category/text/vehicle/year/price/stock/sale constraints. Category/price facets,
  pagination, relevance ordering, validation and response shape are unchanged.
- Nine new regressions cover each field, combinations, direct switching, zero-result
  recovery, IDs/slugs, context, duplicate fitments and pagination. All78 focused
  refinement/header/search/performance tests pass on disposable in-memory SQLite;
  changed Python parses and whitespace checks pass. No model/migration/frontend code.
- Existing localhost Uvicorn had no reload. Verified its exact port8000 process,
  restarted it using unchanged start.ps1 in a hidden window, and verified12 Gordon
  products with11 brand alternatives. Chrome also verifies all6 placements after
  Front selection, both sides after Left, and mobile375x812 side alternatives.
  Removed only test filters; original /catalog route, dark theme and viewport restored.
- No business DB/env/provider edits, push or deploy. Backend deployment user-owned.
  Runtime logs/earlier backups live under ignored local-docs/search/. Screenshot:
  artifacts/search/catalog-refinement-side-fixed.jpg.

## Header Search Filter Form - 2026-10-16

- Latest follow-up supersedes earlier include-empty requirement: paired header
  and catalog now use default nonempty category lists; zero published-product
  categories are hidden. Category detail routes/stored rows and optional backend
  include_empty support remain unchanged. Removed photo-only catalog filter from
  desktop/mobile UI, state/chips, route parsing/building, frontend request params,
  types and analytics keys. Legacy has_image listing URLs no longer affect products
  and new pagination links omit it. Backend has_image compatibility unchanged.
 52 frontend tests/typecheck/scoped lint/whitespace pass; existing Chrome verifies
  eight nonempty header/catalog categories and no photo-only quick filter on desktop
  or375x812 mobile. Original viewport/dark restored; no filter/search submission,
  business-data/env/provider write, server start, backend code edit or push/deploy.
- Follow-up opening bug fixed in paired HeaderSearch: parent Header uses md768px
  while Dialog previously used sm640px, hiding it at640-767px. Search media query
  now uses767px, desktop input md:block and mobile trigger/Dialog md:hidden.
  Chrome verifies click opening at640/767px, desktop search at768px and resize
  cleanup;27 focused tests/typecheck/scoped lint/whitespace pass. Temporary viewport
  override reset. No catalog search, server start, backend/data/env/provider/deploy edit.
- Current trial supersedes always-reserved space: desktop search starts compact;
  header-only :has([aria-expanded=true]) CSS expands menu space while a list is open.
  A120ms collapse delay preserves space during select handoff;180ms padding animation
  and overflow:clip keep opening/closing contained. Shared BaseSelect unchanged.
  Chrome localhost verifies195px compact/459px open/195px closed,459px category/make
  switching; desktop dark/light and375x812 mobile checked.27 focused tests/scoped
  lint/whitespace pass. Original viewport/theme restored; no search submitted,
  server start, business-data/env/provider edits or push/deploy. Previous component
  backed up in local-docs/search/header-search-reserved-space-20261016.vue for easy local rollback.
- Prior rollback: user reverted the overlay trial. Restored only its four saved
  files and removed trial-only helper, keeping all earlier search work. Categories
  now share the vehicle grid:4columns desktop,2tablet,1mobile. All four selects use
  prior inline expanding behavior, without internal search inputs; multi-select
  remains. Chrome localhost verifies four equal-top desktop controls, same expanded
  height on category/make switch, two columns at900px and one at375px without
  horizontal overflow.27 focused tests/lint pass. The overlay trial notes below
  are historical, not the current behavior.
- Prior trial: four header selects opt into fixed overlay lists, avoiding form
  expansion/jumping; existing BaseSelect defaults and other instances unchanged.
  User review pending, reversible backup in temporary flexdrive-header-overlay-20261016.
  Existing Chrome localhost checked desktop dark/light,375x812 dark/light,375x667 dark;
  category-to-make panel geometry unchanged, multi-select/Escape work. Desktop size,
  original dark theme and BMW/5 Series/2021 draft restored.31 focused tests/typecheck
  pass. No search submitted, server start, business-data/provider/env edit or deploy.
  This supersedes the earlier browser-unperformed note for the checked UI flows only.

- User authorized replacing header quick-search explanations/history/popular cards
  with make/model/year and all-category selection. No engine control. Paired frontend
  uses existing BaseSelect/BaseButton/design tokens, shared responsive filter form,
  multiple categories and Headless UI mobile Dialog. Category dropdowns have no extra
  search input per user follow-up, including header make/model/year dropdowns.
  Keep reusable BaseSelect search capability for other uses. Changes/clearing are
  drafts; Search/Enter applies text and filters together. No recent-search storage.
- Additive categories CSV/repeated IDs/slugs (maximum100) on products/suggestions:
  selected categories OR together and intersect with existing text/vehicle filters.
  Invalid/inactive plural values400; old single-category behavior retained. Suggestion
  limit/public visibility/ranking retained. include_empty=true lists all active
  categories; default category-list behavior unchanged. No migration/data changes.
- Paired catalog retains plural choices through sort/pagination/mobile filter apply;
  stale suggestion/vehicle responses cannot replace newer choices. Existing OEM/SKU
  search semantics retained. All78 backend focused tests and40 frontend focused tests
  passed. Expanded frontend57/59: two unrelated old product SEO harness failures lack
  gallery-preload mocks; reproduced against committed HEAD. Production build/typecheck/scoped lint,
  migration drift/compile/whitespace checks passed. Browser/responsive/theme visual
  verification remains unperformed under the explicit-request-only project rule.
- No real DB/provider/env edits, server/browser start, push or deploy. User deploys
  backend before/with frontend; no migration needed. docs/HEADER_SEARCH_FILTERS.md.

## Automatic Fitment Year Corrections - 2026-10-15

- User authorized changing years only in the Product fitments Year from/Year to
  fields, with automatic text updates/protection and no custom-description mode.
  A validated real fitment edit/add/delete (also model/engine changes) now enables
  existing preserve_manual_fitment_content automatically; its admin field is read-
  only. Unchanged/empty inline forms do not enable it; stale saves retain the flag.
- Same transaction corrects bounded old year tokens in name, normalizes generation
  notes, rebuilds თაობა/მანქანა specs, short/full/SEO descriptions from ALL remaining
  model/range/engine rows. Gaps are never merged. Ambiguous shared old ranges are
  removed from name instead of assigning another model's new range. Identifier
  fragments/numeric model names, SKUs, stored slugs and unrelated products stay.
- Name protection is also enabled for real fitment edits, preventing supplier
  names from reintroducing obsolete years. Both CM import paths already honor
  these existing flags; price/stock/individual markup still refresh. No importer
  rule changes or schema migration. Explicit manual SEO titles remain overrides.
- User does NOT use Google Sheets and explicitly excludes it. Do not claim its
  importer honors this protection. Open-ended supplier labels still retain their
  existing single-known-year parsing until the operator supplies an explicit end.
- 219 focused fitment/CM/SEO/OEM/search/section/pricing/report/SKU tests completed
  successfully (one PostgreSQL-only concurrency test skipped); final expanded 27
  fitment tests pass, including real POSTs, publication/allocation, archive marker,
  multiple ranges/engines, validation rollback and mocked normal/bulk imports.
  Migration drift/compile/whitespace checks pass. No real DB edits, remote/provider
  calls, server/browser start, env changes, migration, push or deployment. Backend
  push/deploy remains user-owned. See docs/SUPPLIER_SYNC_APP_PLATFORM.md.

## Production Product Admin Sections Migration - 2026-10-15

- User supplied the production PostgreSQL connection, confirmed code pushed and
  authorized the necessary migration. Read-only all-app plan contained exactly
  catalog.0031_product_admin_sections; both new section content types were absent.
- Applied that exact proxy metadata migration and registered only the DraftProduct
  and ArchivedProduct content types in one guarded transaction. No broad post-migrate
  hooks or permission creation. All 17 catalog/permission/group-grant tables stayed
  identical by full-row fingerprints in a repeatable-read transaction; 2185 products
  retained. Existing content types and migration records preserved.
- Fresh, separate read-only connection verified all-app plan empty, both content
  types present, no permissions for the new proxy types and product count 2185.
  Password entered through hidden input only, with no credential file, persistent
  env change or secret output. Temporary credential-free helper removed afterward.
- No supplier/provider calls, product edits, server restart, deployment or push.
  Deployed admin/browser verification remains unperformed. This supersedes the
  remote-migration-pending note in the implementation section below.

## Separate Product Admin Sections - 2026-10-15

- User authorized Drafts / Products / Archived as separate admin sections. Status-
  scoped lists include existing rows automatically; Products lists Published only.
  Two proxy models share the existing concrete Product editor, image endpoints,
  history, signals and Product permissions. Related-product queries stay unfiltered.
- Archived list/editor show Georgian reason: supplier_missing=True means
  "მომწოდებლის სიიდან გამქრალი", otherwise "ხელით დაარქივებული"; reason filter
  available. No historical inference/backfill or supplier publication-rule changes.
  Manual archive action clears supplier_missing, as do existing status changes;
  unrelated saves retain it. New products continue entering Draft via both CM paths.
- Publish button saves/validates the entire existing form/inlines with SKU allocation;
  normal Save returns to the current status section. Existing bulk publication and
  protections retained. List counts/search/filters/select-all actions are scoped;
  view-only Product permission cannot invoke editing actions.
- catalog.0031 is proxy metadata only, with no new table/column/product-data changes
  or default permission grants. Apply during backend rollout; not applied to local
  business DB or remote DB here. No frontend change needed. User handles push/deploy.
- 158 focused section/OEM/sync/report/pricing/SKU/search tests completed successfully
  on disposable SQLite (one PostgreSQL concurrency test skipped). Migration drift
  check passed. No live supplier/provider calls, real DB writes, server/browser start,
  environment changes, push or deploy. See docs/SUPPLIER_SYNC_APP_PLATFORM.md.

## Whitespace-Tolerant OEM Search - 2026-10-14

- User requested that 17A 853 651 find the same OEM as 17A853651. Shared bounded,
  escaped OEM patterns now ignore whitespace in both query and stored MPN, with
  copied Unicode spaces/zero-width characters and case-insensitive matching.
  Used by public catalog listing, suggestions and Product admin search.
- Exact normalized OEMs retain identifier ranking ahead of partial/stock matches.
  Existing name-token search, literal identifier punctuation, public visibility,
  explicit listing/admin filters, suggestion limit and private supplier SKUs remain.
  Stored OEM/spec values and automatic manual protection are unchanged.
- 107 focused search/performance/internal-SKU/OEM/admin/SEO tests passed on disposable
  SQLite, including six new OEM whitespace regressions. Paired frontend inspected:
  it already forwards the query correctly, so only backend push/deploy is needed.
  No migration, data/schema/env change, production DB request, server/browser start,
  provider request or push/deploy. PostgreSQL runtime and deployed HTTP verification
  of this new search patch remain pending. See docs/CATALOG_SEARCH.md.

## Production OEM Migration Completed - 2026-10-14

- User explicitly supplied the production database connection and authorized
  needed migrations. Read-only all-app plan contained ONLY catalog.0030; the
  preserve_manual_oem column was absent. Applied that exact migration in one
  guarded PostgreSQL transaction with bounded locks/statements and no post-migrate
  permission creation. Existing product/spec data and permission/grant fingerprints
  stayed identical; 2185 products retained. New column boolean NOT NULL DEFAULT false.
- Fresh, separate read-only connection confirmed the column and empty all-app
  migration plan. Password entered via hidden input only; no credential file,
  persistent env edit or secret output. No provider requests, catalog business
  edits, server restart, code push or new deployment initiated.
- Prior read-only DigitalOcean inspection observed commit 6131fbe deployed Live at
  18:10:43 Asia/Tbilisi. Backend source checkout began at 18:07:24 after the 17:45:43
  request; build completed 18:08:51, builder itself 8.8s. No build code error seen;
  long pre-build wait likely platform scheduling. Post-migration admin HTTP/OEM edit
  and actual supplier sync remain untested; do not create production test edits.

## Automatic Manual OEM Protection And Sync Reports - 2026-10-14

- User authorized automatic OEM protection without a checkbox and supplier report
  OEM changes. Product admin now syncs Manufacturer part number and the OEM spec
  in either direction after Save. A real edit/add/delete enables hidden
  preserve_manual_oem automatically, including intentional empty/removal values.
  Conflicting simultaneous edits and inline OEM values over 120 chars are rejected.
  Unrelated saves retain current OEM/protection and do not enable the flag.
- Cross Motors normal/bulk imports preserve manual OEMs while price/stock refresh.
  Other OEMs follow the supplier, with aligned spec creation/update/removal.
  OEM has its own protection; the older fitment/content switch still protects
  other specs/descriptions/fitments. Sheets has no OEM input and leaves it alone.
- Committed sync reports add OEM added/changed/removed groups, with product codes
  and old/new values, without GEL units. Only actual canonical OEM changes count;
  ignored supplier overrides and new-product initial OEMs are not double-counted.
  Existing reports, limits, rollback, permissions and escaping remain compatible.
- 88 focused admin/OEM/report/Cross Motors/sync/SEO tests passed, including real
  admin POSTs and mocked command reports for both import paths. Full extended run
  hit two existing Sheets tests with published-SKU constraint failures; no unrelated
  fixture/importer repair. Migration state check and whitespace/compile checks pass.
- catalog.0030 applied ONLY to local SQLite after exact single-step plan and backup
  in ignored local-docs/oem-2026-10-14/db.sqlite3. All prior table data fingerprinted
  unchanged, 2037 products retained; new field boolean NOT NULL DEFAULT FALSE.
  No retrospective inference/protection of older manual edits or OEM data migration.
  User handles push/deploy and remote migration; none performed. No server/browser,
  provider calls or production changes. See docs/SUPPLIER_SYNC_APP_PLATFORM.md.

## JPEG XL Upload Support - 2026-10-14

- User requested JXL uploads while retaining existing WebP conversion. Added
  pillow-jxl-plugin==1.3.8 and startup registration in CommonConfig.ready so
  Django image/extension validation and shared Pillow processing accept JXL.
- Existing original-file preservation, WebP variants, sizes/quality and storage
  behavior remain. No model/schema changes or migration required.
- Installed in the local repository venv. Eight new real-codec tests plus four
  existing page-image tests passed on disposable SQLite/local storage; final
  eight tests also pass with raw/container JXL, uppercase suffix, alpha,
  invalid/truncated files, admin form save and product/category/blog variants.
  pip check passes. No production upload, provider request, push/deploy or server
  restart. User handles deployment; running local backend needs a restart.

## Product Header OEM Removal - 2026-10-14

- User requested removing the separate OEM / part-number row from the product
  header. Paired frontend removed the row introduced in SEO commit 986b285
  (2026-10-13 05:20 +04:00). This supersedes the visible-header OEM decision below.
- Existing specifications, OEM search/data and Product schema mpn remain. Do not
  restore the header row during SEO work. User handles frontend push/deploy.
- 18 focused product-content/structured-data tests passed; no backend code or DB
  change is required.

## Delivery And SEO Current Decisions - 2026-10-13

- Tbilisi/internal delivery: 10 GEL/order; 20 if total packaged weight >10 kg,
  any individual packaged side >100 cm, or summed volume >100,000 cm3.
  Quantities multiply weight/volume. EasyWay regional API/margin unchanged;
  EASYWAY_INTERNAL_DELIVERY_PRICE_GEL is obsolete. No delivery migration.
- Blank seo_title derives current name, real active make/model/year range, side
  and manufacturer. NO automatic OEM/MPN or SKU additions. Manual SEO overrides
  survive both importers; clearing restores auto. Admin name edits are protected
  from both imports while price/stock still update. URLs/company SKUs unchanged.
- Paired frontend fixes JSON-LD textContent/escaping, one FlexDrive title suffix,
  SSR pagination links, visible OEM/fitments, genuine Product schema photos and
  initial HTTP errors. Active category lookup includes empty categories; unknown
  and inactive return404. Preserve the user's BlogInnerHeader.vue edit.
- Local catalog0028/0029 applied. User confirms paired code pushed/deployed;
  authorized production catalog0028/0029 and explicitly approved business0001.
  All three committed in one guarded PostgreSQL transaction; all-app plan empty.
  2051 exact legacy titles converted; all other product fields and user/group
  permission grants verified unchanged. Business view_dashboard registered.
  Fresh read-only connection verified field boolean NOT NULL DEFAULT false and
  2030 published active-category automatic titles/public serializer contract.
  Focused original-title recovery copy and helper are ignored/local-only.
  No deployed HTTP/browser check or provider request. See release doc.
  Earlier broad tests/build passed; post-revert21 backend SEO tests and3 frontend
  title tests passed. Local2037 products include86 in41 repeated-title groups.
- User handles push/deploy. No domain/indexing/provider checks or changes without
  a new request. No browser/server start or env edits during this rollout.
- Detailed reports/logs are local-only in ignored local-docs/seo-2026-10-13/.
- SEO re-audit inspected source/readonly
  production2030 products+3 blogs and18 GETs to the user-provided temporary front
  host. CMS/blog prefix aliases return200/self-canonical; blog updated_at omitted.
  Public catalog/blogs/contact/faq Page noindex flags persist beyond global switch.
  Production353 products lack renderable photos;77 retain duplicate titles by
  agreed rule.35 frontend+21 backend tests and22 offline SEO probes pass; old CMS
  suite has2 stale assertions and1 invalid published-SKU fixture. Report local-only
  local-docs/seo-2026-10-13/SEO_REAUDIT_KA_2026-10-13.md. No indexing/domain/DB write.
- User then authorized ONLY issue2 URL validation now. Backend validates saved
  content_type/route page BEFORE cache hits; invented prefixes404, real prefix
  with old article slug retains301 target. Frontend rejects fake nested CMS paths,
  retaining catalog category/dedicated routes.33 backend and41 frontend tests,
  scoped lint/typecheck pass. No migration or push/deploy; photos user-owned.
- User separately authorized issue3 blog dates. Public updated_at and sitemap
  lastmod now share the newest ContentItem/BlogPost update; published_at stays
  independent.18 focused backend tests pass, including save/cache invalidation.
  Sitemap page selection/noindex/domain changes deferred until indexing opening.

## Browser Analytics Isolation Completed - 2026-10-10

- User authorized frontend host isolation. Shared exact flexdrive.ge hostname
  guard blocks GTM initialization and ecommerce/search events on local, staging,
  www and temporary hosting domains, even with tracking consent. Existing consent
  and private-business guards retained; dashboard read access remains independent.
- 35 focused frontend tracking/search/business tests, typecheck and scoped lint
  pass. User handles push/deploy. No browser/server start, secret or provider edit,
  real payment or production changes. Supersedes earlier browser isolation pending
  notes; final-domain event delivery and purchase dedup are still unverified.

## Dashboard User Checkpoint And Deferred Verification - 2026-10-10

- User confirms the local Google dashboard now works after the focused start.ps1
  dotenv-loader fix. Startup uses the existing python-dotenv parser; all env values
  and actual GA4 credential loading verified without exposing secrets or starting
  a server. User keeps the same startup workflow.
- Staging Render backend has the existing CAPI token and Pixel 1020718363721235.
  User confirms production CAPI variables were saved and deployed, and staging
  META_CAPI_ENABLED was changed to false. Supersedes older missing-production-env
  audit notes; actual purchase delivery and token validity are not yet verified.
- User will push/deploy dashboard code himself; completion is not yet confirmed.
  User explicitly defers purchase testing until another time. Do not initiate a
  payment, create a paid order, or claim browser/server deduplication verified.
- Staging CAPI disabled does NOT prove browser Pixel/GTM environment isolation.
  Keep browser tracking isolation and cart/purchase delivery checks outstanding.
- At restricted flexdrive.ge cutover: verify Search Console and connect GA4;
  verify Meta domain and domain-dependent Pixel settings; activate/verify canonical
  flexdrive.ge and www redirect, GA4 scope and GTM/domain configuration; verify
  consent, event delivery, company SKUs/values and browser/server purchase dedup.
  Preserve the separate existing domain/provider and reconciliation checklist.

## Pixel/CAPI Current Audit - 2026-10-10

- User authorized current audit; domain verification deferred with Search Console.
  Live GTM public script has correct Pixel/AddToCart/Purchase/eventID forwarding;
  frontend/server purchase IDs match. Meta overview still shows only older browser
  PageView/ViewContent, not server/cart/purchase proof.
- Local CAPI disabled, Pixel setting absent, no CAPI token/test code. Reporting
  reader token must NOT be reused for CAPI. Production DO service41/app-level31
  variable-name fields inspected read-only: all three CAPI config names absent.
  Secret values were not output; no Save/Cancel/deploy. Deployed process not read.
- User-running local storefront cart add worked. Added one FD-08-0127 then removed
  only that line; original FD-04-0669 x1/65 GEL retained. Original optional consent
  all-false restored after test. No checkout/order/provider requests or new server.
- Meta Test Events did not activate local URL/receive a visible cart test. Runtime
  network inspection unavailable. Do NOT claim real AddToCart/Purchase/dedup proved.
- Five internal-SKU tests passed; three old Meta tests failed during legacy fixture
  setup on published-SKU constraint. Five in-memory mocked purchase/consent checks
  passed; no real transport or business DB writes. No legacy fixture repair.
- See docs/META_PIXEL_CAPI_AUDIT.md. Next coordinate CAPI config and an agreed test
  scenario with user; no new credentials/env edits/fake paid records on own initiative.

## Meta Domain Cutover Deferred By User - 2026-10-10

- User explicitly requests recording Meta flexdrive.ge domain verification and
  domain-dependent Pixel configuration alongside Search Console at domain cutover.
  Do not perform domain/DNS/allowlist edits before that stage. Restricted-access
  cutover requirements remain in force. User separately requests Pixel/CAPI audit
  now; this supersedes earlier audit deferral only for current verification work.

## Meta Dashboard Connector - 2026-10-10

- User authorized dashboard connection; production variable will be entered by
  user. BUSINESS_META_ACCESS_TOKEN is now consumed by local backend; supersedes
  older preparation-only status below. Do not generate another token or change
  customer login/CAPI credentials. No push/deploy or production env edit performed.
- Protected business/marketing endpoint reads only the fixed FlexDrive Page, IG
  and ad account via Graph v26.0. Page insights use a transient derived Page token.
  Ads currency/timezone come from account; USD is not relabeled/converted to GEL.
  Whole-period reach stays distinct from daily sums; website purchase attribution
  is 7d_click/1d_view by conversion date, not financial ledger sales.
- Independent five-minute source caches, bounded reads/pagination/backoff, stale
  snapshots with original timestamps and explicit missing/failed/range states.
  Facebook maximum90/IG maximum30-day activity ranges; current profiles remain
  available. No cron/job, data/schema write or bank/carrier/supplier requests.
- Paired frontend marketing page uses Georgian Tailwind/design tokens, Lazy modular
  ECharts cost chart, campaign/social stats, observed-fact summary and existing
  business auth. Period changes/unmount abort old requests. Secrets stay server-side.
- 70 full business tests passed; final Meta consistency change passed 11 focused
  tests. Frontend47 business tests, typecheck/scoped ESLint and production build
  passed. Details in docs/BUSINESS_DASHBOARD_STAGE5.md.
- Actual new connector returned ready for Oct1-10: FB followers3, ten complete
  days zero views/interactions; IG followers0/reach0/views0/interactions0; Ads empty,
  USD, no campaigns. No demo data. Active campaigns/nonzero stats and visual browser
  checks remain; user review is next. No servers/browser started for this work.
- User must add only backend Runtime secret BUSINESS_META_ACCESS_TOKEN using its
  existing complete local .env value. Works in production after code deploy.
  Domain verification/ecommerce delivery/deduplication remain separate later work.

## Meta Reporting Token Ready - 2026-10-10

- User explicitly confirmed Never expiry after automatic review's earlier block.
  Generated ONE token for FlexDrive Analytics 1432926452359920 and Employee reader
  61594899706565. Selected exactly ads_read, instagram_basic,
  instagram_manage_insights, pages_read_engagement, pages_show_list, read_insights.
- Stored only BUSINESS_META_ACCESS_TOKEN in backend ignored local .env; no secret
  output/artifact, app secret read, production config change, push or deployment.
  Token dialog closed only after verified local file write. Do not generate again.
- Reload verified four assets: Page/Instagram Insights, ad account View performance,
  analytics app View insights + auto Test app. No management/content/message grants.
- Actual read-only Graph v23.0 calls all returned HTTP 200: Page ID 1044408968766868
  followers=3 and links IG 17841432881478668; IG username flexdrive.ge followers=0,
  media_count=0; ad account 1462913205812039 active USD Asia/Tbilisi. Oct1-10 ad
  insights spend/impressions/clicks returned genuine zero rows. No provider writes.
- A first probe output hit Windows stdout Unicode encoding; the corrected ASCII
  JSON probe succeeded. No secret was printed in either run. Page/IG time-series
  insights, production credential configuration and dashboard connector/UI remain
  NEXT work; current token is not consumed by application code yet. Existing CAPI
  user/credentials and customer login app unchanged.
- Proof: artifacts/analytics/meta-reporting-reader-ready.png.

## Meta Reporting Reader Created - 2026-10-10

- User explicitly confirmed non-discrimination policy acceptance, reader creation,
  reporting asset access and token generation. Policy accepted; created Employee
  FlexDrive Analytics Reader 61594899706565 in flexdrive.ge portfolio.
- Added optional app read_insights, instagram_basic, instagram_manage_insights;
  Ready for testing observed. Selected Facebook/linked IG Insights, ad account
  View performance, reporting app View insights (auto Test app). Meta success
  dialog confirmed four assets assigned. No content/messages/ads-management grants.
- Prepared token for app 1432926452359920 with ads_read, instagram_basic,
  instagram_manage_insights, pages_read_engagement, pages_show_list, read_insights.
  Never expiry selected, but automatic review rejected generation because user
  had not explicitly confirmed permanent expiry. NO TOKEN GENERATED/STORED.
- Expiry confirmation requested; browser left on Never/60-day step. Returning
  from the open permissions overlay accidentally deselected pages_show_list in
  the draft; MUST restore and verify all six scopes before eventual generation.
  Do not generate temporary token as a workaround for permanent-expiry rejection.
- Existing CAPI user/token, old login app, billing, ads and code unchanged.
  Proof: artifacts/analytics/meta-reporting-token-expiry-confirm.png.

## Meta Reporting App Preparation - 2026-10-10

- Instagram reauthentication completed: Login needed disappeared, Insights access
  remains available. User approved separate FlexDrive ad account: 1462913205812039,
  owned by flexdrive.ge, USD, Asia/Tbilisi. Created successfully; no billing or ads.
- User approved Meta Platform Terms/Developer Policies and completed Facebook
  password reauthentication. Created FlexDrive Analytics app 1432926452359920 with
  Marketing API ad performance, Instagram and Pages use cases. Existing customer
  login app FLEXDRIVE 1321658899670696 remains unchanged; neither app is Ads Manager.
- ads_read/pages_read_engagement/pages_show_list are Ready for testing. Optional
  read_insights, instagram_basic and instagram_manage_insights not added yet.
  Instagram Facebook-login path supports insights; avoid bulk content/message grants.
- Prepared Employee system user name FlexDrive Analytics Reader, NOT created yet.
  Meta opened non-discrimination policy acceptance before creation. Await explicit
  approval for this policy and reporting-only asset access/persistent credentials.
  Existing Conversions API System User and tokens untouched. No connector code,
  credentials, billing, ads or deployment changes in this stage.

## Meta Dashboard Read-Only Audit - 2026-10-10

- User requested inspection before deciding on integration. Audited only FlexDrive
  portfolio 1761419678356905; Auto Mate is unrelated and must not be used.
- Facebook Page 1044408968766868 is portfolio-owned with Alexander full access.
  Instagram @flexdrive.ge (17841432881478668) is owned but shows Login needed;
  Alexander has partial access including Insights. User login is the next step.
- Portfolio Ad accounts shows No ad accounts added. Do not create one without
  agreeing account/currency/timezone settings. No ads/payment action authorized.
- FlexDrive Web Pixel 1020718363721235: Sep12-Oct9 overview shows PageView 92,
  ViewContent 13, browser Pixel only; cart/purchase delivery remains unverified.
  Diagnostics asks to allowlist flexdrive-front.vercel.app; no allowlist created.
  Conversions API connection pending; do not claim server delivery verified.
- FLEXDRIVE 1321658899670696 is an APP, not a second website Pixel. Unpublished,
  Facebook Login use case only. Add-use-case dialog offers app-install ads explicitly
  without Marketing API. Recommend a separate reporting app, subject to user decision.
- Existing Conversions API System User has Pixel/dataset assets only, no Page/IG/ad
  assets. No token generated/read, privileges changed or code written during audit.
  Business Domains list is empty; flexdrive.ge verification remains cutover work.
- Prior production GA4 env preparation was saved after user accepted possible
  restart; DigitalOcean confirmed config updated and deployment started (55fed051-
  9f59-411f-883f-5b5b3f2e4641). User explicitly stopped deployment monitoring and
  will check completion himself. No code push. Production env setup is now done.
  Credential appeared in a private tool response by mistake; user informed and
  explicitly declined rotation. Do not rotate or repeat requests about this.

## GA4 Local Credentials And Live Read Verified - 2026-10-10

- User approved the prepared reader JSON key creation; created exactly one active
  key for flexdrive-analytics-reader. Google confirmed file download. Initial
  browser download event timed out and local file was not found; do not create
  another key. User then confirmed Desktop location and explicitly requested
  local env configuration. Exact Desktop file found and parsed successfully.
- Configured ONLY BUSINESS_GA4_CREDENTIALS_JSON in local ignored .env from the
  complete JSON. Verified dotenv round-trip retains every field/private-key newline
  and all unrelated env values remain identical. No credential contents in logs,
  artifacts/docs or frontend. Desktop original left in place; no duplicate key file.
- Enabled Analytics Data API in existing flexdrive-494109, verified Status Enabled.
  Existing Viewer permission unchanged, no extra Cloud roles. Actual Google OAuth
  and both GA4 report batches succeeded using readonly scope and exact flexdrive.ge.
  October 1-10 period returned genuine empty data (traffic/search zero), Asia/Tbilisi.
- Live empty dimensionless GA report omitted metricHeaders/rows/rowCount. Fixed
  parser to accept that precise successful report kind/metadata/empty shape while
  still rejecting malformed/nonempty responses. 15 focused connector/scope tests
  pass, including this regression. No financial/other provider requests or DB edits.
- No prod env/config, push/deployment or storefront browser/server start. Local
  backend restart may be needed to pick up .env. Production still needs its own
  secret environment configuration and code deployment; launch event delivery/
  actual nonempty dashboard visual review remain pending.
- Proof: artifacts/analytics/ga4-data-api-enabled.png, ga4-reader-key-created.png
  and ga4-live-connection-verified.json (safe aggregate-only live verification).
  Supersedes prepared/unconfigured notes below. Browser chrome://downloads was
  blocked; no browser-policy bypass attempted. File was found after user direction.

## GA4 Dashboard Connector And Users UI Prepared - 2026-10-09

- User asked to continue GA4 dashboard connection now, before domain cutover;
  this supersedes older notes deferring connector implementation to the domain.
- Added read-only business/analytics.py and protected GET business/analytics/;
  fixed property 538949234 and exact flexdrive.ge on every request, excluding
  private business/admin paths. Separate batches for traffic and version-2 search.
  No financial/provider mutations; full-period users are not summed from days.
- Paired frontend /business/users now has real API states, period controls,
  modular ECharts chart/daily table, sources, result/no-result search words and
  deterministic Georgian summary. Tailwind/shared BaseButton; existing scrollbar
  styles retained. No fake values when credentials/API are missing.
- Existing google-auth/requests used with analytics.readonly scope, fixed reader
  identity/token endpoint, bounded timeouts. New FILE or JSON credential settings
  support backend-only secrets; neither configured. Existing Google OAuth unchanged.
  Server cache: 5-min fresh, <=24-hour last-good with stale timestamp, 60-sec failure
  backoff and concurrent request lock. Cache scope includes source/period/config.
- 59 business backend tests, 40 business frontend tests, typecheck, scoped ESLint,
  Django check and Nuxt production build passed. Google transport mocked; actual
  Google API compatibility/read, event delivery and dashboard visual review pending.
  No storefront browser or server start, database/demo changes, env edit, push/deploy.
- Reader key-create JSON dialog is prepared UNSUBMITTED in Chrome tab 1158491097,
  marked handoff. No key downloaded/created, Data API not enabled. Need action-time
  confirmation for one persistent reader key, backend-only local config and Data API
  activation. Proof: artifacts/analytics/ga4-reader-key-prepared.png.
- Stage 4 is still in progress until auth/live read and user review; ordered purchase
  funnel/events must not be claimed verified. See docs/BUSINESS_DASHBOARD_STAGE4.md.

## GA4 Reader Account And Viewer Access Created - 2026-10-09

- User confirmed the prepared action: create the technical account and grant
  Analytics viewing access. Created flexdrive-analytics-reader in Cloud project
  flexdrive-494109 with Create and close, skipping optional project/principal roles.
  Credentials table confirms the new account; existing sheets-reader unchanged.
- Added flexdrive-analytics-reader@flexdrive-494109.iam.gserviceaccount.com as
  Viewer on GA4 property 538949234 ONLY. Persisted property-access table has two
  rows: existing owner Administrator and new reader Viewer. Email notification off;
  no other Analytics roles, restrictions or account-level permission edits.
- No JSON key/secret created/downloaded, API enabled, env/config or backend/frontend
  connector changes, provider requests, deployment or push. Authentication to the
  server and report/API/UI implementation remain; this is not a live connection.
- Proof: artifacts/analytics/ga4-reader-account-created.png and
  ga4-reader-viewer-access-saved.png. Supersedes unsubmitted-form status below.

## GA4 Dashboard Access Preparation - 2026-10-09

- User now wants available GA4 dashboard connection prepared BEFORE domain cutover;
  exact flexdrive.ge reporting scope is retained, so pre-cutover reports may be empty.
- Read-only browser check found existing Cloud project FLEXDRIVE, flexdrive-494109.
  Enabled-API list has 25 services, no Google Analytics Data API. Credentials list
  contains only the existing sheets-reader service account; do not repurpose it.
- Prepared UNSUBMITTED create form for flexdrive-analytics-reader in this project.
  Proposed Analytics access is Viewer on property 538949234 only, no Cloud project
  roles or unrelated access. No service account/key/API enable/permission writes yet.
  Action-time confirmation required before creating persistent/security access.
- Chrome tab 1158491097 holds the filled create form, marked handoff. Screenshot
  artifacts/analytics/ga4-reader-account-prepared.png. No secret values inspected.
  Backend connector/API and frontend users report are not implemented yet.

## GA4 Event Retention Extended - 2026-10-09

- User explicitly requested GA4 event retention change from 2 to 14 months.
  Saved property 538949234 Event data = 14 months and reloaded the page to verify
  persistence. User data was already 14 months; reset-on-new-activity stays enabled.
  Google states retention changes take effect after 24 hours. No code/deploy needed.
- User deferred Google Ads setup because no Google advertising is running yet.
  Search Console is NOT connected; earlier search work was on-site search tracking,
  not Google organic search reporting. Search Console remains at domain cutover.
- Proof: artifacts/analytics/ga4-retention-14-months-saved.png. No account links,
  internal filter activation, provider requests, code/DB or deployment changes.

## Search GTM Published - 2026-10-09

- User explicitly overrode the GTM deferral and requested immediate publication.
  Published exactly the eight prepared search changes as GTM-MVNFL9TH version 10,
  GA4 search results and selection tracking. UI verified Version 10 is Live and
  Live, Latest at 23:06 Asia/Tbilisi. No other container changes included.
- Frontend push/deployment remains deferred to the user. New payload fields begin
  after deployment; end-to-end delivery/DebugView verification remains pending.
  Dashboard connector/domain cutover and internal filter Testing are unchanged.
- Supersedes unpublished-draft status below. See docs/SEARCH_ANALYTICS.md and
  artifacts/analytics/ga4-search-version-10-live.png. No code/DB/provider/deploy work.

## Search Analytics Prepared - 2026-10-09

- User authorized search analytics work after consent fixes; push and production
  deployment are explicitly deferred until all agreed work is finished.
- Paired frontend now emits search only from successful current catalog API count,
  with search_result_count, search_outcome, search_filtered and tracking version 2.
  Suggestion selection is separate select_search_result with public company SKU.
  No API/search ranking, database, schema, credentials or storefront UI changes.
- Shared in-memory query/revision state prevents pagination/sort/filter/category
  remount duplicates and stale A->B->A replies. SSR/setup waits for client mount.
  Invalid/failed results are not zero; denied searches are not replayed on consent.
  Full reload/reentry is a new results view, not session-wide unique-search counting.
- Analytics-only text normalizes whitespace, masks obvious email/Georgian mobile
  numbers and caps 100 characters. This does NOT sanitize query-bearing page_view
  URLs or automatic Enhanced Measurement events; their privacy audit remains.
- 48 focused frontend tests passed (11 search analytics, 16 HeaderSearch, 8 consent,
  13 business). Scoped lint, Nuxt typecheck and whitespace checks passed.
  No dev server or storefront browser test started; existing user servers retained.
- GTM-MVNFL9TH Default Workspace had zero changes before this work. Saved EIGHT
  unpublished changes: Search tag modification, five Version 2 data-layer variables,
  Search Selection tag and exact select_search_result trigger. No Submit/Publish.
- GA4 property 538949234 now has three Event dimensions search_outcome,
  search_filtered, search_tracking_version and one Standard metric search_result_count.
  Persisted table rows verified. Existing standard searchTerm is reused.
- Future report must filter eventName search + tracking version 2 + exact flexdrive.ge;
  never sum automatic view_search_results, suggestion selections or old search data.
  New fields/history cannot be claimed delivered until coordinated frontend/GTM
  release and DebugView verification. Dashboard connector remains deferred to domain
  cutover. No provider/order/payment requests, publish, deploy or push performed.
- Details docs/SEARCH_ANALYTICS.md; screenshots artifacts/analytics/ga4-search-*.png.

## GA4 Consent Dispatch Fixed Locally - 2026-10-09

- After inspection user explicitly authorized the proposed consent correction.
  Paired frontend google-tag-manager.client.ts now queues real Arguments objects
  for Google consent commands, matching Google's official gtag implementation.
  Consent defaults still precede GTM initialization; original combined choice,
  saved cookie semantics, and private business-route exclusion are preserved.
- Existing loaded Meta Pixel receives fbq consent revoke/grant on changes; GTM
  script onload also synchronizes it with the latest choice. No separate Meta
  script, pixel ID, consent split, GTM settings/publish, or credential edits.
- 8 new tests execute actual plugin/composable with Vue reactivity, covering
  denied default/refusal/no script, acceptance ordering and single GTM start,
  saved accept/reject reload, partial/invalid consent, revoke/reaccept to Google
  and existing Meta, late-load Meta synchronization, existing gtag and private
  routes. All 21 focused tests (including 13 business regressions) passed;
  scoped ESLint, frontend typecheck and whitespace checks passed.
- Browser used user-started https://localhost:3000. Tag Assistant live container
  showed recognised Consent Default/Update, granted tracking at container load,
  and the explicit denied update payload after revocation. Initial denied default
  verified too; after denial/reload no Google/Meta script elements were present.
  Local preferences/functionality/tracking restored to their original false values.
  Temporary debug session stopped; normal user servers left running.
- Evidence artifacts/analytics/ga4-consent-{granted,revoked,default-denied}-local.png.
  Meta command dispatch is unit-tested, not a full Meta network/delivery proof.
  Deployment and repeated production consent/vendor network verification remain;
  GA4's dashboard notification is not expected to change from local code alone.
  No backend/data/schema, order/payment/provider, deploy or push changes.

## GA4 Consent Audit - 2026-10-09

- User authorized inspection only before deciding on changes. Inspected the online
  DigitalOcean storefront and local frontend consent code. Existing UI preferences
  and functionality/tracking switches were all enabled; no consent Save submitted.
- Google Tag Assistant connected to the deployed site and debugged the existing
  live GTM-MVNFL9TH version. GA4 G-CKQC30CKYJ and Meta Base fired while opted in.
  Consent pane at Container loaded showed Consent not configured / Default consent
  state has not been set yet. Evidence: artifacts/analytics/ga4-consent-not-configured.png.
- Local google-tag-manager.client.ts gtag shim pushes a rest-parameter Array;
  Google's official consent setup uses dataLayer.push(arguments). This mismatch
  is the leading explanation, not proof every deployed consent failure has one cause.
  Initial refusal and later revocation remain unverified; UI toggle actions timed
  out and no changed choice was saved. Do not claim full consent lifecycle verified.
- Frontend AGENTS explicitly keeps analytics/marketing combined. Preserve that
  decision unless user asks to split. Proposed next step is narrowly correcting
  consent message dispatch, then checking accept/refuse/revoke and Meta handling.
  This was an inspection-only checkpoint; subsequent user authorization and local
  implementation are recorded in the section above.
- Temporary Tag Assistant session stopped; no domains left actively debugging.
  No app code, GTM publish/settings, GA4 configuration, env, DB, provider or deploy
  changes. Browser checks generated ordinary page/debug analytics only, no orders.

## GA4 Internal Traffic Rule Saved - 2026-10-09

- User confirmed a fixed home public IP and supplied it specifically for GA4
  internal-traffic configuration. The stream previously had no internal IP rules.
  Saved ONE rule named FlexDrive — სახლის ინტერნეტი with IP address equals the
  user-supplied address and traffic_type internal. Reopened and verified persistence.
- Existing property Internal Traffic filter is Exclude, traffic_type exactly
  internal, and remains Testing. No activation or permanent exclusion performed.
  Real home-network visit recognition and Test data filter name reporting still
  require verification before activating. Do not claim the visit test has passed.
- Evidence: artifacts/analytics/ga4-internal-ip-rule-saved.png and
  artifacts/analytics/ga4-internal-filter-testing.png. No app code, provider flow,
  credentials, database, deployment or other analytics setting changed.

## GA4 Reporting Domain Decision - 2026-10-09

- Latest user instruction: defer activation and live verification of the prepared
  flexdrive.ge GA4 scope and www redirect until the flexdrive.ge domain cutover.
  At that checkpoint bind DNS/TLS/hosting, deploy/verify the redirect, set canonical
  siteUrl, and connect/verify read-only GA4 reporting with the exact domain scope.
  Do not treat prepared code as an already active live integration.
- User explicitly chose ONLY flexdrive.ge for dashboard GA4 reporting, excluding
  old DigitalOcean/Vercel/localhost history. Reuse property 538949234, stream
  G-CKQC30CKYJ and GTM-MVNFL9TH. Browser read-only audit confirmed those IDs.
- business/ga4.py prepares runReport bodies with hostName EXACT flexdrive.ge;
  additional filters use AND so they cannot widen the source. This is preparation
  only: no Google credentials, live API requests, new business API route or UI
  connection yet. Future connector must use this scope and include it in caching.
- Paired frontend server middleware prepares a 308 www.flexdrive.ge -> HTTPS
  flexdrive.ge redirect for GET/HEAD, preserving path/query. Main/local/preview
  hosts, forwarded-host headers and POST callbacks do not trigger it.
- 2 backend scope tests, 3 frontend redirect tests, scoped ESLint and frontend
  typecheck passed. No servers, browser tests, DNS/TLS/hosting or deploy changes.
  Domain binding/restricted-access verification remains in the agreed cutover.
- GA4 domain filter does NOT remove test orders from DB financial reports.
  Actual launch/report start date is undecided; do not guess it or delete history.
- Audit findings remain separately pending: mixed source hosts, empty unwanted
  referrals (subsequently fixed below), internal filter Testing, consent
  signals inactive, add_to_cart/purchase delivery unverified in last 28 days,
  missing search-result count tracking. Do not resolve other issues automatically.

## GA4 Bank Referral Exclusion Saved - 2026-10-09

- User explicitly authorized this browser configuration change. In the existing
  G-CKQC30CKYJ stream's Google tag, saved List unwanted referrals with ONE condition:
  Referral domain exactly matches payment.bog.ge. Observed Configuration saved
  and reopened the panel to verify the persisted exact-match value.
- Screenshot: artifacts/analytics/ga4-bog-referral-saved.png. No other analytics
  setting, consent policy, GTM workspace publish, app code, payment/provider flow
  or deployment changed. This verifies configuration persistence, not a new
  end-to-end bank-return attribution test. Existing historical attribution is
  not rewritten automatically. Other audit findings remain pending separately.

## Business Dashboard Operations - 2026-10-09

- User authorized stage 3 after reviewing sales/finance. Protected GET-only
  business operations API and paired frontend `/business/operations` are implemented.
  Current snapshot: physical returns, owned receipt-lot balances/age/history cost,
  saved payment attempts/issues and latest stored Cross Motors/EasyWay results.
- Independent 20-row pages and return/payment filters; full matching totals.
  Restored allocations do not consume stock. Unknown costs remain unknown;
  negative lot balances are flagged. Private supplier IDs/PII/provider JSON and
  raw errors are excluded. Missing sync history is not proof of failed scheduling;
  EasyWay omits unchanged successful checks. No live bank/provider checks or actions.
- 44 focused backend tests pass on disposable SQLite; 33 frontend tests, scoped
  ESLint/typecheck/template compilation pass. Compiled CSS includes all 110 static
  operations utilities; 17 public manifest roots do not statically import its API
  code. Local frontend build passed; the next checkpoint is user browser review.
- No real business-data/schema/env/credential, provider, remote DB, deployment or
  push changes. No browser/dev server started; user reviews each completed stage.
  Do not begin stage 4 automatically. Do not create branch/worktree.
- User deferred combining delivery/buffer profit and full/net business profit until
  discussion with their accountant and agreement on calculations. Preserve existing
  separate financial figures. See docs/BUSINESS_DASHBOARD_STAGE3.md and the plan.
- During review user explicitly requested reusable `BaseSelect` for dashboard
  dropdowns. Both operations filters now use it; retain this shared component pattern.
  Short payment labels have explanatory hints; ordinary paid transactions remain
  in sales/finance, while stored review issues can include paid transactions.

## Production Returns Migrations - 2026-10-08

- User confirmed code pushed and explicitly authorized migration-only production
  rollout using the supplied DigitalOcean database. Pending plan contained only
  catalog.0027 and commerce.0035/0036; pricing dependencies were already applied.
- Applied these three migrations in one committed PostgreSQL transaction with
  bounded lock/statement timeouts and exact target/dependency guards. Verified
  owned-stock field, all five return/inventory tables and required admin permissions.
  All-app migration plan is now empty.
- No demo orders/data, bank/supplier/carrier requests, credential/config edits or
  deployed-browser checks. Production schema is ready; this is not a claim of
  real bank refund verification. Staging had already applied these migrations.

## Staging Returns Schema Verified - 2026-10-08

- After user-confirmed push, connected only to the explicitly supplied Neon staging
  database. Both return-target and all-app migration plans were already empty.
  Confirmed catalog.0027 and commerce.0035/0036 applied; no migration rerun needed.
- Read queries succeeded for owned balance and all five return/inventory tables;
  required return view/change and owned-stock view permissions exist.
- No database writes, demo orders, bank/carrier/supplier calls or production access.
  User requests migration-only rollout, without creating remote test data.

## Offline Returns Walkthrough - 2026-10-08

- User explicitly forbids real bank/supplier/carrier requests during walkthrough.
  Ordinary admin refund buttons remain real: never use them for this demo.
- Standalone scripts/returns_preview.py creates a fresh temporary SQLite DB,
  three synthetic BOG-shaped orders (TEST-01/02/03), and a disposable auto-login
  superuser. Binds only 127.0.0.1:8011, with an unmistakable Georgian yellow banner.
  No existing database/env/credentials changed. Do not expose/proxy this server.
- In the preview process only, BOG transport is simulated; status check completes
  the fake refund. Outbound socket connections/DNS blocked before Django startup;
  email/caches/storage local, browser external subresources blocked by CSP.
- --check passed all three complete admin flows, stock/payment finalization and
  outbound socket/DNS denial checks. The server uses a separate fresh DB, leaving
  its three demo orders untouched for user review. Browser review remains pending.
- See docs/RETURNS_OFFLINE_PREVIEW.md. Stop the preview process after review;
  normal user-started servers must remain running.

## Return And Inventory Admin Lists - 2026-10-07

- Registered read-only OrderReturn (დასაბრუნებელი ნივთები) and OwnedStockLot
  (FlexDrive-ის მარაგი). No schema change or manual stock editing. Return lines
  remain inline-only. Order actions remain the only receipt/refund mutation path.
- Return list defaults to awaiting; received/all-history filters preserve history.
  Shows products/quantities, linked order details, receipt and separate payment
  state. Details link to the existing permission-checked receipt action and order.
- Stock list defaults to positive remaining lots, with empty/all history filters,
  received and remaining quantities, company code and source-order link. Balance
  subtracts non-restored sale allocations; each row is a receipt batch, explicitly
  explained in Georgian. Search supports product, company SKU and source order.
- View permissions enforced, accountants stay report-only. History cannot be
  added/edited/deleted in these admin sections. Existing foundation admin test
  updated to reflect read-only registration instead of inactive models.
- SQLite checks: 20 foundation/customer-return tests passed; 3 new list tests
  passed after correcting test expectations for Georgian label capitalization
  and switching the accountant fixture to an ordinary viewer for access checks.
- User explicitly deferred BROWSER verification: do not start a server or open
  browser for this stage. User will start backend and open admin in Chrome first;
  then jointly review the three agreed scenarios. No real provider/remote work.

## Dispatched Return Actions - 2026-10-07

- Order admin now exposes Georgian return start for paid shipped/delivered orders,
  then receipt/inspection while awaiting goods. Start records intent only; GET
  and invalid submissions do not mutate stock/payments. Order-change permission
  is enforced on all action endpoints.
- Full receipt requires saleable + unsaleable counts equal every expected line.
  Only saleable units credit owned inventory. Identical receipt retries are safe.
  Refund becomes available only after receipt; the server enforces this on direct
  requests too. Receipt does not itself send a bank request.
- Customer-return refund form omits supplier-procurement questions. Dedicated
  bank finalization cancels the order without crediting stock a second time or
  restoring purchased supplier inventory. Existing pre-dispatch paths preserved.
- 23 focused SQLite tests pass (4 new dispatched-flow tests plus 19 previous
  refund tests), including real admin routes with mocked bank, invalid receipt,
  permissions, unreceived refund denial and repeated receipt/bank completion.
- No migration, business-data edit, real provider request or remote change.
  Next: operational waiting/owned-stock lists and integrated browser review.
  Return cancellation/restart is not implemented; rollout checks remain separate.

## Pre-Dispatch Return UI And Refund Integration - 2026-10-07

- User clarified Georgian text applies ONLY to this return workflow, not the
  entire admin. User wants focused implementation/checks, no legacy fixture audit.
- Order refund button now opens a Georgian confirmation page: whole-order
  procurement choice (no initial selection), product quantities, full amount,
  consequences and required non-dispatch confirmation. All-owned orders hide
  the unpurchased choice. Existing choice stays locked across retries.
- Admin refund preparation atomically records the case/physical on-hand receipt
  before requesting BOG. Unpurchased releases source stock only on confirmed
  refund; on-hand credits owned stock immediately and finalization does NOT
  credit it again or release purchased supplier holds. Bank timeout/rejection
  retains receipt history. Repeated requests reuse the existing bank action/key.
- Linked payment-admin refund route redirects to order confirmation; no bypass.
  Dispatched returns remain blocked pending the next receipt workflow stage.
  Return cases freeze manual fulfilment, new EasyWay submission and tracking
  advancement even if bank rejection restores payment status to paid.
- Order return banners and bank-status check labels/messages are Georgian.
  No schema, business-data, provider or remote changes in this stage.
- 19 focused refund tests passed (7 new); existing UI assertions updated to the
  intended Georgian form/required choice. Next: dispatched return start/receipt,
  then operational waiting/owned inventory lists. No full-admin translation.

## Returns Inventory Selling Stage - 2026-10-07

- User clarified ALL existing orders are test orders. Site is deployed but not
  publicly launched/on its own domain. Do not add elaborate historical-order
  compatibility solely for them; no data reset requested or performed.
- Own-stock allocation implemented in cart, buy-now and verified BOG finalization.
  Product.owned_stock_qty is separate from external stock_qty; one owned unit is
  sellable without the external five-unit reserve. Public API shapes unchanged.
- OrderItemInventory stores external quantity/source and exact allocated cost;
  OwnedStockAllocation consumes FIFO receipt lots. Combined checkout reservations
  reserve quantity, not specific lots; actual source/cost fixed at finalization.
  Owned-only sales create no supplier hold. Pre-dispatch cancellation restores
  the same sources once. Receipt-driven cases cannot use old refund/restore routes
  until the next dedicated finalizer stage. New operational UI remains disabled.
- Supplier regular/bulk sync preserves owned stock; missing-feed handling zeros
  external stock and retains owned products. Only supplier-auto-archived products
  can reopen on receipt/restoration; manual visibility choices are retained.
- Accounting uses exact total allocated cost; original supplier snapshots stay
  unchanged, unknown costs remain NULL, resale receipts retain lot provenance.
- Applied catalog.0027 + commerce.0035/0036 LOCAL SQLite only, with ignored backup
  local-docs/returns-stage3-backup-7r5l_yzn/db.sqlite3. Old columns across 33 existing
  catalog/commerce/accounts tables verified unchanged by hashes; target plan empty.
- Tests: 77 foundation/refund/hold/accounting passed; final inventory/callback/hold
  suite 79 passed, 1 PostgreSQL concurrency skipped; search/accounting UI/export/
  migration suite 87 passed. Broader old SKU-fixture and category-price failures
  reproduced on unmodified HEAD. PostgreSQL runtime/browser checks remain.
- No remote mutations, real bank/supplier calls, push or deployment. Next is stage
  4 pre-dispatch Georgian refund choice + source-aware bank finalization, followed
  by dispatched receipt workflow and operational lists. See the detailed plan.

## Returns And Owned Inventory Foundation - 2026-10-07

- User approved staged implementation of full-order returns and FlexDrive-owned
  stock, with Georgian admin UI. Procurement selection is ONCE per order.
  Unpurchased cancellation releases supplier reservation; bought/on-hand goods
  go directly into owned inventory; dispatched goods require receipt/inspection
  before any refund request. Do not enable incomplete flows between stages.
- First checkpoint implemented only inactive foundation: OrderReturn,
  OrderReturnLine, immutable OwnedStockLot and internal commerce/returns.py receipt
  services. No admin registration/routes, bank/carrier integration or changes to
  checkout, stock availability, supplier holds/sync or existing refund behavior.
- commerce.0035 adds only new tables/constraints; created and tested, NOT applied
  to local business DB, staging or production. No legacy procurement backfill.
- 16 new foundation + 24 existing refund/supplier-hold tests pass on disposable
  SQLite. Migration drift and whitespace checks pass. PostgreSQL/browser pending.
- Next is source-aware inventory selling (all checkout/callback paths), then
  refund integration, returns UI and end-to-end checks. Lots are not yet available
  to customers. Preserve original historical costs, supplier safety reserve/hold
  behavior and intentional catalog publication controls when integrating.
- Detailed stages and invariants: docs/RETURNS_IMPLEMENTATION_PLAN.md.

## Catalog Search Year And Local Browser Verification - 2026-10-07

- Free-text search now extracts a single unambiguous standalone year (1900-2100)
  after resolving a vehicle and checks the inclusive ProductFitment year range.
  Model numbers such as Peugeot 2008 and standalone numeric IDs remain searchable.
  Engine and year must match the same fitment; universal products retain their
  existing behavior. Description/title year mentions cannot bypass compatibility.
  Explicit API filters still constrain search. No migration or product edit.
- Georgian model spellings with a trailing ი (ფორესტერი) also resolve to their
  Latin model names. Other product-word matching is unchanged in this follow-up.
- Deployed mobile close/reopen worked when checked; the earlier reported bug was
  in the unshipped local stale-response changes. Added explicit reload on mobile
  open plus three tests, preventing that regression when the changes are deployed.
- 62 backend search/cache/internal-SKU tests and 15 frontend tests pass; frontend
  typecheck passes. Search stock fixtures now exceed the five-unit reserve so
  ranking/stock-filter tests actually exercise customer-available stock.
- Extended audit uses every fitment and adds start/end-year name combinations:
  2,037 products, 25,091 membership checks / 16,316 distinct queries, zero failures
  and no length skips. Separate read-only comparison of 216 vehicle/year queries
  against saved fitments found no missing or extra products.
- Browser verified user-started https://localhost:3000: no-year Forester cover
  search 4 results, 2019 gives 2, full LH name gives 1 in dropdown and catalog;
  2018 gives 2 covers for 2012-2018, 2020 gives none. Original full LH name gives 5.
  Mobile 375px reopen/route-query loading, rapid input replacement, reordered Latin
  spelling, compact company SKU and clear-search behavior verified. Viewport reset.
  Temporary agent-started servers were stopped; user-started servers left running.
  Production was not changed; push/deploy and PostgreSQL runtime verification remain.

## Catalog Search Full Audit - 2026-10-07

- Supersedes the narrower same-day fragment fix below. Search now requires all
  meaningful words in any order, normalizes whitespace/punctuation/pasted invisible
  characters and Georgian uppercase, and uses bounded per-word Latin patterns.
- Whole-word side/placement aliases support legacy names without matching LH inside
  unrelated words. Numeric name terms remain distinct; identifier prefixes work.
  Shared/prefix vehicle matches retain all candidates and scope models to the make.
  Literal name/identifier matches survive accidental vehicle interpretation;
  explicit catalog filters and supplier-SKU privacy remain intact.
- Exact code/name results precede partial matches/stock preference during search.
  Standard FD codes support compact/spaced spelling; max query length is 255 to
  accommodate Product.name. Default listing stock order is preserved.
- Paired frontend HeaderSearch invalidates stale/debounced requests immediately on
  input change/clear/close/unmount. 12 actual-Vue search tests and typecheck pass.
- Read-only SQLite-only `audit_catalog_search --fail-on-missing --output <json>`
  checks every public product's names/variants, vehicle combinations and public IDs.
  Final local sweep: 2,037 products, 20,280 membership checks / 12,117 distinct
  queries, zero failures and no length skips. Initial broad sweep had 2,183 missing
  memberships (including 47 full-name checks); these are cases, not distinct bugs.
  54 backend search/cache/internal-SKU tests pass. See docs/CATALOG_SEARCH.md.
  No catalog/schema or remote changes. Both deployments and deployed-site/
  PostgreSQL verification remain pending; no browser/server session was started.

## Catalog Full-Name Search Fix - 2026-10-07

- Reproduced zero results for `სარკის ქვედა ხუფი (LH)` locally: parsing removed
  the middle placement word and incorrectly searched the adjacent phrase `სარკის ხუფი`.
- Search now requires all original product phrase fragments around extracted
  vehicle/attribute terms, preserving adjacency within each fragment. Normalize
  bracketed attribute tokens and ignore standalone copied-name separators.
- Dropdown and catalog APIs now return 5 matching LH covers locally; RH isolation
  and the supplied rear-bumper example verified. 28 search/cache/internal-SKU tests pass.
  No data/schema/frontend or remote changes; production deployment remains pending.

## Accounting Production Migrations - 2026-10-04

- After user-confirmed production code deployment, applied only commerce 0033
  (historical purchase-cost fields) and 0034 (accounting report permission) to the
  explicitly supplied production database, in one transaction. Catalog pricing
  dependencies were already applied; no pricing reset performed.
- Verified the target migration plan is empty, new fields query successfully and
  view_accounting_report permission exists. Existing product/category/order/item/
  payment/user column values verified unchanged using pre/post row hashes.
- No demo data or accountant account created; their creation remains deferred.
  Deployed production browser verification was not performed.

## Accounting Buyer Details And Optional Purchase Columns - 2026-09-30

- Order headings show saved buyer_type and, for legal entities, saved
  company_is_vat_registered (yes/no; null remains explicitly unspecified).
  XLSX includes both buyer columns for sales and refunds; no checkout changes.
- `show_purchase` checkbox defaults off, hides gross purchase unit/total columns
  including order/period totals. Net cost and product profit remain visible.
  Checkbox submits the GET form; pagination/export URLs retain the selection.
  XLSX omits hidden columns entirely using the same column selection helper.
- 53 existing access/UI/export tests plus 2 new visibility/buyer parity tests passed.
  No migration or remote changes in this stage; browser visual review remains.

## Accounting Staging Preparation - 2026-09-29

- User authorized staging accountant access and demo data. Commerce 0034 and its
  dependencies were already applied (migration plan empty); no migration run needed.
- Created staging `accountant` in `FlexDrive Accountants`, active staff/non-superuser,
  with only `commerce.view_accounting_report`. Password supplied in session only.
- Seeded 36 marked orders, 72 distinct product lines, 42 mock payment/refund events,
  April-September 2026. Existing catalog products/categories and pre-existing
  orders/items/payments verified unchanged by row hashes in the same transaction.
- Local code against staging DB verified accountant login, redirect, report and
  XLSX. Deployed-site browser verification remains outstanding. Production untouched.
- `accounting_demo --staging` permits only the exact approved Neon staging host
  and neondb database. Default stays SQLite-only; all other remote targets denied.
  `--staging --delete` retains existing marker/link safety checks. Three demo
  creation/cleanup/remote-guard tests pass. Push this command/test change as well.

## Accountant Access - 2026-09-29

- User explicitly authorized the previously deferred accountant account stage.
- Local SQLite account `accountant` belongs to `FlexDrive Accountants`, with only
  `commerce.view_accounting_report`; active staff, never superuser. Credentials
  were provided privately in conversation and must not be recorded in files.
- Login redirects to the accounting report. Filters/export and own password change
  are allowed; other admin routes are denied, with sidebar/site links hidden.
- Migration commerce.0034 applied locally only. No staging/production account or
  deployment performed. 51 access/export tests passed; actual local account login,
  redirect, report, XLSX and forbidden product/user pages verified with Django Client.

## Accounting Excel Readability

- Export now starts with FlexDrive report title, exact period, selected status,
  order count and name/SKU filter; includes GEL/VAT/timezone and relevant date/sign
  semantics. Table header is row 7; data begins row 8. Flat spreadsheet retained.
- Alternating pale bands follow complete financial-event groups, not individual
  product rows. Dark title/header/total, wrapped labels, tuned column widths,
  numeric 2-decimal money with red parenthesized negatives. Freeze first 7 rows
  and 4 identity columns. AutoFilter excludes the static report total.
- Landscape A3 print setup fits width, repeats title/header rows, adds page numbers.
  No dependency, calculation, data or permission change. 32 focused export/UI/demo
  tests passed, including metadata, banding, frozen panes, numeric/sign safety,
  correct totals and filters. Actual desktop Excel rendering not checked.

## Accounting Order Blocks - Latest UI

- User found repeated order numbers confusing. UI now uses a bordered block per
  financial event: one order heading/date/status, product count and unit count,
  product-only table, subtotal, then delivery/buffer/full order amount once below.
- Paginate 20 complete event blocks, never split an order's products across pages.
  All-mode original receipt/refund remain separate dated/status-labeled blocks;
  grouping uses transaction IDs, not display text. Period totals cover all pages.
  SKU search still product-only and hides order fee footer. XLSX remains flat for
  spreadsheet filtering with identical underlying rows and totals.
- 30 UI/export/demo tests passed, including order-boundary pagination. Browser
  verified 3 products/4 units in one block, one order heading, 795 GEL total,
  desktop fit and mobile overflow containment. No real data/schema/remote changes.

## Accounting Product Name Search

- Existing SKU input now labeled product name or SKU; substring search includes
  saved product_name as well as both SKUs in DB and line filtering. Same export
  filters and product-only totals. Two focused name/export/SKU tests passed.
- Verified local two-item example: FD-DEMO-202609-32, paid September 6 2026,
  DEMO-FD-32-1 mirror 110 GEL and DEMO-FD-32-2 brake pad 170 GEL; full order 301 GEL.
  Select Sept 6 start/end, paid, blank search to see both rows and shipping together.

## Accounting Markup Percentage Removed - Latest Decision

- User removed the markup-percent column again. Ledger UI and XLSX retain product
  profit excluding VAT (before other expenses), but no percent column or explanation.
  This does not change catalogue markup pricing or internal calculation precision.
- Multi-item orders remain adjacent product rows sharing order number. Delivery,
  buffer and full order amount appear only on the first row. Existing filters and
  72-line demo dataset unchanged. 26 accounting UI/export/demo tests passed.

## Accounting Filters And Expanded Demo - Latest Decision

- Restored day/month ranges and direct SKU substring search (company or supplier
  SKU, case-insensitive). SKU selects only matching product lines, not sibling
  products. In SKU mode order-level shipping/buffer/full payment columns and totals
  stay blank: these cannot be attributed to one product without invented allocation.
- Added "all": confirmed original receipts plus confirmed refunds by event date;
  refunds negate quantities and line/order totals, preserving positive unit prices
  and markup %. Net totals subtract refunds exactly once. Paid-only still excludes
  any order with completed refunds. Refunded-only displays positive reversals.
- Added markup-percent column (15 -> 35 gives 133.33%); existing product profit is
  VAT-exclusive markup before other expenses (16.95), not net company profit.
  Percent is not summed. Excel shares all filters, signs and numeric cells.
- Local demo refreshed atomically: 36 orders, 72 distinct product SKUs/lines,
  42 mock transactions across April–September 2026, 1/2/3 lines per order and varied
  quantities/prices. 6 refunded orders; paid-only shows 30 orders/54 lines. All view
  has 90 event lines and net 10888 GEL; refunded-only 2183 GEL. Unrelated order,
  item and transaction values verified unchanged. No stock/providers/users affected.
- 25 UI/export/demo tests passed, then two focused export-filter/demo tests passed
  after adding exact signed XLSX/markup/SKU assertions. No schema/remote changes.
- Isolated browser QA confirmed day/month visibility, all-status signed totals,
  unchanged totals across pages and exact SKU-only rows. Preview server removed.

## Single Accounting Ledger - Latest User Decision

- Replaced all accounting tabs with ONE product table, start/end dates and only
  successful/refunded status filter. Fixed 18% VAT; one-sheet XLSX matches table
  and includes full-period totals at bottom. No search/month-mode/tax selector.
- Successful uses confirmed payment date and excludes any order with a completed
  refund, including refunds outside selected period. Returned uses refund date.
  Unpaid/orphan orders are absent. GEL ledger only. Delivery/buffer and full payment
  amount appear on first product row only; quantity/cost/sales/profit totals cover
  all pages. Purchase cost is not evidence of supplier cash settlement.
- commerce/accounting_ledger.py reuses validated saved order/payment facts. Partial
  or ambiguous refund allocations do not invent product-cost/profit reversals.
  Internal arithmetic safeguards remain, with no accountant review UI.
- 43 focused tests passed; isolated browser QA confirmed one table/no tabs,
  successful/refund filters, totals and XLSX download. Temporary preview removed.
- Local marked demo batch safely recreated with ALL purchase costs populated;
  unrelated orders verified unchanged. July–September successful: 5 orders,
  6 items, gross 286, purchase gross 90, product profit 101.70 GEL. Returned:
  1 order / 2 items, gross 93, purchase gross 30, profit reversal 33.90 GEL.
- No new schema, remote changes, or accountant account. User review remains next.

## Accountant Review Section Removed - Latest Decision

- User removed the accountant-facing exceptions/review concept entirely. No review
  tab, undated global query/count, issue-note columns, unallocated/unknown-cost alerts
  or review worksheet in XLSX. Four remaining sections/sheets: summary, orders,
  products, payments/refunds. Preserve internal arithmetic/allocation validation;
  do not invent missing amounts or change operational payment recovery behavior.
- Orders are one row per order; products are one row per order item; cash is one
  row per confirmed payment/refund event. User requested explanation of overlap,
  not authorization yet to merge these three remaining sections.

## Accounting Simplification - Latest User Decision

- User confirms FlexDrive is a VAT payer and explicitly requires fixed 18% in
  accounting from the start. Removed unknown/scenario selector; stale tax_mode URL
  parameters are ignored. UI and XLSX always use 18% for purchase/sale calculations.
- Accountant sees only orders/items backed by confirmed captured sale/capture or
  confirmed refund records. Pending/failed/authorization-only orders are excluded,
  including the pending demo order (retained in DB, hidden from accounting).
- Remove fulfilment states from accounting; show only paid/refunded derived from
  confirmed events, not mutable delivery/payment workflow flags. Products also
  identify paid/refunded. Normal operational order admin is unchanged.
- Main summary displays confirmed cash totals and known product markup less
  confirmed refund markup. Removed duplicate order-created summary cards from UI.
  No new migrations, account permissions or remote deployment. 41 focused tests pass.
- This overrides earlier notes requiring unknown VAT/scenario UI and showing all
  order statuses. Dedicated accountant account is still deferred for user review.

## Domain Cutover Decision - 2026-09-28

- 2026-10-09 follow-up: activate and verify prepared www.flexdrive.ge ->
  https://flexdrive.ge redirect and flexdrive.ge-only dashboard GA4 reporting
  at this cutover, including the required read-only reporting connection.
- User deferred BOG reconciliation scheduler setup until migration to flexdrive.ge; do not provision it before that stage.
- flexdrive.ge must initially remain restricted to authorized testers, not publicly open. Establish and verify access protection before exposing the domain; noindex alone is not access control. Account for direct hosting URLs and required bank/provider callbacks without exposing the storefront.
- After restricted domain cutover, update domain-dependent configuration/URLs (frontend/backend origins, OAuth redirects, reCAPTCHA, email links, bank redirects/callback where applicable), configure payment reconciliation scheduler, and complete deferred integration/analytics checks before public launch.
- Cross Motors category-warning investigation confirmed existing category assignments are preserved; new supplier products are created Draft in category "ახალი" for manual categorization. Warning text is misleading, not evidence of category reassignment. No importer code or data changed during review.

## Production Progress Confirmed by User - 2026-09-28

- Live browser audit on 2026-09-28: backend app has only two Job components, crossmotors-sync and easyway-tracking; no BOG reconciliation job in this app or its displayed job history. An external scheduler was not checked.
- Both triggers are `0 0 * * *` in Asia/Tbilisi, while wrappers calculate UTC dates. This differs from documented UTC trigger: EasyWay first due execution is October 3 at local midnight, rather than October 2 UTC. Normalize timezone before relying on documented due dates.
- Latest Cross Motors scheduled run succeeded September 28 local time: 2030 updated, 0 created, 0 archived; category inference warnings remain in log for separate review.
- Latest EasyWay run succeeded by skipping under the ten-day wrapper; actual Django tracking command/provider/DB access is not proved by that skip. Neither job has component alert policies; app alerts shown were Failed Deployment and Failed Domain Configuration only.
- Audit was read-only: no job created, triggered, or schedule changed.

- User confirms contact and receipt environment variables were added last week.
- User observed successful Cross Motors sync reports in production admin; sync runs successfully at the longer pre-launch interval. Reduce cadence at launch as planned.
- User has not created orders/payments for current verification. No EasyWay report is expected for empty/skipped/unchanged successful scheduled runs.
- User recalls enabling payment reconciliation cron, but current live scheduler configuration and execution have not been verified. Do not state it is disabled solely from older preparation documents. Payment reconciliation stores per-payment issue/attempt fields and optional problem emails, not a batch report for every execution.
- Older handoff/deployment documents contain historical setup status; reconcile with these confirmations and live evidence before proposing repeated setup.

## Production Analytics Follow-up - 2026-09-24

- Existing GTM container GTM-MVNFL9TH and GA4 stream G-CKQC30CKYJ are reused for production; no separate property/container is required by the current plan.
- Production frontend GTM ID was corrected and deployed. Browser confirmed GTM, GA4 and Meta Pixel script loading, not end-to-end event delivery.
- User explicitly deferred full analytics verification until migration to flexdrive.ge and completion of site flows. Revisit page views/search/product/cart/checkout events, paid purchase values/company SKUs and browser/server deduplication then.
- Cookie consent handling/revocation remains outstanding; do not treat script loading as completion of analytics readiness.
- Cash-on-delivery is disabled by product decision and excluded from this verification scope.

## FlexDrive Internal SKUs - 2026-09-23

- Existing `Product.sku` remains PRIVATE supplier/legacy identity for imports,
  comparisons, supplier API and image transfer. Public product/cart/buy-now `sku`
  and `display_sku` expose ONLY `internal_sku`, with no supplier fallback. Public
  search no longer matches supplier SKU. Admin shows/searches both codes.
- Browser analytics and server Meta purchase IDs use company SKU. New BOG basket
  IDs also use company SKU; private payment/order snapshots preserve both codes.
- Root category groups 01–08 match the supplied workbook. Children inherit root
  group. `SkuSequence` retains high-water marks; admin save with a mapped category
  assigns `FD-XX-NNNN` atomically. Imports never allocate. Company code is readonly
  in admin and survives category changes/stale saves. Deleted numbers are not reused.
  Publishing without a company SKU is blocked in form, bulk action and database.
- Public slugs/canonicals/sitemap use FD codes. Stored slugs stay unchanged and old
  links still resolve. Do not expose the stored supplier-bearing slug publicly.
- Local migrations `catalog.0022`–`0024` and `commerce.0032` applied; 2,037 pairs from
  `FlexDrive_Prices_Paired_Updated.xlsx` imported locally, all matching, no conflicts.
  Existing values across all 26 catalog/commerce tables verified unchanged.
  Staging subsequently prepared with catalog.0022–0024 and commerce.0032, all
  2,037 workbook mappings imported. Existing staging test1234 assigned FD-01-0216
  from its lighting category; group 01 counter is now 216. Other existing product,
  category and order values verified unchanged by hashes in one transaction.
  Staging commerce_orderitem.internal_sku has SQL DEFAULT '' for old deployed
  checkout compatibility until code deployment. No code push/deploy performed by
  the agent. Unrelated pending pages migration was not applied.
- Production subsequently prepared: catalog.0022–0024 and commerce.0031–0032 applied
  atomically; all 2,030 existing products received their exact workbook codes.
  Seven workbook products absent from production were not created: CM-000537,
  CM-000860, CM-000974, CM-000975, CM-001065, CM-001155, CM-001156. Counters use the
  full workbook maxima, protecting these numbers from reuse. On return, assign their
  reviewed original mapping explicitly. Old product/category/order/order-item values
  verified unchanged by hashes. Production SQL defaults '' on orderitem.internal_sku
  and paymenttransaction.reconciliation_issue preserve old deployed insert behavior.
  No cron, bank/email call, or code deployment performed. Backend then frontend
  deployment and browser verification remain outstanding.
- `import_internal_skus --input <xlsx>` is dry-run by default; `--commit` fills
  unassigned codes atomically. It refuses duplicates, missing products, collisions
  and replacement of existing assignments. Only SKU columns are read for import.
  Supplier refreshes preserve assigned codes. Import also advances group counters.
- New COD/card orders snapshot both codes. Old orders/receipts and pre-migration
  payment snapshots retain original identifiers; no historical backfill. Admin
  supports both codes. See `docs/INTERNAL_SKUS.md` for rollout and verification.
- Latest verification: 153 focused tests passed, then 11 allocation/URL tests passed
  after extra sitemap/group coverage; PostgreSQL concurrency test skipped on SQLite.
  Frontend typecheck passed. Broader legacy tests have stock,
  delivery and catalog expectation failures; representative failures reproduced on
  unmodified HEAD; old Published-product fixtures now also need company codes.
  Browser and production PostgreSQL verification remain pending.
- On remote rollout apply catalog 0023 and commerce 0032, import reviewed SKU mapping,
  then catalog 0024. The latter refuses Published products without company codes.

## Payment Reconciliation Preparation - 2026-09-23

- User authorized preparing monitoring now; cron activation remains deferred.
  `reconcile_bog_payments` checks stale/unresolved BOG SALE transactions through
  the existing verified finalizer. It never initiates a charge or refund.
- Migration `commerce.0031_payment_reconciliation_monitoring` adds operational
  lease/attempt/issue/notification fields. Deploy migrations before command/admin use.
  Applied locally; 90 targeted monitoring/callback/payment/refund tests passed
  (including the added lease-expiry case). Migration 0031 also confirmed on staging
  and applied on production during SKU preparation; scheduler remains disabled.
- Empty/dry-run batches make no bank requests or send emails. Paid-without-order
  and missing-bank-ID cases require admin review, not blind order recreation.
- Per-payment leases, apply-time locking and state rechecks protect overlapping
  runs and callbacks. Refund/cancel workflows retain existing behavior.
- Admin displays/filter issues; optional `BOG_RECONCILIATION_ALERT_EMAIL` defaults
  empty (disabled). Problem-only emails use existing delivery, throttled per payment
  and unchanged issue to 24 hours. Job failure/nonexecution alerts are also required.
- No cron provisioned/enabled, no real bank/email calls or remote changes made.
  Production PostgreSQL concurrency verification and activation remain pending.
  Instructions: `docs/PAYMENT_RECONCILIATION.md`. This supersedes the older deferral
  of implementation below, but preserves deferred scheduler activation.

## EasyWay Tracking - 2026-09-22

- EasyWay sync reports: `commerce.EasywaySyncReport`, local migration `0030` applied.
  One private report per changed/problematic batch (or manual refresh), no empty,
  dry-run, skipped-only or unchanged-success reports. Exact counts, up to 50 details,
  safe order links, read-only admin with permission-controlled deletion. Report deletion
  never changes orders/history. Deploy migration before updated command/admin use.
  55 report/tracking/client/shipment tests pass; no remote API calls made for reports.

- `commerce/easyway_tracking.py` reconciles carrier history into existing order
  statuses. No customer-facing carrier text or new public serializer fields.
- `new` preserves the current order state; `taking` advances to processing;
  `taken/in_store/taken_store` advance to shipped; `delivered` advances to delivered.
  `canceled` records carrier cancellation only, with no order/refund/stock action.
- Paid-only forward progress; cancelled/refunding orders and local shipment
  cancellation are protected. Unknown/ambiguous events require admin review.
- Admin refresh and cron share a per-order database lease with short apply-time
  row locking. Preserve tracking fields when saving an older admin form.
- Local migration `commerce.0029_easyway_tracking` applied. 71 targeted tests pass;
  real cancelled shipment tracking was read successfully. Production migration,
  pickup/delivery lifecycle and production PostgreSQL verification remain pending.
- Cron command: `python manage.py sync_easyway_tracking --limit 100 --min-age-minutes 10 --max-seconds 600`.
  Pre-launch: sync every 10 days using the documented daily date-check wrapper,
  anchored to 2026-09-22; first due date 2026-10-02. At public launch switch to the
  direct command and `*/15 * * * *` (UTC). NOT provisioned/enabled.
  Empty batches make no carrier requests. Operator activation/cost review required.
- Deployment instructions and limitations: `docs/EASYWAY_TRACKING.md`.
- User deferred additional cancellation/refund features; do not expand that scope.

## Product Context

This repository is the backend for FlexDrive, an online auto parts store.

Important background:

- The project started from a copied backend of a previous online auto accessories store.
- Much of the existing business logic, API shape, admin behavior, and data model still reflects that earlier auto accessories project.
- The current product direction is a purpose-built auto parts ecommerce platform.
- Existing working ecommerce flows should be preserved unless a requested feature explicitly requires changing them.

Core backend capabilities that should be treated as valuable baseline behavior:

- Customer authentication and registration
- JWT/session-related auth behavior
- Customer profile / account cabinet APIs
- Product catalog APIs
- Cart
- Wishlist
- Checkout / orders / commerce flow
- Django admin and local admin workflows
- Security-related integrations such as reCAPTCHA, which have already been updated with new project keys
- Media/image handling and upload/storage behavior

Do not remove, bypass, or rewrite these areas casually. Preserve working behavior first, then adapt the domain model and API contracts deliberately.

## Technical Context

This is a Django backend using Django REST Framework.

Observed stack and patterns:

- Django 6
- Django REST Framework
- djangorestframework-simplejwt
- django-cors-headers
- python-dotenv based environment configuration
- Cloudinary/Pillow for media-related behavior
- Redis dependency present
- PostgreSQL driver present, with local SQLite development database present in the repository root
- Apps include areas such as `accounts`, `catalog`, `commerce`, `common`, and `pages`

Use the existing Django app boundaries before adding new modules. Prefer extending the relevant existing app when the feature clearly belongs there.

## Backend Working Rules

- Read models, serializers, views, urls, permissions, signals, and tests before changing API behavior.
- Preserve existing API responses expected by the frontend unless a coordinated frontend/backend change is being made.
- Do not change `.env`, secrets, reCAPTCHA keys, JWT signing settings, database credentials, Cloudinary credentials, or deployment secrets.
- Do not hard-code environment-specific URLs or credentials.
- Treat migrations carefully. Add migrations only when model changes require them, and keep them focused.
- Use this repository's virtual environment for Django/backend commands. Run management commands with `.\venv\Scripts\python.exe manage.py ...` from `C:\Users\kench\Desktop\flexdriveback`; do not try system `python` first.
- Do not delete existing fields or endpoints without checking frontend usage first.
- Keep validation in serializers/forms where that is the local pattern.
- Keep business rules server-side even when the frontend also validates them.
- Prefer explicit query optimization for catalog endpoints that return product lists.
- Avoid broad rewrites of working auth, cart, wishlist, checkout, or admin code during redesign-related tasks.

## Auto Parts Domain Direction

The business is no longer a generic auto accessories shop. Future backend work should move the catalog toward auto parts concepts.

Expected domain concepts may include:

- Make / model / year / engine compatibility
- OEM numbers
- Manufacturer part numbers
- Internal SKUs
- Brand / manufacturer
- Category and subcategory hierarchy
- Product condition
- Vehicle side / placement where relevant
- Fitment notes
- Stock status and availability
- Price ranges
- Search keywords and aliases
- Shipping or delivery constraints for large/heavy parts

Do not invent these fields blindly. Before adding schema, inspect existing `catalog` models and current frontend needs. When a new concept is needed, design it so it can support filtering, search, admin editing, and frontend display.

## Catalog And Filtering

Filtering will become a major feature for the auto parts store.

When adding or modifying filters:

- Keep filter parameters stable and documented through code/tests where possible.
- Validate filter values instead of silently accepting invalid combinations.
- Avoid expensive unbounded queries on product list endpoints.
- Consider indexes when adding fields that will be commonly filtered or sorted.
- Keep response payloads suitable for product listing pages: enough information for cards and comparison, without overloading each list item.
- Make frontend and backend naming consistent for categories, brands, compatibility, price, availability, and sorting.

## API Contract With Frontend

The paired frontend repository is expected at:

`C:\Users\kench\Desktop\flexdrivefront`

Frontend and backend are part of the same product effort. When changing an endpoint used by the frontend:

- Inspect frontend usage before modifying the response shape.
- Keep backward compatibility when practical.
- Coordinate breaking changes with frontend edits in the same task.
- Keep error response shapes predictable for forms and checkout flows.
- Ensure auth-protected endpoints continue to return appropriate status codes.

## Admin And Operations

The admin panel is part of the working baseline.

When changing admin-related behavior:

- Preserve staff workflows unless the task asks for a redesign or domain change.
- Make new catalog fields manageable from Django admin when appropriate.
- Keep list displays/search/filtering practical for product and order management.
- Avoid exposing sensitive fields or secrets in admin screens.

## Testing And Verification

Use tests proportional to risk.

For backend changes, consider running or adding tests around:

- Authentication and registration behavior
- Catalog list/detail endpoints
- Filters and sorting
- Cart and wishlist operations
- Checkout/order creation
- Admin-sensitive model behavior
- Security validation such as reCAPTCHA where applicable

If tests cannot be run because of local environment constraints, state that clearly in the final response.

## Session Memory

This file exists so the project context does not need to be re-explained in every Codex session. Treat it as the durable project brief for future work in this backend repository.

## Current Redesign State - 2026-05-01

- Homepage CMS data is being updated to support the FlexDrive redesign while preserving existing ecommerce APIs and admin workflows.
- `ProblemSolving` was renamed/replaced by `CategoryShortcuts`; the old problem-solving content was cleaned up. Category image upload/processing supports the frontend category card slider.
- `ValueProposition` was added as a homepage component between `CategoryShortcuts` and `OrderConfidence`.
  - Migration `pages/migrations/0041_seed_value_proposition_component.py` seeds the component, content `value_proposition_cards`, 3 content items, and homepage ordering.
  - Admin supports image uploads on each value proposition card.
- `OrderConfidence` backend content was refreshed:
  - `pages/migrations/0042_refresh_order_confidence_cards.py` updates card order/copy to process, registration, payment, delivery.
  - `pages/migrations/0043_shorten_order_confidence_registration_title.py` shortens the second title to `რეგისტრაციის გარეშე`.
  - Current expected card titles: `შეკვეთა მარტივად იწყება`, `რეგისტრაციის გარეშე`, `გადახდა შენზეა მორგებული`, `მიწოდება წინასწარ გასაგებია`.
- Staging DB was updated as of 2026-05-01:
  - `pages` migrations are applied through `0043`.
  - `OrderConfidence` title was manually set in staging DB to `შეკვეთა Flex[[Drive]]-ზე მარტივად და გარკვევით` to match local CMS content.
  - If staging UI shows old homepage text, suspect cached `get-current-content` response before changing migrations.
- Frontend no longer visually uses `OrderConfidence.content_items.icon_svg`; keep the field for compatibility unless a later cleanup is explicitly requested.

## Current Static/Legal Content State - 2026-05-15

- Static/legal/support content is being refreshed for FlexDrive while preserving existing CMS/page/component architecture. Frontend still loads backend components by route; do not replace this with hard-coded frontend copy.
- Backend migrations added for the current legal content pass:
  - `pages/migrations/0050_refresh_flexdrive_terms_content.py`
  - `pages/migrations/0051_refine_terms_account_security_copy.py`
  - `pages/migrations/0052_fix_terms_customer_contact_grammar.py`
  - `pages/migrations/0053_refine_terms_installed_part_return_copy.py`
  - `pages/migrations/0054_remove_terms_b2b_future_feature_bullet.py`
  - `pages/migrations/0055_remove_terms_warranty_reference.py`
  - `pages/migrations/0056_refresh_flexdrive_returns_content.py`
  - `pages/migrations/0057_refine_returns_unagreed_shipping_copy.py`
  - `pages/migrations/0058_refine_returns_customer_copy.py`
  - `pages/migrations/0059_refresh_flexdrive_payment_methods_content.py`
  - `pages/migrations/0060_trim_payment_methods_extra_copy.py`
  - `pages/migrations/0061_refresh_flexdrive_privacy_policy_content.py`
  - `pages/migrations/0062_refine_privacy_policy_copy.py`
  - `pages/migrations/0063_refresh_flexdrive_delivery_content.py`
  - `pages/migrations/0064_remove_contact_support_footer_settings_copy.py`
- These migrations were applied locally and on staging Neon/Postgres. If staging still displays old copy, suspect API/browser cache before changing migrations.
- Content direction by page:
  - `/terms`: practical FlexDrive rules for ecommerce use, order confirmation, payment, delivery, returns, B2B, privacy/security. Warranty references were removed because first-phase FlexDrive does not offer a warranty.
  - `/returns`: title is `პროდუქტისა და თანხის დაბრუნება`; ordinary return timing is based on product handover/receipt (`ჩაბარებიდან 14`), not purchase date; installed/used parts are assessed individually; wording avoids making returns feel automatic.
  - `/payment-methods`: reduced to 4 concise sections. Current active method is cash on delivery; card/installment/part-payment copy is future-ready but does not state those methods are already active. Refund/cancel is through the original payment channel for online methods.
  - `/privacy-policy`: reduced to 5 concise sections covering account/profile, cart/wishlist/buy-now, checkout/order, contact inquiries, reCAPTCHA, cookies, analytics/GTM/Google Ads/Meta Pixel, payment providers, delivery partners, retention/security, and user rights.
  - `/delivery`: reduced to 4 concise sections. Delivery timing starts after order confirmation; Tbilisi `1-2 სამუშაო დღე`, regions `4-5 სამუშაო დღე`; old same-day/13:00 logic was removed.
  - `/contact`: `support_intro` no longer has the redundant description about footer settings. The frontend renders this description only when CMS provides non-empty text.
- New legal content should set `ContentItem.icon_svg` to `None`. The redesigned frontend uses Heroicons and ignores backend SVGs for these legal pages.
- Placeholder company/contact data remains until registration and real support details are available. Current placeholders include `support@flexdrive.ge`, `returns@flexdrive.ge`, and `privacy@flexdrive.ge`.
- Tests updated/run during this pass:
  - `pages.test_payment_methods_page`
  - `pages.tests.GetCurrentContentAPITests.test_privacy_policy_page_includes_seeded_component`
  - `pages.tests.GetCurrentContentAPITests.test_delivery_page_includes_seeded_component`
- Next likely content/UI target: footer/contact browser QA if explicitly requested, then payment safety architecture work.

## Current Payment Safety State - 2026-05-15

- Stage 1 of payment safety is implemented as a low-risk foundation:
  - `commerce.Order` now has a separate `payment_status` field with values `pending`, `authorized`, `paid`, `failed`, `cancelled`, `refund_pending`, and `refunded`;
  - cash-on-delivery checkout and buy-now flows still create orders, reduce stock, clear cart/session, and return success through the existing flow;
  - public order summary and authenticated order list/detail serializers expose `payment_status`;
  - Django admin lists, filters, and edits `payment_status` independently from order status;
  - frontend order success, profile order detail, and profile order list display payment status, with `cash_on_delivery + pending` shown as `გადახდა ჩაბარებისას`;
  - guest users still only have the existing per-order success/status page by `public_token`; no guest cabinet was added.
- Local migration `commerce.0010_order_payment_status` was applied during this stage. Staging/prod still need this migration applied during deployment.
- The agreed generic availability copy is: `პროდუქტის ხელმისაწვდომობა შეიცვალა. გთხოვთ გადაამოწმოთ მარაგი და სცადოთ ხელახლა.`
- Payment safety work still not implemented: payment transaction records, reservation expiry, provider abstraction, online card/installment/part-payment callbacks, and refund/cancel provider flows.

## Upcoming Payment Safety Work - 2026-05-15

- Before real card, installment, or part-payment integrations go live, FlexDrive needs a carefully designed payment safety flow. This is high-priority work and must be implemented deliberately, with every step checked end to end.
- The goal is to avoid situations where a customer pays online or receives installment approval for a part that cannot be fulfilled because stock, compatibility, or order validation failed after payment.
- Required planning/implementation areas:
  - stock reservation during checkout, with expiry and release on failed/abandoned payment;
  - separate order status and payment status models/state handling;
  - payment transaction records with provider, provider transaction id, amount, currency, status, timestamps, and raw provider references where appropriate;
  - admin actions for cancelling orders, marking/refunding payments, and clearly tracking refund/cancel state;
  - provider abstraction so a manual/mock provider can exist before TBC/BOG/other real providers are connected;
  - success, failure, cancellation, callback/webhook, refund, and out-of-stock edge cases;
  - customer-facing copy for successful payment, pending confirmation, failed payment, cancelled order, refund initiated, and refund completed states.
- Prefer building the internal safety architecture before bank/provider integration. Bank APIs should plug into an already clear order/payment/refund model rather than defining the whole checkout logic.
- For card payments, prefer authorization/capture if the chosen provider supports it: reserve stock first, authorize payment, then capture only after the order is fulfilment-ready. If immediate capture is required, implement reliable full refund/cancel flows.
- For installments and part-payment providers, cancellation/refund must go through the same provider channel, not manual cash/bank transfer, unless a documented provider exception requires otherwise.
- Do not start this work casually while finishing legal/static pages. Treat it as a separate checkout/payment architecture phase after Terms/Returns/Delivery/Payment/Privacy content is stable and before production payment integrations.

## Current Supplier Import And Staging Media Workflow - 2026-07-02

- Cross Motors supplier refreshes on staging must use the fast bulk importer path, not the old row-by-row importer path.
  - Preferred staging command shape: `.\venv\Scripts\python.exe manage.py import_crossmotors_products --page-size 1000 --sample-size 0 --commit --bulk`
  - Set `DATABASE_URL` only in the command environment for the staging Neon database; do not edit `.env`.
  - Do a dry-run first without `--commit` when changing importer logic or when the supplier feed shape may have changed.
  - Use `--archive-missing` only when explicitly intended; the normal refresh used during this pass did not archive missing feed products.
- The importer now has canonical category mapping to prevent duplicate category creation:
  - Supplier lighting rows should map to `ფარები და განათება` / slug `ganateba`.
  - Supplier bumper/grille visual rows should map to `ვიზუალის ნაწილები` / slug `bamperebi-da-tskhaurebi`.
  - Engine/filter rows should map to `ძრავები და ფილტრები` / slug `dzravi-zetebi-da-filtrebi`.
  - Do not reintroduce fallback category names such as `განათება`, `ბამპერები და ცხაურები`, or `ძრავი, ზეთები და ფილტრები` as new catalog categories.
- If staging categories look wrong after an import, compare SKU-to-category assignments against local by SKU, not only category totals.
  - Ignore non-`CM-*` test products when comparing supplier catalog state.
  - For common `CM-*` SKUs, staging `Product.category.slug` should match local.
  - Local archived supplier leftovers should not be counted as active catalog parity issues.
- Product image sync from local to staging must not be done by copying local DB image paths directly.
  - Local image files are filesystem-backed under `media/`; staging image delivery is Cloudinary-backed.
  - Correct workflow:
    1. Build a local `ProductImage` snapshot keyed by product SKU, including `image_original`, `image_desktop`, `image_tablet`, `image_mobile`, `alt_text`, `is_primary`, and `sort_order`.
    2. Verify every snapshot SKU exists on staging before modifying staging image rows.
    3. Upload local image files to Cloudinary using parallel uploads. Sequential upload is too slow for the current volume.
    4. Only after all uploads succeed, replace staging `ProductImage` rows in one DB transaction: delete old rows, then `bulk_create` the snapshot rows with the uploaded Cloudinary asset paths.
    5. Verify final staging counts by SKU: expected image products, total image rows, no row-count mismatches, and no extra image products.
  - During the 2026-07-02 sync, the expected verified shape was 353 products with images, 1207 `ProductImage` rows, and 4828 Cloudinary files because each row stores original + desktop + tablet + mobile variants.
  - Cloudinary credentials must be supplied only as temporary command environment variables when needed. Never write them into repo files, `.env`, AGENTS.md, scripts, reports, or logs.
  - Temporary sync scripts/snapshots are acceptable for one-off operations, but remove them before finishing unless the user explicitly asks to keep a reusable tool.

## Cross Motors Delayed Stock Protection - 2026-07-27

- Cross Motors API stock is delayed and does not immediately reflect FlexDrive
  sales. Supplier-reported stock and FlexDrive effective stock must remain
  separate.
- `Product.supplier_stock_qty` stores the last raw Cross Motors quantity;
  `Product.stock_qty` stores effective stock after active supplier sale holds.
- Completed Cross Motors order items create a `SupplierStockHold`. The default
  hold window is controlled by `CROSSMOTORS_SALE_HOLD_SECONDS` and defaults to
  24 hours.
- Cross Motors imports must calculate effective stock as raw supplier stock
  minus active holds. Both normal and bulk importer paths must keep identical
  behavior.
- Expired holds are retired only as part of a successful supplier import.
  Supplier API failure must never increase stock from stale data.
- Cancelling/refunding a Cross Motors order releases its hold and recalculates
  from the latest supplier snapshot; never blindly increment supplier stock.
  Manual/local products retain the original stock restoration behavior.
- Django admin exposes supplier stock, active holds, customer-sellable stock,
  last sync time, hold history, and an audited confirmation-protected manual
  release action.

## Deferred Payment Monitoring - 2026-09-18

- The user explicitly deferred automatic payment reconciliation and alerts until
  the production launch phase; there are currently no real buyers. Do not
  implement or provision this work now unless requested.
- Revisit during production deployment planning: periodically check stale or
  unresolved BOG payments against the bank, using the existing verified,
  idempotent reconciliation flow. This must work even if the customer closes
  the browser; a paid cron service is not necessarily required. Choose a
  scheduler after checking hosting capabilities and cost.
- Add operator notifications and clear admin visibility for unresolved failures,
  especially confirmed paid transactions without an order. Rechecking a payment
  must not charge the customer again or blindly recreate a blocked order.
- Existing manual bank reconciliation is available in Django admin. Operators
  currently need to inspect payment transactions, not only the orders list;
  automatic monitoring/alerts are still outstanding.

## Supplier Publication And Scheduled Sync Preparation - 2026-09-22

- Both Cross Motors importer paths now create new products as Draft and preserve
  existing Draft/manual Archived status. Existing Published products still refresh
  supplier price/stock under the existing markup and sale-hold rules.
- `--archive-missing` archives only missing Published CM products and marks
  `Product.supplier_missing=True`. Only these automatically archived products
  republish on return; zero stock alone does not archive a product.
- Admin status changes and publish/draft/block actions clear the automatic-return
  marker. SupplierProductBlock continues to prevent reimport.
- `catalog.0020_product_supplier_missing` is applied locally; deployment must apply
  it before running the updated importer. Existing statuses were not changed.
- The management command locks before fetching (PostgreSQL transaction advisory
  lock; local SQLite file lock). Schedule the command rather than direct helper calls.
- Archive-enabled runs reject empty/no-importable feeds, duplicate SKUs, validation
  errors and a missing share above 20% of Published CM products. A reviewed one-off
  `--max-missing-percent` override exists; do not increase the scheduled threshold
  just to suppress a failed run. Pagination errors and changing snapshot timestamps
  also abort. Silent supplier truncation below the threshold remains a limitation.
- The planned App Platform job runs the bulk command with `--archive-missing`.
  User changed pre-launch cadence to every two days: daily UTC midnight trigger
  plus the documented calendar-parity wrapper runs the import every 48 hours.
  At launch switch to the direct command every two hours. It has NOT been
  provisioned/enabled. Instructions:
  `docs/SUPPLIER_SYNC_APP_PLATFORM.md`.
- Verification: 52 importer/publication/supplier-stock tests passed. Real supplier
  dry run returned 2030 valid rows, 0 errors and 7 missing Published local products.
  No committed supplier refresh or production change was performed.

## Supplier Sync Admin Reports - 2026-09-22

- `SupplierSyncReport` and migration `catalog.0021_supplier_sync_report` add private
  read-only admin history for committed Cross Motors command runs. Dry runs/skipped
  alternate-day launches do not create history. No email/Telegram is sent.
- Reports count new Draft products, customer-sellable stock exhaustion/return,
  archiving/restoration, and supplier price changes. Ordinary quantity changes are
  omitted; each group stores at most 50 names/SKUs plus its exact total count.
- The report and successful import commit together. Failures are saved after rollback
  with a safe phase summary. Database outages/process termination may prevent logging.
- Staff with the appropriate permissions can delete individual/selected/all filtered
  reports through Django admin's normal confirmation flow. Reports have no product
  foreign keys; deletion never deletes products or affects the next sync.

## Shared Cloudinary Product Image Transfer

- Staging and production will share the same Cloudinary cloud. Deploy the shared
  storage protection to BOTH environments before copying image references.
- `CLOUDINARY_SHARED_MEDIA` defaults to True: uploads use fresh UUID-based public
  IDs with overwrite=False; Cloudinary storage deletion becomes a no-op. Existing
  URLs remain valid. Local filesystem deletion behavior is unchanged.
- `audit_cloudinary_orphans --commit` is blocked in shared mode because it only
  checks one database. Future cleanup must account for every sharing environment.
  Unused Cloudinary files are retained for now; direct Cloudinary console changes
  are outside application protection.
- `export_product_images` / `import_product_images` transfer references and all
  ProductImage display/crop/AI settings by SKU. Source and target cloud must match.
  Import defaults to dry-run, only fills empty galleries, skips identical galleries
  on rerun, and refuses conflicting galleries. Missing SKUs require explicit
  `--skip-missing`; no products are created and no price/stock/status is modified.
- Use encoded exports for console transfer; never send credentials in snapshots.
  Instructions: `docs/SHARED_CLOUDINARY_IMAGES.md`. No schema migration required.
- Prepared/tested locally (25 image/storage tests); no remote deploy, image import,
  upload or Cloudinary configuration change has been performed by the agent.

## Individual Product Pricing - 2026-09-28

- User chose product-only markup: category markup no longer participates in admin,
  model or supplier-import pricing. Legacy category column retained unused for
  compatibility. No bulk price-setting action and no pricing-pending UI requested.
- Admin accepts customer amount or percentage with bidirectional live calculation
  and server-side verification. Supplier updates retain the individual percentage:
  supplier 100/customer 120 -> 20%; later supplier 110/customer 132.
- Empty markup means 0%, and new products default to 0%; Cross Motors still creates
  Draft products. User explicitly requested all current products start at 0%.
- Migrations 0025 (10-decimal individual percentage precision) and 0026 (zero default
  and one-time ALL-product reset) applied locally. 2,037 products now have 0%.
  All numeric prices already equalled supplier prices and stayed unchanged; every
  other product field and 26 other catalog/commerce tables verified unchanged by
  hashes. Orders/history unchanged. No remote changes or deployment performed.
- Before remote 0026, snapshot pricing; apply BEFORE setting final per-product
  prices because it resets existing markups once. No automatic data reversal.
  See docs/ADMIN_PRICING.md. Backend pricing/import/SKU checks: 55 passed, one
  PostgreSQL-only concurrency test skipped; 7 JavaScript checks passed.
- Accounting/reporting and historical cost snapshots remain a separate future task.
- Follow-up: admin markup input now displays two decimals while retaining ten-place
  storage/calculation precision. Ordinary saves and supplier-cost edits preserve
  the exact rate; explicit percentage edits replace it. 21 Django pricing tests
  and 8 JavaScript tests passed. No additional migration or price-data change.

## Staging Pricing Rollout Verified - 2026-09-28

- User supplied staging access after pushing the pricing changes. Read-only audit
  found catalog.0025 and 0026 already applied (19:01:11 / 19:01:13 UTC); no migrations
  were rerun and no database rows were changed by the agent.
- Verified PostgreSQL markup column numeric(14,10); all 2,038 products have individual
  0% and customer price equals supplier price. No invalid old_price conflicts.
- Saved a credential-free current pricing snapshot in the local temporary directory.
  This is a post-deployment snapshot, not a pre-migration backup. Admin browser/static
  deployment has not been verified in this database-only audit. Production pending.

## Production Pricing Rollout - 2026-09-28

- Applied catalog.0025_precise_product_markup and catalog.0026_individual_product_pricing
  to the user-supplied production PostgreSQL database in one verified transaction.
- All 2,030 products now have individual 0%; supplier/customer numeric prices already
  matched and remained unchanged. Percentage column verified numeric(14,10).
- Hashes verified every other product field and all 26 other catalog/commerce tables
  unchanged within the transaction. No order/history, stock, provider or scheduler
  actions. No unrelated migrations applied.
- Credential-free pre-change pricing snapshot saved locally at
  C:/Users/kench/AppData/Local/Temp/flexdrive-production-pricing-before-cutover-3da741f831b9430c93c9bf7c5b3f5895.json.
- Database preparation is complete on staging and production. This audit did not
  verify deployed admin/static assets in a browser or initiate a code deployment.

## Accounting Module Stage 1 - 2026-09-29

- User authorized incremental implementation, not the entire module in one task.
  Mandatory STOP for user review before accountant access/groups/account creation.
  Initial reporting routes/exports must be superuser-only; do not expose financial
  data to all staff while accountant permissions are deferred.
- Stage 1 completed: audited commerce models, card snapshot/finalization, direct
  checkout, delivery, refunds, serializers/admin and related tests. Implementation
  plan and acceptance criteria: docs/ACCOUNTING_IMPLEMENTATION_PLAN.md.
- No accounting code/schema/data changes, migrations, remote calls, fixtures or
  user accounts in this stage. Next bounded stage: private historical purchase-cost
  snapshots plus Decimal calculation foundation and targeted regression tests.
- User's workbook rule: gross purchase/1.18 = net cost; gross sale/1.18 = net sale;
  net markup = net sale - net cost. Supplier retail/comparison columns irrelevant.
  VAT registration is planned, effective date unknown. Calculated included purchase
  VAT is separate from invoice-confirmed deductible VAT; no automatic tax return.
- Cost snapshot must be frozen before bank redirection and carried through callback
  normalization/order creation. Preserve in-flight version-1 snapshots; missing
  historical cost stays unknown, never filled using today's supplier price.
- Delivery order fields already exist. Code defaults remain internal fee 0 and
  regional margin 2 (remote effective settings not checked); user intends 10/3.
  Internal carrier cost placeholder 0 is not evidence of zero actual delivery cost.
  Count delivery/buffer once per order, separately from product margins.
- Fake multi-month data and accountant login remain later separate stages. Do not
  create them or deploy accounting changes as part of the next foundation stage.

## Accounting Module Stage 2 - 2026-09-29

- Historical cost/calculation foundation implemented locally. Separate accounting
  screens, report queries, XLSX and accountant access are NOT implemented yet.
- Private OrderItem purchase gross/source/time snapshots are captured before bank
  redirection and copied by verified finalization; direct checkout captures locked
  product values. Old snapshots remain compatible; missing costs stay unknown.
  Model saves preserve snapshots and queryset cost updates are rejected. Existing
  order-item admin inline shows readonly facts; public/bank/receipt fields unchanged.
- Decimal helpers require explicit VAT rates, preserve unknown treatment, match the
  first ten workbook examples and expose rounding residuals: subtract unrounded
  net amounts before rounding markup; reconcile rounded net columns explicitly.
  No VAT registration or deductibility is assumed or activated.
- Local commerce.0033 applied; existing columns in all 27 catalogue/commerce tables
  verified unchanged by hashes; 32 legacy order items remain unknown-cost.
  109 targeted tests passed; two legacy delivery fixtures needed company SKU, then
  passed on rerun. Migration drift/whitespace checks passed. No remote changes.
- Latest user instruction defers 10/3 tariff changes. Reuse dynamic order delivery,
  carrier cost and margin fields. Do not change current pricing defaults/settings.
- Next bounded stage: report queries, date boundaries, delivery and refund/event
  handling, followed by superuser-only UI and export. Stop before accountant access
  for user review. See docs/ACCOUNTING_IMPLEMENTATION_PLAN.md.

## Accounting Module Stage 3 - 2026-09-29

- Added private read-only commerce/accounting_reports.py: inclusive Tbilisi date/
  month periods, order-created reports and separate confirmed cash-event reports.
  Money is grouped by currency; receipt/refund periods remain independent. Delivery
  and regional buffer count once per order. No tariff or checkout changes.
- Full refund allocations require valid sale linkage, matching full amount/currency/
  provider, chronology and unambiguous order transactions. Partial/ambiguous refunds
  and orphan receipts stay visible as unallocated cash with review codes. Missing
  timestamps remain global undated exceptions, not assigned using updated_at.
- Product margin coverage/missing cost and rounding residuals are explicit. Tax
  policy must be supplied using historical treatment; no default 18% activation.
  Internal carrier zero remains unknown actual delivery cost. Order-date totals
  include all statuses and must not be presented as received money or added to cash.
- 24 report tests + 13 foundation tests passed. Tests cover month boundaries,
  cross-month refunds, orphan cash, full/partial/duplicate refunds, currency isolation,
  missing costs, unknown tax, delivery, row limits and fixed query counts (2/4).
  No new migration, business-data write, remote call, provider action or deployment.
- Next stage is the superuser-only admin section; XLSX follows. Neither UI nor
  export exists yet. Do not create accountant access until user review at agreed stop.

## Accounting Module Stage 4 - 2026-09-29

- Separate superuser-only UI now exists at /manager-fd/accounting/, linked from
  admin home. Tabs: summary/orders/products/cash events/exceptions. Active staff AND
  superuser required server-side, with admin login/no-cache; read-only GET endpoint.
  Ordinary staff, even with commerce permissions, cannot access it. No accounts made.
- Date/month/search filters, whole-order search totals, pagination, Georgian labels,
  private detail links and global undated exceptions are implemented. Tax defaults
  unknown; optional clearly labeled 18% hypothetical model previews spreadsheet
  arithmetic without confirming registration/deductibility or changing stored data.
- 51 targeted tests passed. Browser verified month/scenario/search/empty-state/tab
  flows and desktop/mobile layout using an isolated in-memory test database; preview
  server/script removed. No local business-data writes, remote calls or deployment.
- UI needs existing commerce.0033 and new static assets at deployment. Tariffs remain
  unchanged. Next stage: XLSX export; then mandatory review stop BEFORE accountant
  permissions/account. Staging synthetic data remains a later separate stage.

## Accounting Export And Local Demo - 2026-09-29

- XLSX export now available from accounting UI with identical date/search/tax-mode
  filters; all rows, not just current page. Five sheets: summary/orders/products/
  payments-refunds/exceptions. Money is numeric, text explicitly inline (no formula
  injection), headers styled/frozen/filterable. Uses standard-library OOXML writer
  commerce/accounting_export.py; no runtime dependency added. Same superuser gate.
- Three focused export/access/demo create-cleanup tests passed. Prior 51 UI/report/
  foundation tests passed in preceding stage. No remote deployment or new migration.
- User authorized fake data now. Created LOCAL SQLite batch FD-DEMO-202609-:
  7 orders, 9 item rows, 8 mock transactions across July–September 2026. Includes
  pending payment, unknown cost, multiple lines, internal/regional delivery and July
  sale refunded in August. No real product links, stock changes, emails or provider
  calls; no accountant/user created. Demo 10/3 amounts do not change live tariffs.
- Command: accounting_demo (SQLite-only, refuses duplicate batch). Cleanup:
  DATABASE_URL=sqlite:///db.sqlite3 then venv python manage.py accounting_demo --delete.
  Checks demo markers and no real product/payment links before atomic hard-delete;
  tested to preserve unrelated orders. Do not run against remote databases.
- Verified demo totals July–September: orders 424 GEL, received 379, refunded 93,
  net cash 286. Search FD-DEMO-202609- isolates the examples. Fake data remains in
  local db for user review; does not deploy with code. STOP before accountant access.
