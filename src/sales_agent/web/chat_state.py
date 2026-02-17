"""Chat state management for Streamlit app."""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class ChatMessage:
    """A single message in the chat history."""

    role: str  # "user" or "assistant"
    content: str
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return asdict(self)

    @staticmethod
    def from_dict(data: dict) -> ChatMessage:
        """Create from dictionary."""
        return ChatMessage(**data)


@dataclass
class ChatState:
    """Manages conversation state for a Streamlit session."""

    messages: list[ChatMessage] = field(default_factory=list)
    prospect_id: Optional[str] = None
    current_stage: Optional[str] = None

    def add_message(self, role: str, content: str) -> None:
        """Add a message to the conversation.

        Args:
            role: "user" or "assistant"
            content: Message content
        """
        msg = ChatMessage(role=role, content=content)
        self.messages.append(msg)

    def set_prospect_context(
        self, prospect_id: Optional[str], stage: Optional[str]
    ) -> None:
        """Set the prospect context for the conversation.

        Args:
            prospect_id: Company slug or name
            stage: Current workflow stage
        """
        self.prospect_id = prospect_id
        self.current_stage = stage

    def clear(self) -> None:
        """Clear all messages and context."""
        self.messages = []
        self.prospect_id = None
        self.current_stage = None

    def get_conversation_summary(self) -> list[dict]:
        """Get conversation as list of dicts.

        Returns:
            List of message dicts with role, content, timestamp
        """
        return [msg.to_dict() for msg in self.messages]

    def export_for_storage(self) -> dict:
        """Export state to storage format.

        Returns:
            Dictionary with all state data
        """
        return {
            "prospect_id": self.prospect_id,
            "current_stage": self.current_stage,
            "messages": self.get_conversation_summary(),
        }

    def save_to_file(self, filepath: Path) -> None:
        """Save conversation to JSON file.

        Args:
            filepath: Path to save to
        """
        data = self.export_for_storage()
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)

    @staticmethod
    def load_from_file(filepath: Path) -> ChatState:
        """Load conversation from JSON file.

        Args:
            filepath: Path to load from

        Returns:
            ChatState instance with loaded data
        """
        with open(filepath) as f:
            data = json.load(f)

        state = ChatState()
        state.prospect_id = data.get("prospect_id")
        state.current_stage = data.get("current_stage")

        for msg_data in data.get("messages", []):
            state.messages.append(ChatMessage.from_dict(msg_data))

        return state
