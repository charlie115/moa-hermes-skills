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
- `clients`
- `purchases`
- `sales`
- `inventory`
- `inventory_movements`
- `reports_monthly`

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
