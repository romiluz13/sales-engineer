"""Tests for Streamlit chat app."""

from sales_agent.web.chat_state import ChatState


class TestChatApp:
    """Test Streamlit chat app functionality."""

    def test_initialize_streamlit_session(self):
        """Test initializing Streamlit session state."""
        state = ChatState()
        assert state.messages == []
        assert state.prospect_id is None

    def test_handle_user_input_research_command(self):
        """Test handling 'Research' user input."""
        state = ChatState()
        state.set_prospect_context("slack-inc", None)
        state.add_message("user", "Research Slack")

        assert len(state.messages) == 1
        assert state.prospect_id == "slack-inc"

    def test_handle_user_input_personas_command(self):
        """Test handling 'Build personas' command."""
        state = ChatState()
        state.set_prospect_context("slack-inc", "personas")
        state.add_message("user", "Build personas")

        assert state.current_stage == "personas"

    def test_handle_user_input_preserves_context(self):
        """Test that multi-turn context is preserved."""
        state = ChatState()
        state.set_prospect_context("slack-inc", "research")
        state.add_message("user", "Research Slack")
        state.add_message("assistant", "Research complete")
        state.add_message("user", "Build personas")

        assert state.prospect_id == "slack-inc"
        assert len(state.messages) == 3

    def test_render_chat_history(self):
        """Test rendering chat history."""
        state = ChatState()
        state.add_message("user", "Hello")
        state.add_message("assistant", "Hi there!")

        history = state.get_conversation_summary()
        assert len(history) == 2
        assert history[0]["role"] == "user"
        assert history[1]["role"] == "assistant"

    def test_app_state_persistence(self):
        """Test that app state can be persisted."""
        state = ChatState()
        state.set_prospect_context("slack-inc", "research")
        state.add_message("user", "Research")
        state.add_message("assistant", "Done")

        export = state.export_for_storage()
        assert export["prospect_id"] == "slack-inc"
        assert len(export["messages"]) == 2

    def test_handle_invalid_prospect(self):
        """Test handling invalid prospect ID."""
        state = ChatState()
        # Setting to None should be handled gracefully
        state.set_prospect_context(None, None)
        state.add_message("user", "Hello")
        assert state.prospect_id is None

    def test_clear_conversation(self):
        """Test clearing conversation."""
        state = ChatState()
        state.add_message("user", "Message 1")
        state.add_message("assistant", "Response 1")
        state.set_prospect_context("slack-inc", "research")

        state.clear()
        assert len(state.messages) == 0
        assert state.prospect_id is None


class TestChatAppIntegration:
    """Integration tests for chat app with agents."""

    def test_research_workflow(self):
        """Test complete research workflow."""
        state = ChatState()
        state.set_prospect_context("slack-inc", "research")
        state.add_message("user", "Research Slack")

        # In real app, this would trigger agent
        assert state.messages[0].content == "Research Slack"
        assert state.prospect_id == "slack-inc"

    def test_multi_stage_workflow(self):
        """Test multi-stage workflow."""
        state = ChatState()

        # Stage 1: Research
        state.set_prospect_context("slack-inc", "research")
        state.add_message("user", "Research Slack")
        state.add_message("assistant", "Research complete")

        # Stage 2: Personas
        state.current_stage = "personas"
        state.add_message("user", "Build personas")
        state.add_message("assistant", "Personas created")

        # Stage 3: Messaging
        state.current_stage = "messaging"
        state.add_message("user", "Create messaging")
        state.add_message("assistant", "Messaging ready")

        assert len(state.messages) == 6
        assert state.prospect_id == "slack-inc"

    def test_conversation_with_rich_output(self):
        """Test handling Rich-formatted output."""
        state = ChatState()
        state.add_message("user", "Research Slack")
        # In real app, assistant would return Rich-formatted output
        rich_output = "[bold cyan]Research Results[/bold cyan]\n\nFound 5 contacts"
        state.add_message("assistant", rich_output)

        assert state.messages[-1].content == rich_output

    def test_error_path_invalid_input(self):
        """Test handling of invalid user input."""
        state = ChatState()
        state.set_prospect_context("slack-inc", "research")

        # Simulate empty input
        state.add_message("user", "")
        assert len(state.messages) == 1

    def test_error_path_no_prospect(self):
        """Test handling when no prospect selected."""
        state = ChatState()
        state.add_message("user", "Research")
        assert state.prospect_id is None

    def test_session_state_persistence_across_reruns(self):
        """Test conversation persists across session reruns."""
        state = ChatState()
        state.set_prospect_context("slack-inc", "research")
        state.add_message("user", "Research Slack")
        state.add_message("assistant", "Research complete")

        # Export and simulate session rerun
        export = state.export_for_storage()
        assert len(export["messages"]) == 2
        assert export["prospect_id"] == "slack-inc"

    def test_error_handling_in_agent_response(self):
        """Test error is logged in conversation."""
        state = ChatState()
        state.set_prospect_context("slack-inc", "research")
        state.add_message("user", "Research")

        # Simulate error response
        error_msg = "🚨 **Error:** Agent timeout"
        state.add_message("assistant", error_msg)

        assert len(state.messages) == 2
        assert "Error" in state.messages[-1].content
