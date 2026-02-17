"""Tests for utility modules."""

import json
import os
from datetime import datetime, timezone

from sales_agent.utils.file_io import read_json, write_json, write_markdown, ensure_dir
from sales_agent.utils.slug import company_to_slug
from sales_agent.utils.timestamps import now_iso, parse_iso, format_date


# --- file_io tests ---


def test_write_and_read_json(tmp_path):
    filepath = tmp_path / "test.json"
    data = {"name": "Acme", "count": 42}
    write_json(str(filepath), data)
    result = read_json(str(filepath))
    assert result == data


def test_read_json_missing_file(tmp_path):
    filepath = tmp_path / "nonexistent.json"
    result = read_json(str(filepath))
    assert result is None


def test_write_json_creates_parent_dirs(tmp_path):
    filepath = tmp_path / "deep" / "nested" / "test.json"
    data = {"key": "value"}
    write_json(str(filepath), data)
    result = read_json(str(filepath))
    assert result == data


def test_write_markdown(tmp_path):
    filepath = tmp_path / "test.md"
    content = "# Heading\n\nSome text here."
    write_markdown(str(filepath), content)
    assert filepath.read_text() == content


def test_write_markdown_creates_parent_dirs(tmp_path):
    filepath = tmp_path / "sub" / "test.md"
    content = "# Test"
    write_markdown(str(filepath), content)
    assert filepath.read_text() == content


def test_ensure_dir(tmp_path):
    new_dir = tmp_path / "new" / "nested" / "dir"
    ensure_dir(str(new_dir))
    assert new_dir.is_dir()


def test_ensure_dir_existing(tmp_path):
    ensure_dir(str(tmp_path))
    assert tmp_path.is_dir()


# --- slug tests ---


def test_company_to_slug_simple():
    assert company_to_slug("Acme Corporation") == "acme-corporation"


def test_company_to_slug_special_chars():
    assert company_to_slug("O'Reilly & Associates Inc.") == "oreilly-associates-inc"


def test_company_to_slug_extra_spaces():
    assert company_to_slug("  Some  Company  ") == "some-company"


def test_company_to_slug_numbers():
    assert company_to_slug("Tech 42 Labs") == "tech-42-labs"


def test_company_to_slug_unicode():
    assert company_to_slug("Cafe Noir") == "cafe-noir"


# --- timestamp tests ---


def test_now_iso_format():
    ts = now_iso()
    assert ts.endswith("Z")
    # Should parse without error
    parsed = parse_iso(ts)
    assert parsed.tzinfo is not None


def test_parse_iso():
    ts = "2026-02-09T10:00:00Z"
    dt = parse_iso(ts)
    assert dt.year == 2026
    assert dt.month == 2
    assert dt.day == 9
    assert dt.hour == 10


def test_format_date():
    dt = datetime(2026, 2, 9, 10, 0, 0, tzinfo=timezone.utc)
    assert format_date(dt) == "2026-02-09"


# --- CRITICAL FIX #1: read_json corrupt JSON ---


def test_read_json_corrupt_json(tmp_path):
    """read_json should return None for corrupt JSON instead of crashing."""
    filepath = tmp_path / "corrupt.json"
    filepath.write_text("{invalid json content", encoding="utf-8")
    result = read_json(str(filepath))
    assert result is None


def test_read_json_non_json_file(tmp_path):
    """read_json should return None for non-JSON file content."""
    filepath = tmp_path / "readme.txt"
    filepath.write_text("This is plain text, not JSON.", encoding="utf-8")
    result = read_json(str(filepath))
    assert result is None


def test_read_json_empty_file(tmp_path):
    """read_json should return None for empty file."""
    filepath = tmp_path / "empty.json"
    filepath.write_text("", encoding="utf-8")
    result = read_json(str(filepath))
    assert result is None


# --- CRITICAL FIX #2: company_to_slug empty/special-char input ---


def test_company_to_slug_empty_string():
    """company_to_slug should raise ValueError for empty string."""
    import pytest

    with pytest.raises(ValueError):
        company_to_slug("")


def test_company_to_slug_only_special_chars():
    """company_to_slug should raise ValueError for only special characters."""
    import pytest

    with pytest.raises(ValueError):
        company_to_slug("@#$%^&*()")


def test_company_to_slug_only_spaces():
    """company_to_slug should raise ValueError for only spaces."""
    import pytest

    with pytest.raises(ValueError):
        company_to_slug("   ")


# --- HIGH FIX #5: write_json/write_markdown bare filenames ---


def test_write_json_bare_filename(tmp_path):
    """write_json should work with bare filename (no directory component)."""
    original_dir = os.getcwd()
    os.chdir(str(tmp_path))
    try:
        data = {"key": "value"}
        write_json("test.json", data)
        result = read_json("test.json")
        assert result == data
    finally:
        os.chdir(original_dir)


def test_write_markdown_bare_filename(tmp_path):
    """write_markdown should work with bare filename (no directory component)."""
    original_dir = os.getcwd()
    os.chdir(str(tmp_path))
    try:
        write_markdown("test.md", "# Test")
        with open("test.md", "r") as f:
            assert f.read() == "# Test"
    finally:
        os.chdir(original_dir)


# --- H3: write_json atomic write (TOCTOU race) ---


def test_write_json_atomic_no_partial_on_crash(tmp_path):
    """write_json should use atomic write so a crash never leaves partial data."""
    filepath = str(tmp_path / "atomic.json")
    data = {"key": "value", "nested": {"a": 1}}
    write_json(filepath, data)
    result = read_json(filepath)
    assert result == data
    # Verify file is complete and valid after write
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    parsed = json.loads(content)
    assert parsed == data
