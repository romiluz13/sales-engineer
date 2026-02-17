"""Tests for SalesSession SDK availability tracking."""

import sys
from unittest.mock import patch

import pytest

from sales_agent.core.session import SalesSession


# --- C2: Session reports is_active=True with no client ---


@pytest.mark.asyncio
async def test_session_is_active_false_when_sdk_unavailable():
    """After start() with no SDK, is_active should be False (not True)."""
    session = SalesSession()
    with patch.dict(sys.modules, {"claude_agent_sdk": None}):
        await session.start()
    try:
        assert session.is_active is False
    finally:
        await session.stop()


@pytest.mark.asyncio
async def test_session_query_raises_when_no_sdk():
    """query() should raise RuntimeError when SDK is not installed, not return None."""
    session = SalesSession()
    with patch.dict(sys.modules, {"claude_agent_sdk": None}):
        await session.start()
    try:
        with pytest.raises(RuntimeError, match="not installed"):
            await session.query("test message")
    finally:
        await session.stop()


@pytest.mark.asyncio
async def test_session_is_sdk_available_property():
    """Session should expose is_sdk_available property."""
    session = SalesSession()
    with patch.dict(sys.modules, {"claude_agent_sdk": None}):
        await session.start()
    try:
        assert session.is_sdk_available is False
    finally:
        await session.stop()


@pytest.mark.asyncio
async def test_session_with_injected_client_is_active():
    """Session with injected client should report is_active=True."""

    class MockClient:
        async def query(self, message):
            return "response"

        async def receive_messages(self):
            yield {}

        async def close(self):
            pass

    session = SalesSession(client=MockClient())
    await session.start()
    try:
        assert session.is_active is True
        assert session.is_sdk_available is True
    finally:
        await session.stop()
