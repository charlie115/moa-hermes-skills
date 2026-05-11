#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "Usage: moa_erp_request.sh METHOD PATH [JSON_FILE]" >&2
  echo "Example: moa_erp_request.sh GET '/api/hermes/me'" >&2
  exit 64
fi

method="$1"
path="$2"
json_file="${3:-}"

base_url="${HERMES_ERP_BASE_URL:-}"
api_key="${HERMES_ERP_API_KEY:-}"

if [[ -z "$base_url" || -z "$api_key" ]]; then
  echo "HERMES_ERP_BASE_URL and HERMES_ERP_API_KEY must be set." >&2
  exit 65
fi

base_url="${base_url%/}"

if [[ "$path" != /* ]]; then
  echo "PATH must start with /" >&2
  exit 66
fi

if [[ -n "$json_file" ]]; then
  curl -sS -X "$method" "$base_url$path" \
    -H "Authorization: Bearer $api_key" \
    -H "Content-Type: application/json" \
    --data-binary "@$json_file"
else
  curl -sS -X "$method" "$base_url$path" \
    -H "Authorization: Bearer $api_key" \
    -H "Content-Type: application/json"
fi
