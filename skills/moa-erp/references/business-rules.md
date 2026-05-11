# Moa ERP Business Rules for Hermes

## Authority

The ERP server is authoritative for:

- purchase amount, VAT, total cost, unpaid amount
- sale VAT, sale total, margin, unpaid amount
- inventory movement creation and updates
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

## Do Not Do

Hermes must not:

- delete clients, purchases, sales, payments, attachments, or users
- approve, reject, or change users
- upload, view, delete, or modify attachment files
- change exchange rates or spot prices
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

## Sales

Hermes must provide:

- `purchase_amount`
- `sale_amount`
- optionally `sale_total_client`
- discount fields if applicable

The server applies:

- zero-rated sales
- discount VAT behavior
- sale total tolerance
- inventory movement synchronization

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
