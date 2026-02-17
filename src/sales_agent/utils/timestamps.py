"""Timestamp utilities for consistent ISO 8601 UTC formatting."""

from datetime import datetime, timezone


def now_iso() -> str:
    """Return current UTC time as ISO 8601 string."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(iso_str: str) -> datetime:
    """Parse an ISO 8601 UTC string to datetime."""
    cleaned = iso_str.replace("Z", "+00:00")
    return datetime.fromisoformat(cleaned)


def format_date(dt: datetime) -> str:
    """Format datetime as YYYY-MM-DD."""
    return dt.strftime("%Y-%m-%d")
