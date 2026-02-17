"""Knowledge graph cross-reference tools.

Plain Python functions that can be wrapped as MCP server tools later.
Uses the existing file_io utilities and prospect models.
"""

from __future__ import annotations

import os

from sales_agent.utils.file_io import read_json, write_json
from sales_agent.utils.paths import prospect_dir as _prospect_dir
from sales_agent.utils.timestamps import now_iso


# Stage prerequisites: what files must exist before a stage can start
STAGE_PREREQUISITES: dict[str, dict[str, str]] = {
    "research": {},
    "personas": {
        "research/company.json": "Company research",
        "research/stakeholders.json": "Stakeholder research",
        "research/pain_points.json": "Pain point research",
    },
    "messaging": {
        "personas/personas.json": "Buyer personas",
        "personas/meddpicc.json": "MEDDPICC qualification",
    },
    "outreach": {
        "messaging/email_templates.json": "Email templates",
        "messaging/value_props.json": "Value propositions",
    },
    "pipeline": {
        "outreach/cadence.json": "Outreach cadence",
    },
    "follow_ups": {
        "pipeline/deal.json": "Deal record",
    },
}


def _load_manifest(prospect_id: str, data_dir: str) -> tuple[str, dict]:
    """Load manifest.json for a prospect. Raises FileNotFoundError if missing."""
    prospect_path = _prospect_dir(prospect_id, data_dir)
    manifest_path = os.path.join(prospect_path, "manifest.json")
    manifest = read_json(manifest_path)
    if manifest is None:
        raise FileNotFoundError(f"Prospect '{prospect_id}' not found")
    return manifest_path, manifest


def add_cross_reference(
    prospect_id: str,
    from_file: str,
    from_id: str,
    to_file: str,
    to_id: str,
    relationship: str,
    *,
    data_dir: str = "data",
    created_by: str = "system",
) -> dict:
    """Add a cross-reference link between two data items in the knowledge graph.

    Args:
        prospect_id: The prospect slug.
        from_file: Source file path relative to prospect folder.
        from_id: ID of the source item within from_file.
        to_file: Target file path relative to prospect folder.
        to_id: ID of the target item within to_file.
        relationship: Type of relationship (informs, triggers, validates, etc.).
        data_dir: Root data directory.
        created_by: Agent or user that created this reference.

    Returns:
        Dict representation of the created cross-reference.

    Raises:
        FileNotFoundError: If the prospect does not exist.
    """
    manifest_path, manifest = _load_manifest(prospect_id, data_dir)

    kg = manifest.setdefault("knowledge_graph", {})
    xrefs = kg.setdefault("cross_references", [])

    # Generate a unique xref ID
    existing_ids = {xr.get("id", "") for xr in xrefs}
    counter = len(xrefs) + 1
    xref_id = f"xref-{counter:03d}"
    while xref_id in existing_ids:
        counter += 1
        xref_id = f"xref-{counter:03d}"

    xref = {
        "id": xref_id,
        "from_file": from_file,
        "from_id": from_id,
        "to_file": to_file,
        "to_id": to_id,
        "relationship": relationship,
        "created_at": now_iso(),
        "created_by": created_by,
    }

    xrefs.append(xref)
    kg["last_activity"] = now_iso()
    manifest["updated_at"] = now_iso()
    write_json(manifest_path, manifest)

    return xref


def get_linked_data(
    prospect_id: str,
    file: str,
    item_id: str,
    direction: str = "both",
    *,
    data_dir: str = "data",
) -> list[dict]:
    """Traverse cross-references to find data linked to a specific item.

    Args:
        prospect_id: The prospect slug.
        file: File path relative to prospect folder.
        item_id: ID of the item to find links for.
        direction: "incoming", "outgoing", or "both".
        data_dir: Root data directory.

    Returns:
        List of matching cross-reference dicts.

    Raises:
        FileNotFoundError: If the prospect does not exist.
    """
    valid_directions = ("incoming", "outgoing", "both")
    if direction not in valid_directions:
        raise ValueError(
            f"Invalid direction: {direction!r}. Must be one of {valid_directions}"
        )

    _, manifest = _load_manifest(prospect_id, data_dir)

    kg = manifest.get("knowledge_graph", {})
    xrefs = kg.get("cross_references", [])

    results = []
    for xr in xrefs:
        if direction in ("outgoing", "both"):
            if xr.get("from_file") == file and xr.get("from_id") == item_id:
                results.append(xr)
                continue
        if direction in ("incoming", "both"):
            if xr.get("to_file") == file and xr.get("to_id") == item_id:
                results.append(xr)

    return results


def get_stage_readiness(
    prospect_id: str,
    target_stage: str,
    *,
    data_dir: str = "data",
) -> dict:
    """Check if all prerequisites for a workflow stage are met.

    Args:
        prospect_id: The prospect slug.
        target_stage: The stage to check readiness for.
        data_dir: Root data directory.

    Returns:
        Dict with target_stage, ready (bool), prerequisites (dict of file->bool),
        and missing (list of missing file descriptions).

    Raises:
        FileNotFoundError: If the prospect does not exist.
    """
    prospect_path = _prospect_dir(prospect_id, data_dir)
    manifest_path = os.path.join(prospect_path, "manifest.json")
    manifest = read_json(manifest_path)
    if manifest is None:
        raise FileNotFoundError(f"Prospect '{prospect_id}' not found")

    if target_stage not in STAGE_PREREQUISITES:
        raise ValueError(
            f"Unknown stage: {target_stage!r}. "
            f"Valid stages: {', '.join(STAGE_PREREQUISITES)}"
        )
    prereqs = STAGE_PREREQUISITES[target_stage]
    prerequisites = {}
    missing = []

    for file_path, description in prereqs.items():
        full_path = os.path.join(prospect_path, file_path)
        exists = os.path.isfile(full_path)
        prerequisites[file_path] = exists
        if not exists:
            missing.append(description)

    return {
        "target_stage": target_stage,
        "ready": len(missing) == 0,
        "prerequisites": prerequisites,
        "missing": missing,
    }
