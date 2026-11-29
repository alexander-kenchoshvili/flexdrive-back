# Admin cart contents and first-add creation — 2026-11-29

The existing `/manager-fd/commerce/cart/` list now has a Contents filter:
With products (`?contents=nonempty`), Empty (`?contents=empty`), or All
(`?contents=all`). With products is now the default when no contents parameter is
present. The explicit All link includes empty carts. Each choice keeps other
filters/search, and native Django Show counts remains available. Existing empty
cart detail URLs remain accessible with the same permissions. Nothing is deleted.

Rows show the existing account representation, or an explicit unknown guest,
product names and public FD codes with quantities and product-admin links,
distinct product count and summed unit count. Preview shows at most five products
per cart, with a link to the cart and the remaining count. All inline products
remain available in the existing cart detail page. Product text is HTML escaped.
The guest token remains in the detail and existing search, rather than occupying
the list. Existing cart permissions and edit actions remain in force.

This is current saved cart contents, not an add/remove event history, a unique
buyer count, a live online indicator, an abandonment report or a purchase count.
Accounts identify the attached account; guest identities are unknown.
`is_active` means the cart can still be used, including when empty.

## Creation and empty responses

Header/cart reads no longer create database carts. If no usable cart exists,
`GET /api/commerce/cart/` returns the normal empty fields with `id: null`, zero
counts, `"0.00"` totals, no price changes and an empty items array. It does not
mint a new guest cart cookie. Stale/invalid cookies may be cleared. Existing carts
keep their real IDs, even after their last product has been removed or checkout
has emptied them. An empty cart is not proof that it never had shopping activity.

Only the add-item route calls `resolve_cart(create=True)`. Product/payload
validation precedes creation; cart creation, guest merge and product addition run
inside one transaction. A stock failure or exception after writing the item rolls
back the new cart and item together. Successful additions keep the existing
cookie/account ownership, pricing and consented CartAddition recording rules.

Price confirmation on an unsaved cart returns the same virtual empty state.
Update/delete cannot create carts. Delivery quoting rejects empty contents.
Checkout and BOG/Credo start require an existing cart; they never create one just
to reject an empty checkout. Credo idempotency ownership conflicts are checked
before a missing cart can mask them; existing owner-bound replay remains intact.

On login, a nonempty guest cart still merges into the account cart once, with the
existing stock cap and stale-cookie protection. A target account cart can be
created for that previously saved shopping activity; an empty guest cart alone
does not create an empty account cart. This retains the existing merge policy.

The frontend contract now declares the cart ID nullable. The existing empty UI
and zero badge use the returned counts/items. Mutations in one tab are queued so
the first successful add establishes its cookie before the next add is sent.
Account reset invalidates queued old-account actions and ignores late responses.

The repository already contains `cleanup_carts`; its production scheduling was
not inspected and it was not executed. No retention change or production cleanup
was performed.

## Validation and deployment

95 scoped backend tests in isolated memory SQLite and64 frontend checks pass,
along with scoped ESLint, strict app vue-tsc and whitespace checks.

Focused checks cover repeated guest/account reads, stale cookies, atomic add
rollback, first-add reuse, login merging, empty non-add operations, COD checkout
with its flag enabled only in the test, mocked BOG/Credo starts and idempotent
replay, analytics storage/deduplication and permissions. Admin checks cover the
default/explicit filters, native facet counts, existing owner search, escaping,
bounded previews, batched queries and empty detail access. Frontend checks use
the actual Pinia cart store, checkout drafts and Credo lifecycle. No real bank or
tracking event is sent. PostgreSQL concurrency and browser rendering are not
verified; SQLite and mocked lifecycle checks are not substitutes for them.

An additional broader business-report test class has four existing date-dependent
failures: its fixed report period ends November25 while new fixture rows use the
current date, November29. Those unrelated report tests were not modified. The
direct addition storage/deduplication/access tests are run separately. The full
legacy commerce suite was not claimed as passing.

Deploy both backend and frontend. No migration, new environment variable,
production cleanup, retention change, new schedule or provider action is needed.
No working database, ENV, existing cart rows, commit/push/deploy was changed.
