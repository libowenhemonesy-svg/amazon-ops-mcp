# Amazon Operations Security Analysis MCP

Security-hardened FastMCP service that exposes exactly four approved business tools and calls one fixed n8n webhook. It never connects to LingXing MCP directly and does not persist business data.

## Security properties

- MCP Python SDK `>=1.28,<2`, Streamable HTTP at `/mcp`, `stateless_http=True`, and `json_response=True`.
- Both required secrets must be non-empty at startup; they are never logged.
- Static Bearer verification uses `secrets.compare_digest`; production must replace it with the company's OAuth/identity system.
- n8n calls use one reusable `httpx.AsyncClient`, fixed URL, header authentication, bounded retry, and strict allowlisted response validation.
- No generic tool proxy, user-supplied webhook URL, generic JSON forwarding, filesystem, shell, SQL, database, cache, or business-data logging exists.

## Inventory status

`get_inventory_health` is implemented and calls n8n with the approved `tool_name`. The n8n inventory Switch branch and its matching safe response mapping still need to be configured. Until then n8n must reject it; this service will return only a safe error code and will never fabricate a result.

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

The server listens at `http://127.0.0.1:8000/mcp` by default. Alternatively set process-scoped variables before starting:

```powershell
$env:N8N_INTERNAL_TOKEN = "replace-me"
$env:MCP_BEARER_TOKEN = "replace-me"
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
docker run --env-file .env -p 127.0.0.1:8000:8000 amazon-ops-mcp
```

## Required n8n Switch branches

- `get_ad_campaign_report`
- `get_ad_keyword_report`
- `get_ad_targeting_report`
- `get_inventory_health` (still required)

Each branch must derive Profile ID from its permission mapping, enforce its own input constraints, remove all fields not in the published safe schema, and return exactly `{request_id, status: "success", data}`. It must not return profile IDs, SKU/MSKU/ASIN, cost, supplier/vendor/factory, margin/profit rate, contact data, tokens, or arbitrary fields.
