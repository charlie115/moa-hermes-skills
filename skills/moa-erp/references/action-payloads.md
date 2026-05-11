# Moa ERP Action Payloads

All writes go to:

```http
POST /api/hermes/actions
```

## client.create

Required scope: `clients:write`

```json
{
  "action": "client.create",
  "payload": {
    "name": "거래처명",
    "business_no": "123-45-67890",
    "is_import": false,
    "email": "",
    "contacts": [
      {
        "name": "담당자명",
        "phone": "010-0000-0000"
      }
    ]
  }
}
```

## client.update

Required scope: `clients:write`

The payload is a full replacement for client core fields and contacts.

```json
{
  "action": "client.update",
  "payload": {
    "id": "client_uuid",
    "name": "거래처명",
    "business_no": "123-45-67890",
    "is_import": false,
    "email": "",
    "contacts": []
  }
}
```

## purchase.create

Required scope: `purchases:write`

Domestic purchase:

```json
{
  "action": "purchase.create",
  "payload": {
    "purchase_type": "domestic",
    "client_id": "client_uuid",
    "product": "gold",
    "unit_price": 100000,
    "premium_rate": 0,
    "quantity": 10,
    "order_date": "2026-05-11",
    "receipt_date": "2026-05-11",
    "note": "비고",
    "payments": []
  }
}
```

Import purchase:

```json
{
  "action": "purchase.create",
  "payload": {
    "purchase_type": "import",
    "client_id": "client_uuid",
    "product": "gold",
    "unit_price": 100000,
    "premium_rate": 0,
    "quantity": 10,
    "order_date": "2026-05-11",
    "arrival_date": "2026-05-11",
    "vat_input": 0,
    "remittance_fee": 0,
    "shipping_cost": 0,
    "customs_duty": 0,
    "customs_clearance_fee": 0,
    "other_expenses": 0,
    "import_total": 1000000,
    "payments": []
  }
}
```

## purchase.update

Required scope: `purchases:write`

The payload is a full replacement for the purchase fields, excluding payments.

```json
{
  "action": "purchase.update",
  "payload": {
    "id": "purchase_uuid",
    "purchase_type": "domestic",
    "client_id": "client_uuid",
    "product": "gold",
    "unit_price": 100000,
    "premium_rate": 0,
    "quantity": 10,
    "order_date": "2026-05-11",
    "receipt_date": "2026-05-11",
    "note": "수정된 비고"
  }
}
```

## purchase_payment.create

Required scope: `purchases:write`

```json
{
  "action": "purchase_payment.create",
  "payload": {
    "purchase_id": "purchase_uuid",
    "amount": 100000,
    "payment_date": "2026-05-11"
  }
}
```

## sale.create

Required scope: `sales:write`

If `purchase_id` is provided, the ERP server validates product match and remaining quantity, then recalculates `purchase_amount` from the linked purchase. Provide `purchase_amount` for transparency, but treat the server response as authoritative.

```json
{
  "action": "sale.create",
  "payload": {
    "client_id": "client_uuid",
    "purchase_id": "purchase_uuid",
    "product": "gold",
    "quantity": 10,
    "confirm_date": "2026-05-11",
    "purchase_amount": 900000,
    "premium_margin": 0,
    "sale_amount": 1000000,
    "sale_total_client": 1100000,
    "is_zero_rated": false,
    "discount_amount": 0,
    "discount_includes_vat": false,
    "contract_date": "2026-05-11",
    "ship_date": "2026-05-11",
    "tax_invoice_date": "2026-05-11",
    "note": "비고",
    "payments": []
  }
}
```

For zero-rated sales, set `is_zero_rated` to `true` and `sale_total_client` equal to `sale_amount`.

## sale.update

Required scope: `sales:write`

The payload is a full replacement for sale fields, excluding payments.
If `purchase_id` is provided, the ERP server excludes the current sale from the remaining quantity calculation and recalculates `purchase_amount` from the linked purchase.

```json
{
  "action": "sale.update",
  "payload": {
    "id": "sale_uuid",
    "client_id": "client_uuid",
    "purchase_id": "purchase_uuid",
    "product": "gold",
    "quantity": 10,
    "confirm_date": "2026-05-11",
    "purchase_amount": 900000,
    "premium_margin": 0,
    "sale_amount": 1000000,
    "sale_total_client": 1100000,
    "is_zero_rated": false,
    "discount_amount": 0,
    "discount_includes_vat": false,
    "ship_date": "2026-05-11",
    "note": "수정된 비고"
  }
}
```

## sale_payment.create

Required scope: `sales:write`

Negative amounts are allowed for refund handling.

```json
{
  "action": "sale_payment.create",
  "payload": {
    "sale_id": "sale_uuid",
    "amount": 100000,
    "payment_date": "2026-05-11"
  }
}
```

## exchange_rate.upsert

Required scope: `market:write`

Creates or updates the exchange rate for a date.

```json
{
  "action": "exchange_rate.upsert",
  "payload": {
    "rate_date": "2026-05-11",
    "rate": 1360.5
  }
}
```

## spot_price.upsert

Required scope: `market:write`

Creates or updates the spot price for a date and product.

```json
{
  "action": "spot_price.upsert",
  "payload": {
    "price_date": "2026-05-11",
    "product": "gold",
    "price_usd": 2350.25
  }
}
```

## inventory_adjustment.create

Required scope: `inventory:write`

Use positive `quantity` for additional opening stock and negative `quantity` for reduction.

```json
{
  "action": "inventory_adjustment.create",
  "payload": {
    "product": "gold",
    "adjustment_date": "2026-05-11",
    "quantity": 10,
    "amount": 1000000,
    "note": "기초재고 보정"
  }
}
```

## inventory_adjustment.update

Required scope: `inventory:write`

The payload is a full replacement for an existing adjustment.

```json
{
  "action": "inventory_adjustment.update",
  "payload": {
    "id": "adjustment_uuid",
    "product": "gold",
    "adjustment_date": "2026-05-11",
    "quantity": 8,
    "amount": 800000,
    "note": "기초재고 보정 수정"
  }
}
```
