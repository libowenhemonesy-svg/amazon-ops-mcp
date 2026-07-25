from __future__ import annotations

from pydantic import AnyHttpUrl, Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="forbid")

    n8n_webhook_url: AnyHttpUrl = Field(alias="N8N_WEBHOOK_URL")
    n8n_internal_token: SecretStr = Field(alias="N8N_INTERNAL_TOKEN")
    mcp_bearer_token: SecretStr = Field(alias="MCP_BEARER_TOKEN")
    mcp_host: str = Field(default="127.0.0.1", alias="MCP_HOST")
    mcp_port: int = Field(default=8000, alias="MCP_PORT", ge=1, le=65535)
    http_timeout_seconds: float = Field(default=120, alias="HTTP_TIMEOUT_SECONDS", gt=0, le=300)
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    @field_validator("n8n_internal_token", "mcp_bearer_token")
    @classmethod
    def secret_must_not_be_empty(cls, value: SecretStr) -> SecretStr:
        if not value.get_secret_value().strip():
            raise ValueError("required secret is empty")
        return value
