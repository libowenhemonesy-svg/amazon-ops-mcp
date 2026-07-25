import asyncio
import io
import logging

import pytest

from amazon_ops_mcp.auth import StaticBearerTokenVerifier
from amazon_ops_mcp.logging_config import SafeLogFormatter


@pytest.mark.asyncio
async def test_wrong_bearer_token_is_rejected():
    verifier = StaticBearerTokenVerifier("expected-token")
    assert await verifier.verify_token("wrong-token") is None
    assert await verifier.verify_token("expected-token") is not None


def test_logs_do_not_include_tokens_or_bodies():
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(SafeLogFormatter())
    logger = logging.getLogger("test_safe_logs")
    logger.handlers = [handler]
    logger.setLevel(logging.INFO)
    logger.info("request body=secret-body token=internal-token", extra={"tool_name": "get_ad_campaign_report", "status": "success"})
    rendered = stream.getvalue()
    assert "internal-token" not in rendered
    assert "secret-body" not in rendered
    assert "tool_name=get_ad_campaign_report" in rendered
