"""Rich → Streamlit formatting adapters.

Converts Rich-formatted terminal output to Streamlit-compatible markdown
and structured output for beautiful web display.
"""

from __future__ import annotations

import html
import json
import re
from typing import Union


def format_research_output(data: dict) -> Union[str, dict]:
    """Format research output for Streamlit display.

    Args:
        data: Research data dict with company, findings, summary

    Returns:
        Streamlit-compatible markdown or structured output
    """
    if not isinstance(data, dict):
        return str(data)

    output_parts = []

    if "company" in data:
        output_parts.append(f"## {data['company']}\n")

    if "summary" in data:
        output_parts.append(f"**Summary:** {data['summary']}\n")

    if "findings" in data and isinstance(data["findings"], list):
        output_parts.append("### Key Findings\n")
        for finding in data["findings"]:
            output_parts.append(f"- {finding}")
        output_parts.append("")

    if "metadata" in data:
        output_parts.append("### Metadata\n")
        output_parts.append(f"```\n{json.dumps(data['metadata'], indent=2)}\n```")

    return "\n".join(output_parts) if output_parts else str(data)


def format_persona_output(data: dict) -> Union[str, dict]:
    """Format persona output for Streamlit display.

    Args:
        data: Persona data dict with personas list

    Returns:
        Streamlit-compatible markdown or structured output
    """
    if not isinstance(data, dict):
        return str(data)

    output_parts = ["## Personas\n"]

    if "personas" in data and isinstance(data["personas"], list):
        for i, persona in enumerate(data["personas"], 1):
            output_parts.append(f"### Persona {i}: {persona.get('name', 'Unknown')}\n")

            if "pain_points" in persona:
                output_parts.append("**Pain Points:**")
                for pain in persona["pain_points"]:
                    output_parts.append(f"- {pain}")
                output_parts.append("")

            if "motivation" in persona:
                output_parts.append(f"**Motivation:** {persona['motivation']}\n")

            if "role" in persona:
                output_parts.append(f"**Role:** {persona['role']}\n")

            output_parts.append("")

    return "\n".join(output_parts) if output_parts else str(data)


def format_error_output(message: str) -> str:
    """Format error message for Streamlit display.

    Args:
        message: Error message text (will be escaped to prevent XSS)

    Returns:
        Formatted error message (safe for Streamlit markdown)
    """
    # Escape HTML to prevent XSS attacks
    safe_message = html.escape(str(message))
    return f"🚨 **Error:** {safe_message}"


def format_assistant_output(output: Union[str, dict]) -> Union[str, dict]:
    """Format assistant output for Streamlit display.

    Args:
        output: Assistant response (text or structured)

    Returns:
        Streamlit-compatible output
    """
    if isinstance(output, str):
        return output

    if isinstance(output, dict):
        output_type = output.get("type", "unknown")

        if output_type == "research_complete":
            return format_research_output(output)
        elif output_type == "personas_complete":
            return format_persona_output(output)
        elif output_type == "error":
            return format_error_output(output.get("message", "Unknown error"))
        else:
            # Generic structured output
            return json.dumps(output, indent=2)

    return str(output)


def format_markdown_for_streamlit(markdown: str) -> str:
    """Convert markdown to Streamlit-compatible format.

    Streamlit supports markdown directly, but we clean up some Rich-specific
    formatting tags like [bold cyan] → HTML or markdown equivalents.

    Args:
        markdown: Raw markdown text

    Returns:
        Streamlit-compatible markdown
    """
    if not isinstance(markdown, str):
        return str(markdown)

    # Remove Rich color/style tags: [bold cyan]text[/bold cyan] → text
    result = re.sub(r"\[/?[a-z_\s]+\]", "", markdown)

    # Clean up any double spaces
    result = re.sub(r"  +", " ", result)

    return result.strip()
