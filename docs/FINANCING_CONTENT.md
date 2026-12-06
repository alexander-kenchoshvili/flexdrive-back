# Financing information

Prepared locally and published on production on2026-12-06 at the owner's request.

**Production complete:** owner deployed both repos, then pages0095 applied after
TLS/primary/read-only preflight, verified CMS backup and guarded transaction.
Fresh DB comparison preserves all old CMS except approved payment SEO/subtitle;
existing admin metadata unchanged. Public landing/payment/product SSR200,
self-canonicals,index-follow, product notice and links verified. New landing is
in the public XML sitemap and Help footer. No extra deploy/migration required.
Google inclusion not confirmed. TikTok remains a separate deferred issue.
Ignored backup and verification:
`local-docs/search/crossmotors-comparison-20261206/production-financing-20261206T143259Z/`.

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
verified SQLite backup and subsequently on production after owner review. It refuses
an unrelated occupied route, is idempotent and preserves subsequent editorial
sections; reverse does not delete published editorial content. No schema change.
Rollout used both repositories and migration0095; public CMS caches are verified
fresh. No new service/ENV/schedule.

Validation: six financing/payment/footer CMS/migration/indexing/preservation checks
pass; actual local CMS responses/canonicals and SQLite integrity/FKs
verified. Frontend strict app vue-tsc and focused ESLint pass. Actual Vue SSR with
real local CMS payload verifies both offer cards, steps, terms, crawlable internal
links and price notice. Owner performs browser/mobile visual review; no browser or
dev server started. Backup and one-off verification helpers are ignored under
`local-docs/search/crossmotors-comparison-20261206/local-financing-*/` and siblings.
