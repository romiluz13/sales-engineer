"""Prospect data read/write tools.

Plain Python functions that can be wrapped as MCP server tools later.
Uses the existing file_io utilities for all JSON operations.
"""

from __future__ import annotations

import os
from typing import Any, Optional

from sales_agent.utils.file_io import read_json, write_json
from sales_agent.utils.paths import prospect_dir as _prospect_dir


def _validate_file_path(file_path: str) -> None:
    """Reject file paths that contain traversal or are absolute."""
    if os.path.isabs(file_path):
        raise ValueError(f"Absolute paths are not allowed: {file_path!r}")
    if ".." in file_path.split(os.sep) or ".." in file_path.split("/"):
        raise ValueError(f"Path traversal is not allowed: {file_path!r}")


def read_prospect_data(
    prospect_id: str,
    file_path: str,
    *,
    data_dir: str = "data",
) -> Optional[Any]:
    """Read JSON data from a file within a prospect's folder.

    Args:
        prospect_id: The prospect slug (e.g. "acme-corp").
        file_path: Relative path within the prospect folder (e.g. "research/company.json").
        data_dir: Root data directory. Defaults to "data".

    Returns:
        Parsed JSON data, or None if the file does not exist or is corrupt.

    Raises:
        ValueError: If file_path contains path traversal or is absolute.
    """
    _validate_file_path(file_path)
    prospect_path = _prospect_dir(prospect_id, data_dir)
    full_path = os.path.join(prospect_path, file_path)
    return read_json(full_path)


def write_prospect_data(
    prospect_id: str,
    file_path: str,
    data: Any,
    *,
    data_dir: str = "data",
) -> None:
    """Write JSON data to a file within a prospect's folder.

    Args:
        prospect_id: The prospect slug (e.g. "acme-corp").
        file_path: Relative path within the prospect folder (e.g. "research/pain_points.json").
        data: Data to serialize as JSON.
        data_dir: Root data directory. Defaults to "data".

    Raises:
        ValueError: If file_path contains path traversal or is absolute.
    """
    _validate_file_path(file_path)
    prospect_path = _prospect_dir(prospect_id, data_dir)
    full_path = os.path.join(prospect_path, file_path)
    write_json(full_path, data)


def get_prospect_status(
    prospect_id: str,
    *,
    data_dir: str = "data",
) -> Optional[dict]:
    """Return a summary dict from the prospect's manifest.json.

    Args:
        prospect_id: The prospect slug (e.g. "acme-corp").
        data_dir: Root data directory. Defaults to "data".

    Returns:
        A dict with key manifest fields, or None if the prospect does not exist.

    Raises:
        ValueError: If prospect_id contains path traversal characters.
    """
    prospect_path = _prospect_dir(prospect_id, data_dir)
    manifest_path = os.path.join(prospect_path, "manifest.json")
    manifest = read_json(manifest_path)
    if manifest is None:
        return None
    return {
        "id": manifest.get("id"),
        "company_name": manifest.get("company_name"),
        "current_stage": manifest.get("current_stage"),
        "stages_completed": manifest.get("stages_completed", []),
        "priority": manifest.get("priority"),
        "deal_value": manifest.get("deal_value"),
        "knowledge_graph": manifest.get("knowledge_graph", {}),
        "updated_at": manifest.get("updated_at"),
    }
