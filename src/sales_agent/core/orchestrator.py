"""Orchestrator for routing user commands to specialist agents.

Takes user commands, determines which agent to invoke, loads prospect
context, and manages workflow progression. Designed to work with or
without the SDK -- falls back to returning structured suggestions when
no live session is available.
"""

from __future__ import annotations

import os
from typing import Optional

from sales_agent.config import Config
from sales_agent.core.prospect_manager import ProspectManager
from sales_agent.tools.knowledge_graph_tools import get_stage_readiness
from sales_agent.utils.file_io import read_json
from sales_agent.utils.slug import company_to_slug


# Maps user intent keywords to agent names and workflow stages
COMMAND_ROUTES: dict[str, dict[str, str]] = {
    "research": {"agent": "researcher", "stage": "research"},
    "personas": {"agent": "persona_builder", "stage": "personas"},
    "messaging": {"agent": "message_crafter", "stage": "messaging"},
    "outreach": {"agent": "outreach_planner", "stage": "outreach"},
    "pipeline": {"agent": "pipeline_manager", "stage": "pipeline"},
    "follow-ups": {"agent": "followup_coordinator", "stage": "follow_ups"},
    "follow_ups": {"agent": "followup_coordinator", "stage": "follow_ups"},
    "followups": {"agent": "followup_coordinator", "stage": "follow_ups"},
}

# Workflow stage order
STAGE_ORDER = [
    "research",
    "personas",
    "messaging",
    "outreach",
    "pipeline",
    "follow_ups",
]


class Orchestrator:
    """Routes user commands to the appropriate agent and manages workflow."""

    def __init__(
        self,
        config: Optional[Config] = None,
        prospect_manager: Optional[ProspectManager] = None,
    ) -> None:
        self.config = config or Config()
        self.manager = prospect_manager or ProspectManager(self.config.data_dir)

    def resolve_prospect(self, company_name: str) -> Optional[str]:
        """Resolve a company name to a prospect slug. Returns None if not found."""
        slug = company_to_slug(company_name)
        manifest = self.manager.get_prospect(slug)
        return slug if manifest is not None else None

    def route_command(self, command: str) -> Optional[dict]:
        """Determine which agent should handle a command.

        Args:
            command: The command keyword (e.g. "research", "personas").

        Returns:
            Route dict with agent name and stage, or None if unrecognised.
        """
        key = command.lower().strip()
        return COMMAND_ROUTES.get(key)

    def load_prospect_context(self, prospect_id: str) -> dict:
        """Load full context for a prospect to pass to a subagent.

        Returns a dict with manifest data, existing files, user prefs,
        and product context.
        """
        prospect_path = os.path.join(self.config.prospects_dir, prospect_id)
        manifest_path = os.path.join(prospect_path, "manifest.json")
        manifest = read_json(manifest_path) or {}

        # Discover which data files already exist
        existing_files = []
        for root, _dirs, files in os.walk(prospect_path):
            for f in files:
                rel = os.path.relpath(os.path.join(root, f), prospect_path)
                existing_files.append(rel)

        user_prefs = self.config.load_user_prefs()
        product_context = self.config.load_product_context()

        return {
            "prospect_id": prospect_id,
            "prospect_path": prospect_path,
            "manifest": manifest,
            "existing_files": sorted(existing_files),
            "user_prefs": user_prefs,
            "product_context": product_context,
        }

    def check_stage_readiness(self, prospect_id: str, target_stage: str) -> dict:
        """Check if a prospect is ready for a given workflow stage.

        Returns the readiness dict from knowledge_graph_tools.
        """
        return get_stage_readiness(
            prospect_id, target_stage, data_dir=self.config.data_dir
        )

    def update_after_stage(self, prospect_id: str, completed_stage: str) -> None:
        """Update the manifest after a stage completes successfully."""
        manifest = self.manager.get_prospect(prospect_id)
        if manifest is None:
            raise ValueError(f"Prospect not found: {prospect_id}")

        updates: dict = {}

        # Add to stages_completed if not already there
        if completed_stage not in manifest.stages_completed:
            updates["stages_completed"] = manifest.stages_completed + [completed_stage]

        # Update readiness flags in knowledge graph
        kg = manifest.knowledge_graph.to_dict()
        readiness_key = f"{completed_stage}_ready"
        active_key = f"{completed_stage}_active"
        if readiness_key in kg:
            kg[readiness_key] = True
        if active_key in kg:
            kg[active_key] = True
        updates["knowledge_graph"] = kg

        # Advance current_stage to the next logical stage
        next_stage = self.suggest_next_stage(
            manifest.stages_completed + [completed_stage]
        )
        if next_stage:
            updates["current_stage"] = next_stage

        self.manager.update_manifest(prospect_id, updates)

    def suggest_next_stage(self, completed_stages: list[str]) -> Optional[str]:
        """Suggest the next workflow stage based on what has been completed."""
        for stage in STAGE_ORDER:
            if stage not in completed_stages:
                return stage
        return None

    def suggest_next_steps(self, prospect_id: str) -> list[str]:
        """Suggest actionable next steps for a prospect."""
        manifest = self.manager.get_prospect(prospect_id)
        if manifest is None:
            return ["Create this prospect first."]

        suggestions = []
        next_stage = self.suggest_next_stage(manifest.stages_completed)

        if next_stage:
            readiness = self.check_stage_readiness(prospect_id, next_stage)
            if readiness["ready"]:
                suggestions.append(f"Ready to run '{next_stage}' stage.")
            else:
                for missing in readiness["missing"]:
                    suggestions.append(f"Missing prerequisite: {missing}")
        else:
            suggestions.append("All stages complete. Review pipeline and follow-ups.")

        return suggestions
