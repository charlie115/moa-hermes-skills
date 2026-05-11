#!/usr/bin/env python3
"""Structured Moa ERP Hermes API adapter.

This adapter keeps Hermes on the dedicated /api/hermes/* surface, validates
resource/action names before sending, and verifies writes by re-reading the
affected record when possible.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


ALLOWED_RESOURCES = {
    "dashboard",
    "dashboard_report",
    "clients",
    "purchases",
    "sales",
    "inventory",
    "inventory_movements",
    "inventory_adjustments",
    "exchange_rates",
    "spot_prices",
    "reports_monthly",
    "reports_client",
    "reports_product",
}

ALLOWED_ACTIONS = {
    "client.create",
    "client.update",
    "purchase.create",
    "purchase.update",
    "purchase_payment.create",
    "sale.create",
    "sale.update",
    "sale_payment.create",
    "exchange_rate.upsert",
    "spot_price.upsert",
    "inventory_adjustment.create",
    "inventory_adjustment.update",
}


class AdapterError(Exception):
    def __init__(self, message: str, exit_code: int = 1) -> None:
        super().__init__(message)
        self.exit_code = exit_code


def env_config() -> tuple[str, str]:
    base_url = os.environ.get("HERMES_ERP_BASE_URL", "").rstrip("/")
    api_key = os.environ.get("HERMES_ERP_API_KEY", "")
    if not base_url or not api_key:
        raise AdapterError("HERMES_ERP_BASE_URL and HERMES_ERP_API_KEY must be set.", 65)
    if not base_url.startswith(("https://", "http://localhost", "http://127.0.0.1")):
        raise AdapterError("HERMES_ERP_BASE_URL must be HTTPS, except localhost development.", 65)
    return base_url, api_key


def load_json_arg(value: str | None, *, default: Any = None) -> Any:
    if value is None:
        return default
    if value == "-":
        return json.load(sys.stdin)
    if value.startswith("@"):
        with open(value[1:], "r", encoding="utf-8") as file:
            return json.load(file)
    if os.path.exists(value):
        with open(value, "r", encoding="utf-8") as file:
            return json.load(file)
    return json.loads(value)


def parse_params(items: list[str] | None) -> dict[str, str]:
    params: dict[str, str] = {}
    for item in items or []:
        if "=" not in item:
            raise AdapterError(f"Invalid --param value '{item}'. Use key=value.", 64)
        key, value = item.split("=", 1)
        key = key.strip()
        if not key:
            raise AdapterError("Parameter keys cannot be empty.", 64)
        params[key] = value
    return params


def api_request(method: str, path: str, body: Any = None, params: dict[str, str] | None = None) -> Any:
    if not path.startswith("/api/hermes/"):
        raise AdapterError("Adapter refuses to call non-Hermes API paths.", 66)

    base_url, api_key = env_config()
    query = f"?{urllib.parse.urlencode(params or {})}" if params else ""
    data = None
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Accept": "application/json",
    }

    if body is not None:
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"

    request = urllib.request.Request(
        f"{base_url}{path}{query}",
        data=data,
        headers=headers,
        method=method,
    )

    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            payload = response.read().decode("utf-8")
            return json.loads(payload) if payload else {}
    except urllib.error.HTTPError as error:
        payload = error.read().decode("utf-8")
        try:
            parsed = json.loads(payload) if payload else {}
        except json.JSONDecodeError:
            parsed = {"error": payload}
        raise AdapterError(
            json.dumps({
                "status": error.code,
                "method": method,
                "path": path,
                "response": parsed,
            }, ensure_ascii=False),
            1,
        ) from error


def output_json(value: Any) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True))


def verify_target(action: str, data: dict[str, Any]) -> tuple[str, str] | None:
    if action.startswith("client."):
        record_id = data.get("id")
        return ("clients", record_id) if record_id else None
    if action.startswith("purchase."):
        record_id = data.get("id")
        return ("purchases", record_id) if record_id else None
    if action == "purchase_payment.create":
        record_id = (data.get("payment") or {}).get("purchase_id")
        return ("purchases", record_id) if record_id else None
    if action.startswith("sale."):
        record_id = data.get("id")
        return ("sales", record_id) if record_id else None
    if action == "sale_payment.create":
        record_id = (data.get("payment") or {}).get("sale_id")
        return ("sales", record_id) if record_id else None
    if action == "exchange_rate.upsert":
        record_id = data.get("id")
        return ("exchange_rates", record_id) if record_id else None
    if action == "spot_price.upsert":
        record_id = data.get("id")
        return ("spot_prices", record_id) if record_id else None
    if action.startswith("inventory_adjustment."):
        record_id = data.get("id")
        return ("inventory_adjustments", record_id) if record_id else None
    return None


def command_me(_args: argparse.Namespace) -> Any:
    return api_request("GET", "/api/hermes/me")


def command_resource(args: argparse.Namespace) -> Any:
    if args.resource not in ALLOWED_RESOURCES:
        raise AdapterError(f"Unsupported resource: {args.resource}", 64)
    params = parse_params(args.param)
    params["resource"] = args.resource
    return api_request("GET", "/api/hermes/resources", params=params)


def command_goals(args: argparse.Namespace) -> Any:
    params = {}
    if args.status:
        params["status"] = args.status
    return api_request("GET", "/api/hermes/goals", params=params)


def command_create_goal(args: argparse.Namespace) -> Any:
    body = {
        "title": args.title,
        "description": args.description,
        "payload": load_json_arg(args.payload, default={}),
    }
    return api_request("POST", "/api/hermes/goals", body)


def command_action(args: argparse.Namespace) -> Any:
    if args.action not in ALLOWED_ACTIONS:
        raise AdapterError(f"Unsupported action: {args.action}", 64)

    payload = load_json_arg(args.payload, default={})
    response = api_request("POST", "/api/hermes/actions", {
        "action": args.action,
        "payload": payload,
    })

    if args.no_verify:
        return response

    result_data = response.get("data") if isinstance(response, dict) else None
    if not isinstance(result_data, dict):
        return {"result": response, "verification_warning": "No structured data returned to verify."}

    target = verify_target(args.action, result_data)
    if not target:
        return {"result": response, "verification_warning": "Could not infer verification target."}

    resource, record_id = target
    verification = api_request("GET", "/api/hermes/resources", params={
        "resource": resource,
        "id": str(record_id),
    })
    return {"result": response, "verification": verification}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Moa ERP Hermes API adapter")
    subparsers = parser.add_subparsers(dest="command", required=True)

    me = subparsers.add_parser("me", help="Show Hermes identity and effective role/scopes")
    me.set_defaults(func=command_me)

    resource = subparsers.add_parser("resource", help="Read a supported ERP resource")
    resource.add_argument("resource", choices=sorted(ALLOWED_RESOURCES))
    resource.add_argument("--param", action="append", help="Query parameter as key=value; repeatable")
    resource.set_defaults(func=command_resource)

    goals = subparsers.add_parser("goals", help="List Hermes goals")
    goals.add_argument("--status", help="Filter by goal status")
    goals.set_defaults(func=command_goals)

    create_goal = subparsers.add_parser("create-goal", help="Create a Hermes goal")
    create_goal.add_argument("--title", required=True)
    create_goal.add_argument("--description")
    create_goal.add_argument("--payload", help="JSON string, @file path, plain file path, or '-' for stdin")
    create_goal.set_defaults(func=command_create_goal)

    action = subparsers.add_parser("action", help="Run a permitted Hermes write action")
    action.add_argument("action", choices=sorted(ALLOWED_ACTIONS))
    action.add_argument("--payload", required=True, help="JSON string, @file path, plain file path, or '-' for stdin")
    action.add_argument("--no-verify", action="store_true", help="Skip post-write verification read")
    action.set_defaults(func=command_action)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        output_json(args.func(args))
        return 0
    except AdapterError as error:
        print(str(error), file=sys.stderr)
        return error.exit_code
    except json.JSONDecodeError as error:
        print(f"Invalid JSON: {error}", file=sys.stderr)
        return 64


if __name__ == "__main__":
    raise SystemExit(main())
