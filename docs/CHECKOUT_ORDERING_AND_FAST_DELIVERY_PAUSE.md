# Checkout ordering and fast delivery pause — 2026-12-02

## Started purchases

The existing private Business / Carts / Started purchases report orders product
groups and their cases by the most recent recorded activity, descending, before
pagination. An older case with a newer step moves above a newer-started inactive
case. Product order uses only cases matching the selected outcome filter. Stable
ID tie breakers keep equal timestamps deterministic. Period selection continues
to select cases by their start date; grouping and the 24-hour window are unchanged.

`last_activity_at` is an additive ISO timestamp on products and cases. Browser
steps use their recorded creation time; bank results use capture time, or payment
update time when capture is absent. Trusted completion uses completion time.
Clean successes remain excluded; recovered purchases keep their existing redaction.

The frontend emphasizes last activity and retains the first action separately,
using 24-hour Asia/Tbilisi dates/times including seconds. The case timeline remains
chronological so the sequence from initial problem to resolution stays readable.
An older backend response falls back to the last timeline step or start time.
Observation times do not prove the customer's exact click/exit time or stop reason.

## Fast checkout pause

`config/settings.py`: `WINGO_FAST_CHECKOUT_ENABLED = False` is the single manual
switch. It has no date, automatic expiry or environment override. Re-enable it
only after the owner requests it, by changing to `True` and deploying the backend.

Standard Tbilisi quotes expose the fast option as unavailable with fixed copy:
**სწრაფი მიწოდება დროებით მიუწვდომელია.** The existing native disabled radio
prevents selection in both cart and buy-now checkout. Regions retain their
standard-only options. Standard tariffs and delivery estimates stay unchanged.

The server rejects new fast quotes and validation of old signed fast quotes with
`delivery_service_paused` (HTTP 400), before a new checkout can reserve stock or
create a bank application. A restored fast draft refreshes alternatives; only
this explicit pause code resets it to standard and requests a fresh standard
quote. A temporary network/tariff failure does not silently switch services.

Already prepared/submitted payments, trusted completion, frozen order delivery
values and courier booking are unchanged. This is a pause on new checkout
selection/preparation, not cancellation of previously accepted purchases.

## Rollout and checks

Deploy backend first, then frontend. No migration, new ENV or scheduled job.
Backend enforcement takes effect with the backend deployment; paired frontend
deployment adds activity labels and restored-draft handling. No push, deployment,
working/production DB write, bank/courier request or actual purchase by the agent.

Regression checks cover sorting across midnight, pagination, outcome filtering,
completion/payment times, disabled native radios, restored drafts in both flows,
manual re-enable, and stale-quote rejection across card/Credo, sources and owners.
Tests use isolated in-memory SQLite and mock providers; no browser or live
PostgreSQL concurrency verification was requested.
