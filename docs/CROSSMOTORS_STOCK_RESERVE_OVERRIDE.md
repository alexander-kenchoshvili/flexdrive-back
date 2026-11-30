# Per-product Cross Motors safety reserve switch

Prepared 2026-11-30. Backend/admin change only; the storefront already uses the
API's sellable quantities and `in_stock` values.

## Owner operation

Open a Cross Motors product in admin. In **Inventory**, next to the stock fields,
check **Cross Motors-ის −5 შეზღუდვის გამორთვა** and save. Only this product stops
subtracting the five-unit safety reserve. For example, three effective external
units become sellable instead of zero. Uncheck and save to restore the standard
reserve. The flag has no automatic expiry and is visible in the product list's
filters so enabled exceptions can be found later.

The exception affects all customers. The existing supplier sale holds and active
checkout reservations still apply; it never invents stock or bypasses them.
Zero effective external stock remains zero. Owned stock remains separate and
unaffected. Disabled flags and non-Cross-Motors products keep their prior rules.
The checkbox is read-only for non-Cross-Motors products and on add forms.
Normal product change permissions, CSRF and admin change history apply.

**Restore the standard reserve after the customer's order is confirmed.** An
unfinished checkout remains subject to normal availability checks. In particular,
restoring the reserve before Credo's trusted signature can put that application
into the existing stock review state; it never forces a signed order through
insufficient availability. Already completed orders are unchanged. BOG's existing
verified-paid recovery can use remaining physical stock and still creates one
order, even if the flag was reset while its confirmation was pending.

Both supplier import paths preserve the flag and continue updating real supplier
stock normally. Admin saving refreshes authoritative stock fields under the
existing product lock so an older form cannot undo a concurrent stock update.
An unchanged checkbox also preserves a newer saved flag value.

## Implementation

`catalog0033_product_crossmotors_safety_reserve_disabled` adds one nonnull boolean
with application and database defaults of false. Existing products remain
protected; no product is automatically enabled. The in-place migration follows
the project's existing cross-database flag migrations and preserves product
indexes/triggers, including PostgreSQL-specific indexes when using SQLite tests.

The shared quantity calculation and SQL stock predicate are used by public stock
filters, search/recommendation ordering, admin filters and supplier change reports.
Cart/Buy Now checks, reservations, COD, BOG and Credo continue through their existing
stock paths. Public serializers do not expose the control. Product save retains
the existing cache invalidation; public product APIs need no frontend contract
change. Refresh an already open page to display newly saved availability.

## Deployment and validation

Apply only the forward `catalog0033` migration before starting the new backend,
then deploy the backend. The new DB default supports older code during rollout.
No frontend deployment, ENV change or new scheduled job is required. No working
or production DB migration, product toggle, bank/supplier HTTP, push or deployment
was performed while preparing the source change.

Production follow-up, 2026-11-30: the owner explicitly authorized and the agent
applied only catalog0033 to the intended production DB before the owner's backend
push/deploy. Affected-product/schema/metadata backup is in ignored
`tmp/business-panel-20261125/stock-override-production-689079b078/`. All 2214 existing
product rows and original schema/indexes/constraints/metadata were preserved.
Fresh independent READ ONLY verification confirms the migration, exact boolean
schema/database default false and zero enabled overrides. No product was enabled;
no provider HTTP, push or deployment occurred. This supersedes the production
migration pending note above. Only the owner's backend push/deploy remains.

13 focused checks cover model/SQL parity, admin checkbox on/off, audit, cache
invalidation, permission/CSRF/invalid-form guards, stale forms, live API output,
both import paths, real sale holds, checkout reservations and BOG/Credo lifecycles.
279 broader catalog/import/admin/search/inventory/payment checks pass with one
existing PostgreSQL-only concurrency skip on isolated memory SQLite. The
migration's forward and reverse paths preserve an existing product and its
indexes/triggers in a separate memory database. Migration drift and whitespace
checks pass. PostgreSQL concurrency and live browser/payment behavior were not
tested. Existing CKEditor/staticfiles warnings remain.

## Saving an admin page opened before supplier synchronization

The December 1 fix keeps unchanged supplier fitment rows, including their IDs
and timestamps, in both import paths. Previously each sync deleted/recreated
these rows; an already open Product admin form could then fail with
`catalog_unique_generic_product_fitment` while saving an unrelated checkbox.
Reopen the product page and retry to use current inline IDs.

If a fitment actually changes or is removed while the form is open, Save rejects
the stale initial row with a Georgian instruction to reopen the page. No stale
fitment is restored and genuine duplicate fitments remain rejected. Supplier
fitment changes/removals and manually preserved compatibility still work.
105 focused checks pass in isolated memory SQLite, with external HTTP blocked.
This fix needs only backend deployment; no additional migration is required.
