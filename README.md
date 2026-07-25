# Amazon Operations Security Analysis MCP

Security-hardened FastMCP service that exposes exactly three approved advertising tools and calls one fixed n8n webhook. It never connects to LingXing MCP directly and does not persist business data.

This repository is safe to work on outside the company environment: automated tests use `httpx.MockTransport` only. Do not copy company n8n tokens, LingXing credentials, Profile IDs, or real responses into this repository or a local `.env` file.

## Security properties

- MCP Python SDK `>=1.28,<2`, Streamable HTTP at `/mcp`, `stateless_http=True`, and `json_response=True`.
- Both required secrets must be non-empty at startup; they are never logged.
- Static Bearer verification uses `secrets.compare_digest`; production must replace it with the company's OAuth/identity system.
- n8n calls use one reusable `httpx.AsyncClient`, fixed URL, header authentication, bounded retry, and strict allowlisted response validation.
- No generic tool proxy, user-supplied webhook URL, generic JSON forwarding, filesystem, shell, SQL, database, cache, or business-data logging exists.

## Inventory status

`get_inventory_health` is deliberately not registered. It will remain unavailable until it has independent `SafeInventoryRecord` and `SafeInventoryResponse` models plus a matching n8n safe-response mapping.

## Windows PowerShell quick start

Python 3.11 is the deployment target. Install it first, then:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
# Edit .env and set non-empty N8N_INTERNAL_TOKEN and MCP_BEARER_TOKEN.
amazon-ops-mcp
python -m pytest
```

`MCP_HOST` controls only the listening interface. `MCP_PUBLIC_URL` is the client-visible MCP resource URL, and `MCP_ISSUER_URL` is the authorization issuer URL; neither is inferred from the bind address. For local development, set all required process-scoped variables before starting:

```powershell
$env:N8N_INTERNAL_TOKEN = "replace-me"
$env:MCP_BEARER_TOKEN = "replace-me"
$env:MCP_HOST = "127.0.0.1"
$env:MCP_PUBLIC_URL = "http://127.0.0.1:8000"
$env:MCP_ISSUER_URL = "http://127.0.0.1:8000"
amazon-ops-mcp
```

Use MCP Inspector:

```powershell
npx -y @modelcontextprotocol/inspector
```

Connect with Streamable HTTP URL `http://127.0.0.1:8000/mcp` and pass the Bearer token from `MCP_BEARER_TOKEN`. In Codex select **Streamable HTTP**, use the same URL, and configure its Bearer token from the `MCP_BEARER_TOKEN` environment variable.

## Docker (local-only binding)

```powershell
docker build -t amazon-ops-mcp .
docker run --env-file .env.local-test -e MCP_HOST=0.0.0.0 -p 127.0.0.1:8000:8000 amazon-ops-mcp
```

The Dockerfile is independent and does not start or contact n8n by itself. `compose.yaml` is an optional blank local environment, not the default run mode: it has no n8n service and points to the reserved `mock-n8n.invalid` host. If needed for a local container smoke test, copy `.env.example` to `.env.local-test` and use non-production placeholder values, then run `docker compose --profile blank-test up --build`. Real n8n integration must be performed only on the company computer.

## Required n8n Switch branches

- `get_ad_campaign_report`
- `get_ad_keyword_report`
- `get_ad_targeting_report`

Each branch must derive Profile ID from its permission mapping, enforce its own input constraints, remove all fields not in the published safe schema, and return exactly `{request_id, status: "success", data}`.

## Data policy

- Normal operational analysis data may be returned only when the corresponding tool response model explicitly declares it.
- n8n must convert owner, shop, and supplier names into stable `owner_code`, `shop_code`, and `supplier_code` values before returning data.
- FastMCP does not generate codes; it rejects raw owner/shop/supplier name fields and validates approved code formats.
- Profile IDs, passwords, Tokens, API keys, cookies, and similar credentials must never be returned.
- Every tool uses a strict response model, so undeclared fields are rejected even when they are not globally sensitive.
- Real field mappings must be completed on the company computer from the final n8n output.
- Never commit company credentials, real names, or real business responses to this public repository.

## Company-computer follow-up

The campaign, keyword, and targeting response models are deliberately minimal draft contracts. Their real n8n-to-safe-field mappings must be reviewed and completed on the company computer against approved LingXing responses. Do not add Profile IDs, credentials, real names, or real response examples to this repository.
