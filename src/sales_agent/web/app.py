"""Streamlit web app for Sales Agent.

Interactive conversational interface for sales reps to chat with AI agents.
Supports multi-turn conversations, file persistence, and beautiful Rich formatting.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Optional

import streamlit as st

from sales_agent.config import Config
from sales_agent.core.orchestrator import Orchestrator
from sales_agent.core.prospect_manager import ProspectManager
from sales_agent.web.chat_state import ChatState
from sales_agent.web.formatting import (
    format_error_output,
    format_markdown_for_streamlit,
)


def get_data_dir() -> str:
    """Get data directory from environment or use default."""
    return os.getenv("SALES_AGENT_DATA_DIR", "data")


def initialize_session_state() -> None:
    """Initialize Streamlit session state."""
    if "chat_state" not in st.session_state:
        st.session_state.chat_state = ChatState()
    if "prospect_id" not in st.session_state:
        st.session_state.prospect_id = None
    if "config" not in st.session_state:
        st.session_state.config = Config(data_dir=get_data_dir())
    if "orchestrator" not in st.session_state:
        st.session_state.orchestrator = Orchestrator(config=st.session_state.config)
    if "prospect_manager" not in st.session_state:
        st.session_state.prospect_manager = ProspectManager(get_data_dir())


def get_prospect_list() -> list[str]:
    """Get list of existing prospects."""
    prospects_dir = Path(get_data_dir()) / "prospects"
    if not prospects_dir.exists():
        return []

    prospects = []
    for item in prospects_dir.iterdir():
        if item.is_dir():
            manifest_file = item / "manifest.json"
            if manifest_file.exists():
                prospects.append(item.name)

    return sorted(prospects)


def render_chat_message(role: str, content: str) -> None:
    """Render a chat message."""
    if role == "user":
        with st.chat_message("user"):
            st.markdown(content)
    else:
        with st.chat_message("assistant"):
            # Format markdown for Streamlit
            formatted = format_markdown_for_streamlit(content)
            st.markdown(formatted)


def render_chat_history() -> None:
    """Render all messages from chat history."""
    for msg in st.session_state.chat_state.messages:
        render_chat_message(msg.role, msg.content)


def save_conversation() -> None:
    """Save current conversation to file."""
    if st.session_state.prospect_id:
        prospect_dir = Path(get_data_dir()) / "prospects" / st.session_state.prospect_id
        prospect_dir.mkdir(parents=True, exist_ok=True)

        chat_file = prospect_dir / "conversation.json"
        st.session_state.chat_state.save_to_file(chat_file)


def load_conversation(prospect_id: str) -> None:
    """Load conversation for a prospect."""
    prospect_dir = Path(get_data_dir()) / "prospects" / prospect_id
    chat_file = prospect_dir / "conversation.json"

    if chat_file.exists():
        st.session_state.chat_state = ChatState.load_from_file(chat_file)
    else:
        st.session_state.chat_state = ChatState()

    st.session_state.prospect_id = prospect_id


def validate_user_input(user_input: str) -> tuple[bool, Optional[str]]:
    """Validate user input before processing.

    Args:
        user_input: User query text

    Returns:
        (is_valid, error_message) tuple
    """
    if not user_input or not isinstance(user_input, str):
        return False, "Input cannot be empty"

    if len(user_input.strip()) == 0:
        return False, "Input cannot contain only whitespace"

    if len(user_input) > 5000:
        return False, "Input is too long (max 5000 characters)"

    return True, None


def process_user_input(user_input: str) -> None:
    """Process user input and update conversation state.

    Validates input, routes to orchestrator, handles errors gracefully.
    """
    # Validate input
    is_valid, error_msg = validate_user_input(user_input)
    if not is_valid:
        st.session_state.chat_state.add_message("user", user_input)
        response = format_error_output(error_msg or "Invalid input")
        st.session_state.chat_state.add_message("assistant", response)
        save_conversation()
        return

    # Add user message
    st.session_state.chat_state.add_message("user", user_input)

    try:
        # Validate prospect context
        if not st.session_state.prospect_id:
            raise ValueError("No prospect selected")

        # Route command with error handling
        command = user_input.lower().strip().split()[0]
        route = st.session_state.orchestrator.route_command(command)

        if route:
            agent_name = route["agent"]
            stage = route["stage"]

            # Update context
            st.session_state.chat_state.set_prospect_context(
                st.session_state.prospect_id,
                stage,
            )

            # In production, this would invoke the actual agent via st.spinner()
            response = (
                f"📊 Running **{agent_name}** stage...\n\n"
                f"Agent: `{agent_name}`\n"
                f"Stage: `{stage}`\n"
                f"Prospect: `{st.session_state.prospect_id}`\n\n"
                f"[View agent logs in terminal]"
            )
        else:
            response = (
                "I didn't recognize that command. Try:\n\n"
                "- **research** - Research the prospect\n"
                "- **personas** - Build buyer personas\n"
                "- **messaging** - Create messaging\n"
                "- **outreach** - Plan outreach\n"
                "- **pipeline** - Manage pipeline\n"
                "- **follow-ups** - Schedule follow-ups"
            )

    except ValueError as e:
        response = format_error_output(str(e))
    except Exception as e:
        response = format_error_output(f"Unexpected error: {str(e)}")

    # Add assistant response
    st.session_state.chat_state.add_message("assistant", response)
    save_conversation()


def main() -> None:
    """Main Streamlit app."""
    st.set_page_config(
        page_title="Sales Agent",
        page_icon="🎯",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    # Initialize session
    initialize_session_state()

    # Header
    st.markdown("# 🎯 Sales Agent Chat")
    st.markdown("AI-powered conversational interface for B2B sales workflows")

    # Sidebar
    with st.sidebar:
        st.markdown("## Settings")

        # Prospect selector
        prospects = get_prospect_list()
        if prospects:
            selected = st.selectbox(
                "Select Prospect",
                prospects,
                key="prospect_selector",
            )
            if selected != st.session_state.prospect_id:
                load_conversation(selected)
                st.session_state.prospect_id = selected
                st.rerun()
        else:
            st.info("No prospects found. Create one in the terminal first.")

        # Clear conversation
        if st.button("Clear Conversation"):
            st.session_state.chat_state.clear()
            st.session_state.prospect_id = None
            save_conversation()
            st.rerun()

        # Export button
        if st.session_state.chat_state.messages:
            export_data = st.session_state.chat_state.export_for_storage()
            st.download_button(
                label="📥 Export Conversation",
                data=json.dumps(export_data, indent=2),
                file_name="conversation.json",
                mime="application/json",
            )

    # Main chat area
    if not st.session_state.prospect_id:
        st.info(
            "👈 Select a prospect from the sidebar or create one in the terminal:\n"
            "`sales-agent prospect new 'Company Name'`"
        )
    else:
        # Prospect info
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(f"### Chatting with {st.session_state.prospect_id}")
        with col2:
            if st.session_state.chat_state.current_stage:
                st.markdown(f"**Stage:** `{st.session_state.chat_state.current_stage}`")

        # Chat display
        st.divider()
        render_chat_history()

        # Chat input
        st.divider()
        user_input = st.chat_input("Type a command (research, personas, messaging...)")
        if user_input:
            process_user_input(user_input)
            st.rerun()


if __name__ == "__main__":
    main()
