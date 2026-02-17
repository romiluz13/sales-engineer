"""Shared test fixtures."""

import pytest


@pytest.fixture
def tmp_data_dir(tmp_path):
    """Provide a temporary data directory for tests."""
    prospects_dir = tmp_path / "prospects"
    prospects_dir.mkdir()
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    return tmp_path


# --- Sample data fixtures ---


@pytest.fixture
def sample_company():
    """Sample company research data."""
    return {
        "name": "Acme Corp",
        "industry": "SaaS",
        "size": "500-1000",
        "website": "https://acme.com",
    }


@pytest.fixture
def sample_stakeholders():
    """Sample stakeholders research data."""
    return [
        {"id": "sth-001", "name": "Jane Smith", "title": "VP Engineering"},
        {"id": "sth-002", "name": "Bob Jones", "title": "CTO"},
    ]


@pytest.fixture
def sample_pain_points():
    """Sample pain points research data."""
    return [
        {"id": "pp-001", "category": "tech", "description": "Legacy stack"},
        {"id": "pp-002", "category": "business", "description": "Slow growth"},
    ]


@pytest.fixture
def sample_personas():
    """Sample personas data."""
    return [
        {
            "id": "persona-001",
            "name": "Jane Smith",
            "title": "VP of Engineering",
            "buying_role": "champion",
            "influence_level": "high",
            "pain_points": ["pp-001", "pp-002"],
            "engagement_priority": 1,
        },
        {
            "id": "persona-002",
            "name": "Bob Jones",
            "title": "CTO",
            "buying_role": "economic_buyer",
            "influence_level": "high",
            "pain_points": ["pp-001"],
            "engagement_priority": 2,
        },
    ]
