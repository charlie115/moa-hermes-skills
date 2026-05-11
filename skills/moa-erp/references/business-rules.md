# Moa ERP Business Rules for Hermes

## Authority

The ERP server is authoritative for:

- purchase amount, VAT, total cost, unpaid amount
- sale VAT, sale total, margin, unpaid amount
- linked purchase product match, remaining quantity checks, and sale purchase amount recalculation
- inventory movement creation and updates
- exchange rate, spot price, and inventory adjustment writes
- overdue calculations
- role and scope checks
- audit and Hermes action logs

Hermes should prepare clean inputs and verify outputs. It must not try to reproduce ERP calculations as source of truth.

## Products

Only two products are valid:

- `gold`
- `silver`

## Roles and Scopes

Hermes receives effective permission from:

1. The connected ERP user's current DB role and approval status
2. The claim scopes attached to the Hermes API key

Write actions require the connected user to currently be `admin`.

Current ERP API behavior:

- `admin`: can use permitted Hermes reads and writes when claim scopes allow them.
- `manager`: can use non-report Hermes reads when claim scopes allow them, but cannot write.
- `user`: can authenticate with `/api/hermes/me`, but ERP resource/action endpoints are intentionally not exposed because the Hermes resources are not masked like the human user UI.
- `pending` or unapproved: blocked before role-specific checks.

## Do Not Do

Hermes must not:

- delete clients, purchases, sales, payments, attachments, or users
- approve, reject, or change users
- upload, view, delete, or modify attachment files
- delete exchange rates, spot prices, or inventory adjustments
- use direct DB access
- use browser login sessions or human-facing API endpoints
- print or store the API key in chat, notes, logs, or examples

## Dates

Use ISO dates:

```txt
YYYY-MM-DD
```

Movement date rules are handled by the server:

- purchase movement date: `receipt_date`, then `arrival_date`, then today
- sale movement date: `ship_date`, then `confirm_date`, then today

## Purchases

Domestic purchase:

- `purchase_amount = unit_price * quantity`
- VAT and total cost are calculated by the server
- unpaid amount is based on total cost minus payments

Import purchase:

- `import_total` is the unpaid calculation base
- fees and customs fields are included in total cost
- do not use `total_cost` as the unpaid base

When updating a purchase that already has linked sales, the ERP server blocks product and unit price changes and blocks reducing quantity below the already-linked sale quantity.

## Sales

Hermes must provide:

- `purchase_amount`
- `sale_amount`
- optionally `sale_total_client`
- discount fields if applicable
- `purchase_id` when the sale must consume a specific purchase lot

The server applies:

- product matching against the linked purchase
- remaining purchase quantity checks
- `purchase_amount` recalculation from the linked purchase when `purchase_id` is present
- zero-rated sales
- discount VAT behavior
- sale total tolerance
- inventory movement synchronization

## Market Data

Exchange rates and spot prices are idempotent upserts:

- `exchange_rate.upsert` is unique by `rate_date`
- `spot_price.upsert` is unique by `price_date + product`

Read existing rows before upserting, and report whether the server created a new row or updated an existing date/product combination when that matters to the user.

## Inventory Adjustments

Inventory adjustments directly affect the inventory ledger:

- positive quantity increases stock
- negative quantity decreases stock
- `amount` represents the adjustment value used in stock valuation

Use `inventory_adjustment.update` to correct mistakes. Deleting adjustments is not exposed through Hermes.

## Verification Pattern

For a write:

1. Read current records needed for IDs and amounts.
2. Create a Hermes goal for multi-step work.
3. Call `POST /api/hermes/actions`.
4. Re-read the affected record by `id`.
5. Compare important fields.
6. Tell the user what changed and include record IDs.

## Retry Safety

Safe to retry only after re-reading and confirming no record was created:

- `client.create`
- `purchase.create`
- `sale.create`

Potentially duplicate if blindly retried:

- `purchase_payment.create`
- `sale_payment.create`

For payment actions, always re-read payments before retrying.
