"""Shared prospect path validation utilities.

Extracted from prospect_tools, knowledge_graph_tools, pipeline_tools,
and scheduling_tools to eliminate duplication.
"""

from __future__ import annotations

import os


def validate_prospect_id(prospect_id: str) -> None:
    """Reject prospect IDs that contain path traversal.

    Raises:
        ValueError: If prospect_id contains '..', '/', or '\\'.
    """
    if ".." in prospect_id or "/" in prospect_id or "\\" in prospect_id:
        raise ValueError(f"Invalid prospect ID: {prospect_id!r}")


def prospect_dir(prospect_id: str, data_dir: str) -> str:
    """Resolve and validate the prospect directory path.

    Args:
        prospect_id: The prospect slug (e.g. "acme-corp").
        data_dir: Root data directory.

    Returns:
        The absolute path to the prospect directory.

    Raises:
        ValueError: If prospect_id is invalid or escapes the prospects directory.
    """
    validate_prospect_id(prospect_id)
    prospects_dir = os.path.join(data_dir, "prospects")
    prospect_path = os.path.join(prospects_dir, prospect_id)
    resolved = os.path.realpath(prospect_path)
    if not resolved.startswith(os.path.realpath(prospects_dir) + os.sep):
        raise ValueError(f"Prospect ID escapes prospects directory: {prospect_id!r}")
    return prospect_path
