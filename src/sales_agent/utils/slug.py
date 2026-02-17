"""Company name to URL-safe slug conversion."""

import re
import unicodedata


def company_to_slug(name: str) -> str:
    """Convert a company name to a lowercase, hyphen-separated slug.

    Removes special characters, collapses whitespace, strips leading/trailing hyphens.
    Raises ValueError if the result would be an empty slug.
    """
    # Normalize unicode to ASCII equivalents where possible
    normalized = (
        unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    )
    # Lowercase
    slug = normalized.lower()
    # Replace non-alphanumeric (except spaces) with nothing
    slug = re.sub(r"[^a-z0-9\s]", "", slug)
    # Collapse whitespace to single hyphens
    slug = re.sub(r"\s+", "-", slug.strip())
    # Remove leading/trailing hyphens
    slug = slug.strip("-")
    if not slug:
        raise ValueError(f"Company name produces an empty slug: {name!r}")
    return slug
