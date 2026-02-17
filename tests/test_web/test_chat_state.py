"""Tests for Streamlit chat state management."""

import json
import tempfile
from pathlib import Path


from sales_agent.web.chat_state import ChatMessage, ChatState


class TestChatMessage:
    """Test ChatMessage model."""

    def test_create_user_message(self):
        """Test creating a user message."""
        msg = ChatMessage(role="user", content="Research Slack")
        assert msg.role == "user"
        assert msg.content == "Research Slack"
        assert msg.timestamp is not None

    def test_create_assistant_message(self):
        """Test creating an assistant message."""
        msg = ChatMessage(role="assistant", content="Starting research...")
        assert msg.role == "assistant"
        assert msg.content == "Starting research..."

    def test_message_to_dict(self):
        """Test converting message to dict."""
        msg = ChatMessage(role="user", content="Test", timestamp=1234567890.0)
        d = msg.to_dict()
        assert d["role"] == "user"
        assert d["content"] == "Test"
        assert d["timestamp"] == 1234567890.0


class TestChatState:
    """Test ChatState session management."""

    def test_create_empty_state(self):
        """Test creating a new chat state."""
        state = ChatState()
        assert state.messages == []
        assert state.prospect_id is None
        assert state.current_stage is None

    def test_add_message(self):
        """Test adding messages to state."""
        state = ChatState()
        state.add_message("user", "Research Slack")
        assert len(state.messages) == 1
        assert state.messages[0].role == "user"
        assert state.messages[0].content == "Research Slack"

    def test_add_multiple_messages(self):
        """Test adding multiple messages."""
        state = ChatState()
        state.add_message("user", "Research Slack")
        state.add_message("assistant", "Starting research...")
        state.add_message("user", "Build personas")
        assert len(state.messages) == 3
        assert state.messages[0].role == "user"
        assert state.messages[2].role == "user"

    def test_set_prospect_context(self):
        """Test setting prospect context."""
        state = ChatState()
        state.set_prospect_context("slack-inc", "research")
        assert state.prospect_id == "slack-inc"
        assert state.current_stage == "research"

    def test_clear_state(self):
        """Test clearing conversation state."""
        state = ChatState()
        state.add_message("user", "Hello")
        state.add_message("assistant", "Hi there")
        state.set_prospect_context("slack-inc", "research")

        state.clear()
        assert state.messages == []
        assert state.prospect_id is None
        assert state.current_stage is None

    def test_get_conversation_summary(self):
        """Test getting conversation summary."""
        state = ChatState()
        state.add_message("user", "Research Slack")
        state.add_message("assistant", "Complete")

        summary = state.get_conversation_summary()
        assert len(summary) == 2
        assert summary[0]["role"] == "user"
        assert summary[1]["role"] == "assistant"

    def test_save_to_file(self):
        """Test saving conversation to file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            state = ChatState()
            state.add_message("user", "Research Slack")
            state.add_message("assistant", "Complete")
            state.set_prospect_context("slack-inc", "research")

            filepath = Path(tmpdir) / "chat.json"
            state.save_to_file(filepath)

            assert filepath.exists()
            with open(filepath) as f:
                data = json.load(f)
            assert data["prospect_id"] == "slack-inc"
            assert len(data["messages"]) == 2

    def test_load_from_file(self):
        """Test loading conversation from file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create and save state
            state1 = ChatState()
            state1.add_message("user", "Research Slack")
            state1.set_prospect_context("slack-inc", "research")

            filepath = Path(tmpdir) / "chat.json"
            state1.save_to_file(filepath)

            # Load into new state
            state2 = ChatState.load_from_file(filepath)
            assert state2.prospect_id == "slack-inc"
            assert len(state2.messages) == 1
            assert state2.messages[0].content == "Research Slack"

    def test_export_for_storage(self):
        """Test exporting state to storage format."""
        state = ChatState()
        state.add_message("user", "Research Slack")
        state.add_message("assistant", "Complete")
        state.set_prospect_context("slack-inc", "research")

        export = state.export_for_storage()
        assert export["prospect_id"] == "slack-inc"
        assert export["current_stage"] == "research"
        assert len(export["messages"]) == 2

    def test_conversation_history_limits(self):
        """Test that we can handle large conversation histories."""
        state = ChatState()
        # Add 100 messages
        for i in range(100):
            role = "user" if i % 2 == 0 else "assistant"
            state.add_message(role, f"Message {i}")

        assert len(state.messages) == 100
        summary = state.get_conversation_summary()
        assert len(summary) == 100
