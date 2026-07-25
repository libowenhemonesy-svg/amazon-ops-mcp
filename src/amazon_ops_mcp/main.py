from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from dataclasses import dataclass

from mcp.server.auth.settings import AuthSettings
from mcp.server.fastmcp import FastMCP

from .auth import StaticBearerTokenVerifier
from .logging_config import configure_logging
from .n8n_client import N8nClient
from .service import ApprovedToolsService
from .settings import Settings
from .tools.advertising import register_advertising_tools


@dataclass
class AppContext:
    service: ApprovedToolsService


ClientFactory = Callable[[Settings], N8nClient]


def create_server(settings: Settings, client_factory: ClientFactory | None = None) -> FastMCP:
    @asynccontextmanager
    async def lifespan(_: FastMCP) -> AsyncIterator[AppContext]:
        client = (client_factory or _create_n8n_client)(settings)
        service = ApprovedToolsService(client, configure_logging(settings.log_level))
        try:
            yield AppContext(service=service)
        finally:
            await client.close()

    mcp = FastMCP(
        "Amazon Operations Security Analysis",
        instructions="Approved security-filtered Amazon operational analysis tools only.",
        host=settings.mcp_host,
        port=settings.mcp_port,
        stateless_http=True,
        json_response=True,
        lifespan=lifespan,
        token_verifier=StaticBearerTokenVerifier(settings.mcp_bearer_token.get_secret_value()),
        auth=AuthSettings(
            issuer_url=str(settings.mcp_issuer_url),
            resource_server_url=str(settings.mcp_public_url),
            required_scopes=["mcp:tools"],
        ),
    )
    register_advertising_tools(mcp)
    return mcp


def _create_n8n_client(settings: Settings) -> N8nClient:
    return N8nClient(str(settings.n8n_webhook_url), settings.n8n_internal_token.get_secret_value(), settings.http_timeout_seconds)


def run() -> None:
    settings = Settings()
    create_server(settings).run(transport="streamable-http")


if __name__ == "__main__":
    run()
