# Financing information

Prepared locally on2026-12-06 at the owner's request. No production action.

- `/installments` uses the normal CMS Page → Financing Smart → FinancingInner
  component flow, existing getCurrentContent/cache/SEO and catch-all frontend
  route. Four admin-editable `financing_sections` ContentItems: Credo installment,
  Dayavi, purchasing steps and conditions. Existing official logo assets reused.
- Own SEO title/description and slashless canonical; indexable Page included in
  the existing sitemap and Help footer. No ranking or Google inclusion guarantee.
- `/payment-methods` retains original sections and adds one financing section
  first, a link to `/installments`, updated subtitle and SEO. Existing cancellation/
  refunds/card copy preserved. New page links back to payments and returns.
- Product detail reuses one informational FinancingNotice inside the price panel:
  both methods, official logos, order minimum150 GEL including delivery, link to
  conditions. Server-rendered, theme tokens, wrapping text/compact logos at320px;
  no extra API request or monthly-payment estimate. Visible when price available.
- No checkout/provider/payment/stock/filter/product SEO or financial logic change.
  Checkout retains authoritative availability/minimum/approval checks. No promised
  interest rate, term or approval; those are shown by the bank.

Backend data migration `pages0095_financing_information` is applied locally after
verified SQLite backup; production still needs it after owner review. It refuses
an unrelated occupied route, is idempotent and preserves subsequent editorial
sections; reverse does not delete published editorial content. No schema change.
Future release needs both repositories, migration0095 and normal CMS cache refresh
(existing TTL may apply to migration writes). No new service/ENV/schedule.

Validation: six financing/payment/footer CMS/migration/indexing/preservation checks
pass; actual local CMS responses/canonicals and SQLite integrity/FKs
verified. Frontend strict app vue-tsc and focused ESLint pass. Actual Vue SSR with
real local CMS payload verifies both offer cards, steps, terms, crawlable internal
links and price notice. Owner performs browser/mobile visual review; no browser or
dev server started. Backup and one-off verification helpers are ignored under
`local-docs/search/crossmotors-comparison-20261206/local-financing-*/` and siblings.
