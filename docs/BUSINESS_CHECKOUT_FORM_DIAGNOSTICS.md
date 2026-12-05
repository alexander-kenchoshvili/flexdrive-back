# Checkout support history and form details

## Submitted bank checkout contact fallback — 2026-12-05

Owner reported an expired Buy Now bank checkout for FD-04-0612 with no displayed
contact. TLS/database-enforced READ ONLY inspection confirmed the exact attempt
already retained phone, first/last name and personal number in its submitted
payment checkout_snapshot, but had no separate CheckoutProgress observations.
The report previously read contact only from those browser observations.

Selected private case details now also read the original submitted buyer fields
from that same unpaid BOG attempt. This uses intact snapshot hash, validated full
checkout identity, matching reservation source/owner and an explicit bounded
buyer-field allowlist. Missing/corrupt evidence, completed reservations and erased
account owners cannot expose buyer fields. No current profile values, another
customer's basket or external bank response is substituted. The snapshot date is
the original payment-request time, not the later bank-failure/update time.

Browser and submitted snapshots are ordered by capture time. The existing latest
nonempty contact/explicit-clear presentation is retained. The same form_snapshot
response supplies the existing collapsed other-fields panel, including personal
number. Phone/first/last name appear in the main contact block. No frontend/API
shape change is needed. Product list responses remain free of customer values.

Saved trusted completion markers are checked independently of the report window
before grouping/pagination, so older retained payment evidence cannot revive a
completed buyer's support data. A new attempt after the fixed completion cutoff
and another owner/source/reference remain separate. Success exclusion and support
PII erasure are preserved; historical payment/order evidence is never modified.

The corrected presentation helper was also checked against the exact real attempt
through a fresh read-only connection: valid owner/hash and all four requested
fields present. Only boolean presence results were output, with no customer values
written to audit files, code, logs or third parties. No production write/backfill,
payment/bank request, working-DB change or deployment was performed.

Deploy BACKEND only, then refresh the business report: this already-saved case can
show its submitted data immediately. No migration/new ENV/job/frontend deployment.

## Unfinished purchases only — owner override 2026-12-02

Owner now wants every successfully completed purchase removed from this support
list, including error-then-success. Both `paid` and `paid_later` cases are excluded
before product grouping, counts, sorting and pagination. A product with only
completed cases disappears; unfinished cases retain contact/errors/steps. Legacy
completed-only result filters return an empty report. The frontend removes both
completed filter options, success counts/copy and defensively hides completed
cases/products from older responses too.

Completion is still established only by the existing trusted server order/payment
hooks (including accepted COD and trusted Credo order completion), never a browser
claim. It is reflected after the report refreshes. This is a report visibility
change, not deletion of orders, payment records or internal completion history.
Existing success PII erasure, late-write protection and new-purchase handling are
unchanged. Supersedes earlier instructions to display recovered success history.
Deploy backend then frontend; no migration, ENV or job change. No push/deploy,
working/production DB write or provider operation by agent.

## Contact-first report correction — 2026-12-02

The report now prioritizes two blocks: captured phone/first/last name, and the
latest recorded issue with exact allowlisted field/reason when available. Phone
text is displayed as entered; only numeric phone-shaped values receive a local
`tel:` link. Neither the link nor captured values verifies contact ownership.
Names and phone-shaped text remain escaped. No extra customer copy was added.

Selected private cases add `contact`, `last_issue` and `saved_updates`. Contact
is derived from revalidated stored snapshots within that case; it uses the latest
nonempty captured value of each contact field. If a later capture explicitly
cleared that field, the earlier value is dated and marked **ადრე შეყვანილი · ბოლო
ჩანაწერში ველი ცარიელია**. The latest snapshot and actual clearing remain intact;
the earlier contact is never silently presented as the current field value.
No new persistence, cross-owner/source merging or historical backfill is involved.
This can expose an already captured earlier contact, but cannot recover data that
never reached the server. Product list rows remain free of contact information.

Autosave rows are excluded before the timeline's 40-step limit; their count is
available in collapsed details. The latest error is chosen independently from
all recorded case observations and failed/cancelled bank results, using their
actual timestamps. A later bank failure outranks an older form error. Autosaves
cannot bury field diagnostics. An old error is described as recorded history,
not proof the field is still invalid after later edits. Missing specifics remain
unknown; empty input alone is not labeled a validation failure.

The main view no longer shows the empty-field grid, repeated last-step highlight,
device paragraphs or the whole timeline. Other filled fields, error-moment
snapshots and meaningful history remain behind native closed details. Responsive
layout uses one column on mobile and two at lg, wrapping long captured values.
The former open label now says **გადახდის დაწყება არ დაფიქსირებულა**, without
claiming the person is still present. Grouping/outcome codes/date filtering and
newest-activity sorting are unchanged; no precise abandonment time is inferred.

The shared collector also flushes in Vue's `onBeforeUnmount`, while form state
is still available, in addition to blur/hidden/pagehide/scope disposal. It retains
ordered best-effort keepalive writes, consent independence, dedup and all existing
host/staff/internal/owner/CSRF guards. New tests run the real vee-validate form
and collector together for both sources, guest/account and immediate departure
without submit, timer or consent; route unmount and field-error snapshots are
covered. Network loss/browser termination can still prevent delivery.

Clean successes remain excluded; recovered successes keep issue metadata but
have no contact/latest/error snapshot copies. Frontend defensively hides contact
even if an unexpected successful response contains it. Existing completion,
replay/outage/rollback/account-deletion handling stays intact.

Validation: 71 backend checks in isolated in-memory SQLite with external Requests
HTTP blocked; 106 frontend checks including real form/collector lifecycle and
actual Vue SSR; scoped ESLint, strict app vue-tsc, migration drift and whitespace
pass. Existing CKEditor/staticfiles warnings remain. No browser/dev server/full
build or live PostgreSQL concurrency claim; existing owner rules prohibit browser
automation unless explicitly requested. The specific production case from the
screenshot was not accessed; no claim its missing contact was recovered.

Deploy **backend first, then frontend**. No new migration, ENV or job. Previous
business0006/0007/0008 production migration status below is unchanged. No working/
production DB writes, provider requests, real purchase, push or deploy by agent.
This section supersedes the old always-expanded presentation/latest-only contact
description below; the original capture and completion boundaries still apply.

Prepared 2026-12-02 for the existing Business panel / Carts / Started purchases.
Owner explicitly requested checkout field capture before submission and on errors,
independent of analytics/cookie consent, without additional customer-facing copy
or a new consent control. This supersedes the earlier diagnostics-only plan which
stored no entered values and required analytics consent.

## Recorded information

Both cart and Buy Now report operational observations to the existing protected
`/api/business/checkout-progress/` endpoint with `operational_checkout=true`.
The real analytics preference is sent unchanged; it does not gate this operational
history. Legacy observations without the operational marker keep their existing
analytics-consent behavior. Other analytics/marketing events and cookie choices
are unchanged. No third-party analytics service receives these snapshots.

An explicit bounded allowlist covers the checkout form: buyer type, first/last
name, personal number, email, phone, company details/VAT choice, selected region
and locality with names, street address, delivery service, note, payment choice
and terms checkbox state. Partial, invalid and blank values are retained, including
corrections which clear a previously entered field. This is entered data, not
verified identity/contact ownership or a legal acceptance record. Bank/card
credentials, tokens and arbitrary application state are outside the allowlist.
Oversized text is clipped at explicit limits and marked as partial in the report.

The existing form values are observed reactively. Autosaves are coalesced (first
save after 600ms, subsequent autosaves at least five seconds apart). Focus loss,
pagehide, hidden document and scope disposal attempt to flush the latest values.
Error and submit observations capture their own immutable snapshot immediately;
later edits cannot alter what was recorded for that error. Changed snapshot data
survives short-window deduplication. Requests are serialized, use keepalive and
are detached from purchase execution; failures never block or retry a payment.
Queued data is discarded if its basket/account context has changed.
Snapshot observations carry opaque event IDs: returning to a prior value (A → B
→ A) still records the final correction, while replaying an identical request
does not duplicate it. Consecutive unchanged autosaves are suppressed locally.

The case shows the latest captured fields, including the actual plain phone
number. Each form-error step additionally offers the values at that moment.
Field diagnostic codes distinguish browser validation from server-response field
errors, identify the payment method and include a bounded HTTP status if known.
Unknown reasons are explicitly unknown. Historical rows have no reconstructed
names/contact values or error details. Non-field/provider errors keep their
existing presentation. Bank transaction aggregation remains BOG-only; trusted
completion markers additionally cover Credo and accepted COD orders.

## Completed purchases

The support report excludes clean successful cases entirely. A successful case
with earlier validation/quote/stock/price/submit errors or failed payment attempts
remains as `paid_later`, presented as "შეფერხების შემდეგ წარმატებით დასრულდა".
Its non-personal steps, issue codes and observation times remain. All support
`form_snapshot` copies and their owner FK are cleared, including error-moment
copies. Authoritative order/payment/Credo checkout records are untouched.
The private response also suppresses completed-case snapshots defensively;
the frontend never renders them for a completed case, even with an older payload.

Completion comes only from committed server facts: BOG sale with order/capture,
Credo signed/completed state with an actual fulfilled order and trusted bank check,
or accepted COD order creation. A Credo approval without an order, an uncertain
bank read, a pending card start, or a rolled-back transaction cannot erase data.
The generic completion label does not claim merchant cash receipt for COD/Credo.

After-commit callbacks perform support-only cleanup. Per Django's transaction
contract this cannot roll back the completed purchase. Callback failure logs only
the fixed `checkout_support_completion_unavailable` code; a later trusted model
save retries it. An unavailable support store can delay physical erasure and
completion bookkeeping; this is not a guarantee of cleanup during database outages.
The existing BOG report independently recognizes verified paid order/capture and
redacts completed data even if support bookkeeping failed. No financial/provider
requests or financial writes are made by cleanup or private report reads.

Source-row locks serialize collection and cleanup; opaque context tombstones
reject delayed saves from the completed page. Client basket contents are compared
to authoritative owner-bound contents so stale values cannot attach to a changed
basket. A server HMAC journey key links price/quantity versions of the same
owner/source/reference/product set for cleanup and recovery history. Different
product sets are not inferred to have been purchased. Completion cutoffs stay
fixed on replay so a later new purchase retains its own support data. Context and
completion markers contain no entered values and cannot be posted by the browser.
Normal report refresh is still required to see newly completed cases disappear.

## Access and boundaries

The existing staff/internal-traffic and production-host client exclusions remain.
Server CSRF, throttling, staff exclusion and authoritative nonempty basket/owner
resolution remain mandatory. The client cannot nominate another account/basket
or an owner foreign key. Public collection responses contain no entered data.
Snapshots are exposed only in selected case details through the existing private
business-session/dashboard permission and no-store GET, never product list rows
or public checkout responses. Nested unknown keys/types and invalid sizes are
rejected; stored snapshot/diagnostic JSON is revalidated before presentation.
Vue renders entered text through escaped interpolation, including phone numbers.
Raw values are not added to logs, URLs, sessionStorage or third-party tracking.

Authenticated snapshot observations reference their actual request owner with
`form_owner`; account deletion cascades these observations so their captured
personal data is not retained. Guest observations remain scoped to the existing
guest basket rather than being inferred to belong to an account.

Capture is best-effort, not a guarantee of every keystroke or every exit: offline
connections, browser termination, blocked essential cookies, throttling or HTTP
failure can still prevent a save. The panel describes recorded data/times, not
the exact departure time or proof of why a purchase stopped.

## Rollout

Deploy **both repositories**, backend first. Apply prepared
`business.0006_checkoutprogress_form_diagnostics` (if not already present) and
new `business.0007_checkoutprogress_form_snapshot` **before starting new backend
code**, plus `business.0008_checkoutprogress_completion`, through the normal
migration deployment workflow. 0007 adds a JSON field
with empty historical snapshots and a nullable owner foreign key; it does not
backfill entered data. 0008 adds nullable completion/context fields and indexed
basket/journey keys for support cleanup. Then deploy the frontend. Older frontend observations
remain accepted. No new ENV, credentials, job or customer-facing consent UI.

No working/production migration, provider request, actual purchase, push or
deployment was performed while preparing this change.

Production follow-up (2026-12-02): after owner backend push and explicit migration
authorization, business0006/0007/0008 were applied atomically to the supplied DO
defaultdb over TLS. Fresh independent DB-enforced read-only verification confirms
all expected additions and preservation of all28 existing observations and their
original fields, other schema/indexes/constraints and auth metadata. Verified
affected-data backup/result: ignored
`tmp/business-panel-20261125/checkout-support-production-90d8978102/`.
No provider operation, credentials on disk/ENV, push or deployment by agent.
Production DB is ready for owner backend deployment, followed by frontend.
Deploy backend immediately: these nonnull fields have no persistent DB defaults,
so the old backend's optional observation inserts can fail during the gap.
This supersedes the production-migration-pending part of the preparation note.

## Validation

67 focused backend checks pass in isolated in-memory SQLite with external Requests
HTTP forbidden. They cover both sources and guest/account owners, collection with
analytics consent false, partial/invalid/cleared values, snapshot/error history,
private selected-detail visibility, strict bounds/allowlists, CSRF/owner/staff
guards, account deletion and unchanged verified payment outcomes. Completion
checks execute actual after-commit hooks for card/Credo/COD on both sources,
clean-success exclusion, error-then-success history without PII, rollback,
forged terminal events, delayed saves, new purchases and price-version cleanup.
Card-start
checks use current fixtures and mocked bank responses; unrelated obsolete legacy
card fixture tests are not part of this passing targeted run.

98 frontend checks pass, including actual form schema/callbacks, the reactive
collector/timers/focus/exit hooks, changed owner/basket guards, exact phone display,
Unicode limits and actual Vue SSR escaping/legacy compatibility. Scoped ESLint
and strict app vue-tsc pass. Migration drift is clean; isolated forward/reverse
migration checks preserve original observation fields and verify empty defaults.
Existing CKEditor/staticfiles warnings remain. No browser/device or full-build
coverage is claimed. PostgreSQL concurrency has not been tested live.
