# Moa ERP Hermes API Reference

Base URL examples:

- Production: `https://your-erp.example.com`
- Local development: `http://localhost:3000`

Authentication:

```http
Authorization: Bearer hermes_live_...
Content-Type: application/json
```

Never send the API key in a query string.

## Structured Adapter

Prefer:

```bash
python3 skills/moa-erp/scripts/moa_erp.py me
python3 skills/moa-erp/scripts/moa_erp.py resource clients --param search=테스트
python3 skills/moa-erp/scripts/moa_erp.py action sale_payment.create --payload @skills/moa-erp/examples/add-sale-payment.json
```

Adapter behavior:

- Reads `HERMES_ERP_BASE_URL` and `HERMES_ERP_API_KEY` from environment variables.
- Allows only known resources and actions.
- Calls only `/api/hermes/*`.
- Sends API keys only in the `Authorization` header.
- For writes, re-reads the affected record when it can infer the target.
- Accepts payloads as JSON strings, `@file`, plain file paths, or `-` for stdin.

Use raw `curl` examples below only when the adapter is unavailable or when debugging the adapter itself.

## Identity

```http
GET /api/hermes/me
```

Use first in every session. The response includes:

- `agent.id`, `agent.slug`, `agent.name`
- `claim_id`
- `acting_user.id`, `acting_user.email`, `acting_user.role`
- `scopes`

## Goals

List goals:

```http
GET /api/hermes/goals
GET /api/hermes/goals?status=open
```

Create a goal:

```http
POST /api/hermes/goals
```

```json
{
  "title": "5월 미수금 정리",
  "description": "미수금 거래를 확인하고 필요한 입금 내역을 추가한다.",
  "payload": {
    "month": "2026-05"
  }
}
```

## Resources

All reads use:

```http
GET /api/hermes/resources?resource=<resource>
```

Resources:

- `dashboard`
- `dashboard_report`
- `clients`
- `purchases`
- `sales`
- `inventory`
- `inventory_movements`
- `inventory_adjustments`
- `exchange_rates`
- `spot_prices`
- `reports_monthly`
- `reports_client`
- `reports_product`

Common query parameters:

- `id`: fetch one client, purchase, sale, exchange rate, spot price, or inventory adjustment by UUID
- `search`: client search text
- `from`, `to`: date filters, `YYYY-MM-DD`
- `product`: `gold` or `silver`
- `client_id`: UUID
- `rate_date`: exchange rate date, `YYYY-MM-DD`
- `price_date`: spot price date, `YYYY-MM-DD`
- `purchase_type`: `domestic` or `import`
- `type`: inventory movement type, `in`, `out`, or `adjustment`
- `limit`: maximum rows, server capped
- `sort`: `asc` or `desc`

Examples:

```bash
curl -sS "$HERMES_ERP_BASE_URL/api/hermes/resources?resource=sales&from=2026-05-01&to=2026-05-31&limit=100" \
  -H "Authorization: Bearer $HERMES_ERP_API_KEY"
```

```bash
curl -sS "$HERMES_ERP_BASE_URL/api/hermes/resources?resource=clients&search=테스트" \
  -H "Authorization: Bearer $HERMES_ERP_API_KEY"
```

```bash
curl -sS "$HERMES_ERP_BASE_URL/api/hermes/resources?resource=purchases&id=<purchase_uuid>" \
  -H "Authorization: Bearer $HERMES_ERP_API_KEY"
```

```bash
curl -sS "$HERMES_ERP_BASE_URL/api/hermes/resources?resource=exchange_rates&from=2026-05-01&to=2026-05-31" \
  -H "Authorization: Bearer $HERMES_ERP_API_KEY"
```

```bash
curl -sS "$HERMES_ERP_BASE_URL/api/hermes/resources?resource=reports_product&from=2026-01-01&to=2026-05-31&product=gold" \
  -H "Authorization: Bearer $HERMES_ERP_API_KEY"
```

## Actions

All writes use:

```http
POST /api/hermes/actions
```

Body shape:

```json
{
  "action": "sale_payment.create",
  "payload": {}
}
```

The connected ERP user must currently be `admin`, and the claim must include the matching write scope.

Success returns:

```json
{
  "data": {}
}
```

Error returns:

```json
{
  "error": "message"
}
```

## Error Handling

- `401`: API key missing or invalid
- `403`: key revoked/expired, claim revoked, role no longer allowed, or missing scope
- `400`: bad payload
- `404`: referenced record not found
- `409`: duplicate business number
- `500`: unexpected server error; do not retry writes blindly

For write failures, do not assume partial success. Re-read the resource before deciding whether to retry.
