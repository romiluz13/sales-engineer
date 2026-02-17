"""Tests for ProspectManager."""

import os

import pytest

from sales_agent.core.prospect_manager import ProspectManager


@pytest.fixture
def manager(tmp_path):
    """ProspectManager with a temp data directory."""
    return ProspectManager(data_dir=str(tmp_path))


def test_create_prospect_basic(manager):
    manifest = manager.create_prospect("Acme Corporation")
    assert manifest.id == "acme-corporation"
    assert manifest.company_name == "Acme Corporation"
    assert manifest.priority == "medium"
    assert manifest.current_stage == "research"


def test_create_prospect_with_options(manager):
    manifest = manager.create_prospect(
        "Acme Corp", website="https://acme.com", priority="high"
    )
    assert manifest.website == "https://acme.com"
    assert manifest.priority == "high"


def test_create_prospect_creates_folder_structure(manager):
    manager.create_prospect("Acme Corp")
    slug = "acme-corp"
    base = os.path.join(manager.prospects_dir, slug)
    assert os.path.isdir(base)
    assert os.path.isfile(os.path.join(base, "manifest.json"))
    for subdir in [
        "research",
        "personas",
        "messaging",
        "outreach",
        "pipeline",
        "follow_ups",
        "notes",
        "notes/meeting_notes",
    ]:
        assert os.path.isdir(os.path.join(base, subdir)), f"Missing directory: {subdir}"


def test_create_prospect_writes_manifest_json(manager):
    manager.create_prospect("Test Co")
    from sales_agent.utils.file_io import read_json

    manifest_path = os.path.join(manager.prospects_dir, "test-co", "manifest.json")
    data = read_json(manifest_path)
    assert data is not None
    assert data["id"] == "test-co"
    assert data["company_name"] == "Test Co"


def test_create_prospect_duplicate_raises(manager):
    manager.create_prospect("Acme Corp")
    with pytest.raises(FileExistsError):
        manager.create_prospect("Acme Corp")


def test_list_prospects_empty(manager):
    prospects = manager.list_prospects()
    assert prospects == []


def test_list_prospects_returns_all(manager):
    manager.create_prospect("Alpha Inc")
    manager.create_prospect("Beta Corp")
    prospects = manager.list_prospects()
    assert len(prospects) == 2
    names = {p.company_name for p in prospects}
    assert "Alpha Inc" in names
    assert "Beta Corp" in names


def test_list_prospects_filter_by_priority(manager):
    manager.create_prospect("Alpha Inc", priority="high")
    manager.create_prospect("Beta Corp", priority="low")
    prospects = manager.list_prospects(priority="high")
    assert len(prospects) == 1
    assert prospects[0].company_name == "Alpha Inc"


def test_list_prospects_filter_by_stage(manager):
    manager.create_prospect("Alpha Inc")
    manager.create_prospect("Beta Corp")
    manager.update_manifest("beta-corp", {"current_stage": "personas"})
    prospects = manager.list_prospects(stage="personas")
    assert len(prospects) == 1
    assert prospects[0].company_name == "Beta Corp"


def test_get_prospect(manager):
    manager.create_prospect("Acme Corp")
    manifest = manager.get_prospect("acme-corp")
    assert manifest.id == "acme-corp"
    assert manifest.company_name == "Acme Corp"


def test_get_prospect_not_found(manager):
    result = manager.get_prospect("nonexistent")
    assert result is None


def test_update_manifest(manager):
    manager.create_prospect("Acme Corp")
    manager.update_manifest(
        "acme-corp",
        {
            "current_stage": "personas",
            "priority": "high",
            "tags": ["enterprise"],
        },
    )
    manifest = manager.get_prospect("acme-corp")
    assert manifest.current_stage == "personas"
    assert manifest.priority == "high"
    assert manifest.tags == ["enterprise"]


def test_update_manifest_not_found(manager):
    with pytest.raises(FileNotFoundError):
        manager.update_manifest("nonexistent", {"priority": "high"})


# --- CRITICAL FIX #3: Path traversal in get_prospect/update_manifest ---


def test_get_prospect_path_traversal_dotdot(manager):
    """get_prospect should reject slugs with path traversal."""
    with pytest.raises(ValueError):
        manager.get_prospect("../config")


def test_get_prospect_path_traversal_deep(manager):
    """get_prospect should reject deep path traversal."""
    with pytest.raises(ValueError):
        manager.get_prospect("../../etc/passwd")


def test_get_prospect_path_traversal_slash(manager):
    """get_prospect should reject slugs with forward slashes."""
    with pytest.raises(ValueError):
        manager.get_prospect("foo/bar")


def test_get_prospect_path_traversal_backslash(manager):
    """get_prospect should reject slugs with backslashes."""
    with pytest.raises(ValueError):
        manager.get_prospect("foo\\bar")


def test_update_manifest_path_traversal(manager):
    """update_manifest should reject slugs with path traversal."""
    with pytest.raises(ValueError):
        manager.update_manifest("../config", {"priority": "high"})


def test_update_manifest_path_traversal_deep(manager):
    """update_manifest should reject deep path traversal."""
    with pytest.raises(ValueError):
        manager.update_manifest("../../etc/passwd", {"priority": "high"})


# --- CRITICAL FIX #4: create_prospect with empty name ---


def test_create_prospect_empty_name(manager):
    """create_prospect with empty name should raise ValueError."""
    with pytest.raises(ValueError):
        manager.create_prospect("")


def test_create_prospect_special_chars_only(manager):
    """create_prospect with only special chars should raise ValueError."""
    with pytest.raises(ValueError):
        manager.create_prospect("@#$%^&*()")


# --- HIGH FIX #6: update_manifest allows overwriting id field ---


def test_update_manifest_rejects_id_overwrite(manager):
    """update_manifest should not allow overwriting the id field."""
    manager.create_prospect("Acme Corp")
    with pytest.raises(ValueError):
        manager.update_manifest("acme-corp", {"id": "evil-slug"})


# --- HIGH FIX #7: Write-before-validate in update_manifest ---


def test_update_manifest_invalid_data_does_not_corrupt(manager):
    """Invalid data should not corrupt the existing manifest on disk."""
    manager.create_prospect("Acme Corp")
    original = manager.get_prospect("acme-corp")
    with pytest.raises((ValueError, KeyError, TypeError)):
        manager.update_manifest("acme-corp", {"company_name": None, "id": None})
    # The original manifest should still be intact
    restored = manager.get_prospect("acme-corp")
    assert restored.company_name == original.company_name
    assert restored.id == original.id


# --- HIGH FIX #8: list_prospects crashes on one corrupt manifest ---


def test_list_prospects_one_corrupt_manifest(manager):
    """list_prospects should skip corrupt manifests instead of crashing."""
    manager.create_prospect("Alpha Inc")
    manager.create_prospect("Beta Corp")
    # Corrupt Beta Corp's manifest
    beta_manifest = os.path.join(manager.prospects_dir, "beta-corp", "manifest.json")
    with open(beta_manifest, "w") as f:
        f.write("{corrupt json!!!")
    prospects = manager.list_prospects()
    assert len(prospects) == 1
    assert prospects[0].company_name == "Alpha Inc"


# --- HIGH FIX #9: load_user_prefs corrupt JSON ---


def test_load_user_prefs_corrupt_json(tmp_path):
    """load_user_prefs should return defaults on corrupt JSON."""
    from sales_agent.config import Config

    config = Config(data_dir=str(tmp_path))
    config_dir = tmp_path / "config"
    config_dir.mkdir(exist_ok=True)
    prefs_file = config_dir / "user_prefs.json"
    prefs_file.write_text("{broken json!", encoding="utf-8")
    result = config.load_user_prefs()
    assert result == {}


# --- H4: list_prospects should NOT swallow PermissionError/OSError ---


def test_list_prospects_permission_error_propagates(manager):
    """list_prospects should not swallow PermissionError."""
    manager.create_prospect("Acme Corp")
    manifest_path = os.path.join(manager.prospects_dir, "acme-corp", "manifest.json")
    # Remove read permission to trigger PermissionError
    os.chmod(manifest_path, 0o000)
    try:
        with pytest.raises(PermissionError):
            manager.list_prospects()
    finally:
        # Restore permissions for cleanup
        os.chmod(manifest_path, 0o644)
