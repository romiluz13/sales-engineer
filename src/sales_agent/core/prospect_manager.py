"""Prospect folder and manifest management."""

from __future__ import annotations

import json
import logging
import os
from typing import Optional

from sales_agent.models.prospect import ProspectManifest
from sales_agent.utils.file_io import read_json, write_json, ensure_dir
from sales_agent.utils.slug import company_to_slug
from sales_agent.utils.timestamps import now_iso

logger = logging.getLogger(__name__)

# Subdirectories created for every prospect
PROSPECT_SUBDIRS = [
    "research",
    "personas",
    "messaging",
    "outreach",
    "pipeline",
    "follow_ups",
    "notes",
    "notes/meeting_notes",
]


class ProspectManager:
    """Creates, lists, loads, and updates prospect folders and manifests."""

    def __init__(self, data_dir: str) -> None:
        self.data_dir = data_dir
        self.prospects_dir = os.path.join(data_dir, "prospects")
        ensure_dir(self.prospects_dir)

    def _validate_slug(self, slug: str) -> None:
        """Validate that a slug contains no path traversal characters."""
        if ".." in slug or "/" in slug or "\\" in slug:
            raise ValueError(f"Invalid slug (path traversal detected): {slug!r}")
        resolved = os.path.realpath(os.path.join(self.prospects_dir, slug))
        if not resolved.startswith(os.path.realpath(self.prospects_dir) + os.sep):
            raise ValueError(f"Invalid slug (escapes prospects directory): {slug!r}")

    def create_prospect(
        self,
        company_name: str,
        website: Optional[str] = None,
        priority: str = "medium",
    ) -> ProspectManifest:
        """Create a new prospect folder with manifest.json.

        Raises FileExistsError if the prospect already exists.
        """
        slug = company_to_slug(company_name)
        prospect_dir = os.path.join(self.prospects_dir, slug)

        if os.path.exists(prospect_dir):
            raise FileExistsError(f"Prospect '{slug}' already exists at {prospect_dir}")

        # Create folder structure
        for subdir in PROSPECT_SUBDIRS:
            ensure_dir(os.path.join(prospect_dir, subdir))

        # Create manifest
        manifest = ProspectManifest(
            id=slug,
            company_name=company_name,
            website=website,
            priority=priority,
        )

        manifest_path = os.path.join(prospect_dir, "manifest.json")
        write_json(manifest_path, manifest.to_dict())

        return manifest

    def list_prospects(
        self,
        stage: Optional[str] = None,
        priority: Optional[str] = None,
    ) -> list[ProspectManifest]:
        """List all prospects, optionally filtered by stage and/or priority."""
        results = []
        if not os.path.isdir(self.prospects_dir):
            return results

        for entry in sorted(os.listdir(self.prospects_dir)):
            manifest_path = os.path.join(self.prospects_dir, entry, "manifest.json")
            try:
                data = read_json(manifest_path)
                if data is None:
                    continue
                manifest = ProspectManifest.from_dict(data)
            except (json.JSONDecodeError, ValueError, KeyError):
                logger.warning("Skipping corrupt manifest: %s", manifest_path)
                continue
            if stage and manifest.current_stage != stage:
                continue
            if priority and manifest.priority != priority:
                continue
            results.append(manifest)
        return results

    def get_prospect(self, slug: str) -> Optional[ProspectManifest]:
        """Load a prospect manifest by slug. Returns None if not found."""
        self._validate_slug(slug)
        manifest_path = os.path.join(self.prospects_dir, slug, "manifest.json")
        data = read_json(manifest_path)
        if data is None:
            return None
        return ProspectManifest.from_dict(data)

    def update_manifest(self, slug: str, updates: dict) -> ProspectManifest:
        """Update specific fields in a prospect's manifest.json.

        Raises FileNotFoundError if the prospect does not exist.
        Raises ValueError if updates attempt to change the id field.
        """
        self._validate_slug(slug)

        if "id" in updates:
            raise ValueError("Cannot overwrite the 'id' field in manifest updates")

        manifest_path = os.path.join(self.prospects_dir, slug, "manifest.json")
        data = read_json(manifest_path)
        if data is None:
            raise FileNotFoundError(f"Prospect '{slug}' not found")

        updated_data = {**data, **updates}
        updated_data["updated_at"] = now_iso()

        # Validate before writing to disk
        manifest = ProspectManifest.from_dict(updated_data)
        write_json(manifest_path, updated_data)

        return manifest
