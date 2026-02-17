"""JSON and Markdown file I/O helpers."""

import json
import os
import tempfile
from typing import Any, Optional


def ensure_dir(path: str) -> None:
    """Create directory and all parents if they don't exist."""
    if path:
        os.makedirs(path, exist_ok=True)


def write_json(filepath: str, data: Any) -> None:
    """Write data as formatted JSON atomically. Creates parent directories as needed.

    Uses write-to-temp-then-rename to avoid partial writes on crash.
    """
    dir_path = os.path.dirname(filepath) or "."
    ensure_dir(dir_path)
    fd, tmp_path = tempfile.mkstemp(dir=dir_path, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(tmp_path, filepath)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def read_json(filepath: str) -> Optional[Any]:
    """Read JSON file. Returns None if file does not exist or contains invalid JSON."""
    if not os.path.exists(filepath):
        return None
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, ValueError):
        return None


def write_markdown(filepath: str, content: str) -> None:
    """Write content to a Markdown file. Creates parent directories as needed."""
    ensure_dir(os.path.dirname(filepath))
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
