from __future__ import annotations

from mcp.server.auth.settings import AuthSettings
from mcp.server.fastmcp import FastMCP

from .auth import StaticBearerTokenVerifier
from .logging_config import configure_logging
from .n8n_client import N8nClient
from .service import ApprovedToolsService
from .settings import Settings
from .tools.advertising import register_advertising_tools
from .tools.inventory import register_inventory_tool


def create_server(settings: Settings) -> FastMCP:
    mcp = FastMCP(
        "Amazon Operations Security Analysis",
        instructions="Approved security-filtered Amazon operational analysis tools only.",
        host=settings.mcp_host,
        port=settings.mcp_port,
        stateless_http=True,
        json_response=True,
        token_verifier=StaticBearerTokenVerifier(settings.mcp_bearer_token.get_secret_value()),
        auth=AuthSettings(
            issuer_url="http://127.0.0.1:8000",
            resource_server_url=f"http://{settings.mcp_host}:{settings.mcp_port}",
            required_scopes=["mcp:tools"],
        ),
    )
    client = N8nClient(str(settings.n8n_webhook_url), settings.n8n_internal_token.get_secret_value(), settings.http_timeout_seconds)
    service = ApprovedToolsService(client, configure_logging(settings.log_level))
    register_advertising_tools(mcp, service)
    register_inventory_tool(mcp, service)
    return mcp


def run() -> None:
    settings = Settings()
    create_server(settings).run(transport="streamable-http")


if __name__ == "__main__":
    run()
