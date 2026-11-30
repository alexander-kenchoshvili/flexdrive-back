# Checkout observation times and device categories

Prepared 2026-11-29 for the existing private Carts / Started purchases report.

The case header now explicitly labels `started_at` as the first recorded action.
The existing last recorded step remains separate. All case and timeline times
display seconds and use 24-hour Asia/Tbilisi time. These are server observation
times, not an exact browser click clock, page-exit time or proof of why someone
stopped. A case can start with a saved bank transaction if browser steps are absent.
The existing 24-hour grouping and outcome policy are unchanged.

New consented CheckoutProgress observations store only `device_type`: `mobile`,
`tablet`, `desktop` or `unknown`. Classification uses a bounded User-Agent hint
already received with the request. No raw User-Agent, IP, device model, persistent
device identifier or new browser payload is stored. Desktop includes laptops;
modern iPad desktop-mode hints are classified as tablets when identifiable.
Missing, unrecognized, bot/headless and known TV/console hints remain unknown.
This is approximate browser-supplied information, not verified hardware.

The report exposes distinct observed categories for a case and a category on each
browser step. Multiple observed categories do not split the existing checkout
case. Repeat observations deduplicate within the existing time slot and category;
a different category can retain its own step. Bank steps without a browser
observation do not receive an inferred device. Unknown observations stay visible
as unknown even alongside a known category. Existing consent, internal/staff
exclusions, CSRF, owner/basket validation and report permissions remain in place.

## Rollout

Deploy both repositories. Apply `business0005_checkoutprogress_device_type`
before starting the new backend code, using the existing migration deployment
workflow. The migration adds a default `unknown` category to historical rows;
it does not reconstruct their devices. No new ENV, analytics provider access or
scheduled job is needed. Frontend tolerates older API responses without devices.
Device information starts accumulating after the new backend is live and the
existing consented observations arrive. No working/production migration, provider
request, push or deployment was performed while preparing this change.

Production follow-up, 2026-11-29: owner explicitly authorized and the agent applied
only business0005 to the supplied production DB, with a verified affected-row /
schema / metadata backup in ignored
`tmp/business-panel-20261125/checkout-device-production-6a4da82ea2/`. Fresh independent
READ ONLY verification confirms the migration, exact field schema, preservation
of historical observations and other schema/metadata. Historical devices remain
unknown. Two earlier attempts rolled back fully because the guard initially did
not account for PostgreSQL's explicit NOT NULL constraint; the final transaction
committed and verified successfully. Owner reported backend deployment completed.
Agent made no provider request, push or deployment. This supersedes the earlier
production-migration-pending rollout note.

## Validation

15 backend checks pass on isolated in-memory SQLite with external Requests HTTP
forbidden, including collection/consent/staff/CSRF, category deduplication, mixed
devices, missing historical/bank-only devices and existing payment outcomes.
32 frontend checks pass, including actual Vue SSR for explicit start/last times,
midnight rollover, 24-hour formatting and per-step/mixed/unknown devices.
Scoped ESLint, strict app vue-tsc and both whitespace checks pass. Migration drift
is clean. No browser/device hardware test or full build claimed.
