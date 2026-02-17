"""Tests for shared utils/paths.py (DRY extraction)."""

import os

import pytest

from sales_agent.utils.paths import validate_prospect_id, prospect_dir


# --- validate_prospect_id ---


def test_validate_prospect_id_accepts_valid_slug():
    """Valid slugs should not raise."""
    validate_prospect_id("acme-corp")
    validate_prospect_id("test-123")
    validate_prospect_id("simple")


def test_validate_prospect_id_rejects_dotdot():
    with pytest.raises(ValueError, match="Invalid prospect ID"):
        validate_prospect_id("../evil")


def test_validate_prospect_id_rejects_slash():
    with pytest.raises(ValueError, match="Invalid prospect ID"):
        validate_prospect_id("a/b")


def test_validate_prospect_id_rejects_backslash():
    with pytest.raises(ValueError, match="Invalid prospect ID"):
        validate_prospect_id("a\\b")


# --- prospect_dir ---


def test_prospect_dir_returns_correct_path(tmp_path):
    data_dir = str(tmp_path)
    prospects_dir = os.path.join(data_dir, "prospects")
    os.makedirs(prospects_dir)

    result = prospect_dir("acme-corp", data_dir)
    expected = os.path.join(data_dir, "prospects", "acme-corp")
    assert result == expected


def test_prospect_dir_rejects_invalid_id(tmp_path):
    data_dir = str(tmp_path)
    os.makedirs(os.path.join(data_dir, "prospects"))

    with pytest.raises(ValueError):
        prospect_dir("../evil", data_dir)


def test_prospect_dir_rejects_symlink_escape(tmp_path):
    """Symlink escaping the prospects directory should be caught."""
    data_dir = str(tmp_path)
    prospects_dir = os.path.join(data_dir, "prospects")
    os.makedirs(prospects_dir)

    # Create a symlink that points outside
    link_path = os.path.join(prospects_dir, "escape")
    os.symlink("/tmp", link_path)

    with pytest.raises(ValueError, match="escapes prospects directory"):
        prospect_dir("escape", data_dir)
