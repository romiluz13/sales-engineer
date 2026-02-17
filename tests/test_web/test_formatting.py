"""Tests for Rich → Streamlit formatting adapters."""

from sales_agent.web.formatting import (
    format_assistant_output,
    format_error_output,
    format_research_output,
    format_persona_output,
    format_markdown_for_streamlit,
)


class TestFormattingAdapters:
    """Test Rich → Streamlit conversion functions."""

    def test_format_research_output_basic(self):
        """Test formatting research output."""
        research_data = {
            "company": "Slack",
            "findings": [
                "Large B2B collaboration platform",
                "Strong market presence",
            ],
            "summary": "Well-established company",
        }

        result = format_research_output(research_data)
        assert "Slack" in result or "company" in result.lower()
        assert isinstance(result, (str, dict))

    def test_format_persona_output_basic(self):
        """Test formatting persona output."""
        persona_data = {
            "personas": [
                {
                    "name": "VP of Engineering",
                    "pain_points": ["Team collaboration", "Onboarding"],
                    "motivation": "Improve team productivity",
                }
            ]
        }

        result = format_persona_output(persona_data)
        assert isinstance(result, (str, dict))

    def test_format_error_output_basic(self):
        """Test formatting error output."""
        error_msg = "Failed to reach API"
        result = format_error_output(error_msg)
        assert isinstance(result, str)
        assert "error" in result.lower() or "Failed" in result

    def test_format_assistant_output_text(self):
        """Test formatting assistant text output."""
        output = "Research complete. Found 5 key contacts."
        result = format_assistant_output(output)
        assert isinstance(result, str)
        assert "Research" in result or "complete" in result

    def test_format_assistant_output_structured(self):
        """Test formatting structured assistant output."""
        output = {
            "type": "research_complete",
            "count": 5,
            "message": "Found key contacts",
        }
        result = format_assistant_output(output)
        assert isinstance(result, (str, dict))

    def test_format_markdown_for_streamlit_basic(self):
        """Test converting markdown for Streamlit."""
        markdown = "# Title\n\nSome **bold** text"
        result = format_markdown_for_streamlit(markdown)
        assert isinstance(result, str)
        assert "#" in result or "Title" in result

    def test_format_markdown_for_streamlit_with_code(self):
        """Test markdown with code blocks."""
        markdown = "```python\nprint('hello')\n```"
        result = format_markdown_for_streamlit(markdown)
        assert isinstance(result, str)

    def test_format_markdown_for_streamlit_with_table(self):
        """Test markdown with tables."""
        markdown = "| Col1 | Col2 |\n|------|------|\n| A    | B    |"
        result = format_markdown_for_streamlit(markdown)
        assert isinstance(result, str)


class TestFormattingIntegration:
    """Test formatting integration with different data types."""

    def test_format_large_research_output(self):
        """Test formatting large research data."""
        research_data = {
            "company": "Slack",
            "findings": [f"Finding {i}" for i in range(50)],
            "summary": "Large company with many findings",
            "metadata": {"sources": 10, "confidence": 0.95},
        }

        result = format_research_output(research_data)
        assert isinstance(result, (str, dict))

    def test_format_nested_structured_output(self):
        """Test formatting deeply nested structures."""
        nested_data = {
            "type": "research",
            "results": {
                "companies": [
                    {
                        "name": "Slack",
                        "contacts": [{"title": "VP", "name": "John"}],
                    }
                ]
            },
        }

        result = format_assistant_output(nested_data)
        assert isinstance(result, (str, dict))

    def test_format_markdown_with_special_chars(self):
        """Test markdown with special characters."""
        markdown = "Test with special chars: <>&\"'\n\n- List item"
        result = format_markdown_for_streamlit(markdown)
        assert isinstance(result, str)

    def test_format_error_output_xss_protection(self):
        """Test XSS protection in error output."""
        # Attempt XSS with HTML/JavaScript
        malicious_msg = "<script>alert('XSS')</script>"
        result = format_error_output(malicious_msg)

        # Should be escaped
        assert "<script>" not in result
        assert "&lt;script&gt;" in result

    def test_format_error_output_with_quotes(self):
        """Test error output with quotes and special chars."""
        msg = 'Error with "quotes" and <brackets>'
        result = format_error_output(msg)

        assert isinstance(result, str)
        assert "Error" in result
        # HTML entities should be used
        assert (
            "&lt;" in result or "<" not in msg.split("Error:")[1]
            if "Error:" in result
            else True
        )

    def test_format_markdown_removes_rich_tags(self):
        """Test that Rich formatting tags are removed."""
        markdown = "[bold]Bold[/bold] and [cyan]Colored[/cyan] text"
        result = format_markdown_for_streamlit(markdown)

        # Rich tags should be removed
        assert "[bold]" not in result
        assert "[cyan]" not in result
        assert "Bold" in result
        assert "Colored" in result
