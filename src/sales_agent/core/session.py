"""Session management for the Claude Agent SDK.

Provides a SalesSession adapter class that wraps SDK client lifecycle.
Since the SDK is pre-1.0, all SDK calls are isolated behind this adapter
so they can be mocked for testing and updated when the API changes.
"""

from __future__ import annotations

import logging
from typing import Any, AsyncIterator, Optional, Protocol

from sales_agent.agents.definitions import get_subagent_definitions
from sales_agent.config import Config
from sales_agent.prompts import orchestrator_prompt

logger = logging.getLogger(__name__)


class AgentClient(Protocol):
    """Protocol for the SDK client, allowing mock implementations."""

    async def query(self, message: str) -> Any: ...
    async def receive_messages(self) -> AsyncIterator[dict]: ...
    async def close(self) -> None: ...


class SalesSession:
    """Manages the lifecycle of a sales agent session.

    Builds agent options from config and definitions, provides an async
    context manager for session lifecycle, and handles query dispatch.
    """

    def __init__(
        self,
        config: Optional[Config] = None,
        prospect_path: Optional[str] = None,
        client: Optional[AgentClient] = None,
    ) -> None:
        self.config = config or Config()
        self.prospect_path = prospect_path
        self._client = client
        self._active = False
        self._sdk_available = client is not None

    def build_agent_options(self) -> dict[str, Any]:
        """Build the complete agent options dict for the orchestrator.

        Returns a dict that mirrors the ClaudeAgentOptions structure
        from the SDK, containing system prompt, tools, subagent
        definitions, budget limits, and MCP server configs.
        """
        subagents = {}
        for name, defn in get_subagent_definitions().items():
            subagents[name] = {
                "description": defn["description"],
                "prompt": defn["prompt_module"].SYSTEM_PROMPT,
                "tools": defn["tools"],
                "model": defn["model"],
            }

        return {
            "system_prompt": orchestrator_prompt.SYSTEM_PROMPT,
            "allowed_tools": ["Task", "Read", "Glob", "mcp__sales__*"],
            "permission_mode": "acceptEdits",
            "max_turns": 50,
            "max_budget_usd": 2.00,
            "cwd": self.prospect_path or self.config.prospects_dir,
            "agents": subagents,
        }

    async def start(self) -> None:
        """Start the session. If no client was injected, attempt SDK import."""
        if self._client is None:
            try:
                from claude_agent_sdk import ClaudeSDKClient, ClaudeAgentOptions

                options = self.build_agent_options()
                self._client = ClaudeSDKClient(options=ClaudeAgentOptions(**options))
                self._sdk_available = True
            except ImportError:
                logger.warning(
                    "claude-agent-sdk not available; session will operate in offline mode"
                )
                self._client = None
                self._sdk_available = False
        self._active = self._sdk_available

    async def stop(self) -> None:
        """Stop the session and clean up resources."""
        if self._client is not None:
            try:
                await self._client.close()
            except Exception:
                logger.exception("Error closing SDK client")
        self._active = False

    async def query(self, message: str) -> Optional[str]:
        """Send a user message and return the agent's response text.

        Raises RuntimeError if the SDK is not installed.
        """
        if not self._sdk_available:
            raise RuntimeError(
                "claude-agent-sdk is not installed. "
                "Install it with: pip install claude-agent-sdk"
            )
        return await self._client.query(message)

    @property
    def is_active(self) -> bool:
        return self._active

    @property
    def is_sdk_available(self) -> bool:
        return self._sdk_available

    async def __aenter__(self) -> SalesSession:
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        await self.stop()
