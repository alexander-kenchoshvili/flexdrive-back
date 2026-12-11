# Vehicle, year and part listings

Local code prepared on 2026-12-11. Owner controls push/deployment. The original
listing feature needed no migration; the subsequent category hierarchy adds
catalog0034 to preserve its existing URL identities during category moves.
No production write or Google indexing request has been performed.

The new `/parts/{make}/{model}/{part}` and
`/parts/{make}/{model}/{year}/{part}` paths are filtered catalog pages. They use
the normal getCurrentContent -> Smart ProductCatalog contract, its SSR products,
existing APIs/controls, CMS SEO, canonical, breadcrumbs and pagination.

The part key comes from the published product's saved collection_namespace and
actual name. catalog0034 seeds every existing product with its exact original
category slug; new publications use their category root. Saved namespaces are
immutable through normal saves and bulk publication initializes missing values.
Part listings no longer apply a second category default that could exclude a
product moved to another family. Their exact part membership and fitments remain.
Only LH/RH/left/right side markers are grouped. Front/rear, material, LED,
trim and other supplied name distinctions survive; no compatibility facts are
inferred from names. The short suffix prevents slug collisions. URLs are stable
across price, stock and photo changes; renaming every product in a group can
retire that group's old URL.

The existing ProductFitment ranges are authoritative, inclusive at both ends.
A 2008–2012 fitment contributes 2008/2009/2010/2011/2012; disjoint ranges keep
their gaps. Counts and results deduplicate overlapping fitments. Universal-only
items do not manufacture make/model/year landing pages. Draft products, inactive
makes/models/categories and inactive-engine-only fitments do not create pages.

Only populated combinations exist. Invented/wrong-make/empty paths return 404.
Catalog/category/model publication/noindex settings remain authoritative. Local
preview model pages still marked noindex are deliberately not promoted by this
feature. The production public/indexable models inherit their existing settings.

Sitemap entries are generated from current eligible data. No price, stock, sort,
arbitrary search or paging query is added to the sitemap. Such refinements on a
landing remain noindex with the unrefined landing canonical; plain pagination
keeps the existing self-canonical policy. Existing generic query filters remain
unchanged and noindex. Google's useful entry points are the new permanent URLs.

The product list adds optional `part_name`, and accepts
`part` as an exact normalized-name group filter intersected with existing vehicle,
year/category/search/refinements. Existing fields/results/pagination are preserved.
Owner rejected the visual part/year link blocks: they are completely removed,
including their API payload/component, rather than CSS-hidden. Eligible pages
remain discoverable through the sitemap; contextual internal discovery links are
reduced. Existing homepage/model cards and scroll code are untouched.

Inventory uses the existing versioned vehicle-page cache. Product, fitment,
category and vehicle admin saves invalidate it through the existing on_commit
signals, so newly published names/years appear without manual page creation or
another deployment. Existing editorial CMS/model flags are read independently.

Validation: focused memory-SQLite API/publication/sitemap/cache tests with external
sockets blocked; frontend filter/history/route/pagination and actual component SSR
checks; strict app TypeScript, scoped ESLint and whitespace checks. No browser or
production test is claimed. A read-only local inventory had 990 model/part groups
and 3067 real year/part combinations (preview indexing gates still apply).

Rollout: see CATEGORY_HIERARCHY_PLAN.md for the additive0034 migration and
reviewed category-data step. No media transfer is required.
Use eligible /parts/ URLs from the normal sitemap to review the rendered listings.
The catalog does not show additional part/year link blocks. Discovery/indexing has no guaranteed schedule or search position.
