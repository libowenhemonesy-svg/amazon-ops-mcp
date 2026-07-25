from __future__ import annotations

import secrets

from mcp.server.auth.provider import AccessToken


class StaticBearerTokenVerifier:
    """Local-development verifier; replace with corporate OAuth in production."""

    def __init__(self, expected_token: str) -> None:
        self._expected_token = expected_token

    async def verify_token(self, token: str) -> AccessToken | None:
        if not secrets.compare_digest(token, self._expected_token):
            return None
        return AccessToken(token=token, client_id="local-codex", scopes=["mcp:tools"])
