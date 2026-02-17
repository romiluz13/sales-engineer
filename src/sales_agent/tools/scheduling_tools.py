"""Scheduling and follow-up management tools.

Plain Python functions that can be wrapped as MCP server tools later.
Manages follow-up scheduling, rescheduling, completion, and trigger conditions.
"""

from __future__ import annotations

import os

from sales_agent.utils.file_io import read_json, write_json
from sales_agent.utils.paths import prospect_dir as _prospect_dir
from sales_agent.utils.timestamps import now_iso


VALID_FOLLOWUP_TYPES = [
    "post_meeting",
    "proposal_check",
    "value_add",
    "re_engagement",
    "trigger_based",
]

VALID_TRIGGER_TYPES = [
    "company_news",
    "job_change",
    "content_engagement",
    "competitor_news",
    "time_based",
    "risk_based",
]

VALID_CHANNELS = [
    "email",
    "phone",
    "linkedin",
    "sms",
]


def _load_scheduled(prospect_path: str) -> dict:
    """Load the scheduled follow-ups file, returning default structure if missing."""
    path = os.path.join(prospect_path, "follow_ups", "scheduled.json")
    data = read_json(path)
    if data is None:
        return {"follow_ups": []}
    return data


def _save_scheduled(prospect_path: str, data: dict) -> None:
    """Persist the scheduled follow-ups file."""
    path = os.path.join(prospect_path, "follow_ups", "scheduled.json")
    write_json(path, data)


def schedule_followup(
    prospect_id: str,
    persona_id: str,
    due_date: str,
    followup_type: str,
    channel: str,
    context: str,
    *,
    data_dir: str = "data",
) -> dict:
    """Schedule a new follow-up for a prospect.

    Args:
        prospect_id: The prospect slug.
        persona_id: Target persona ID.
        due_date: Due date in ISO format (YYYY-MM-DD or full ISO).
        followup_type: Type of follow-up.
        channel: Communication channel (email, linkedin, phone).
        context: Description of what the follow-up is about.
        data_dir: Root data directory.

    Returns:
        The created follow-up dict.

    Raises:
        ValueError: If followup_type is invalid or prospect_id is invalid.
    """
    if followup_type not in VALID_FOLLOWUP_TYPES:
        raise ValueError(
            f"Invalid follow-up type: {followup_type!r}. "
            f"Valid types: {VALID_FOLLOWUP_TYPES}"
        )
    if channel not in VALID_CHANNELS:
        raise ValueError(
            f"Invalid channel: {channel!r}. " f"Valid channels: {VALID_CHANNELS}"
        )

    prospect_path = _prospect_dir(prospect_id, data_dir)
    scheduled = _load_scheduled(prospect_path)
    followups = scheduled["follow_ups"]

    # Generate unique ID
    existing_ids = {fu.get("id", "") for fu in followups}
    counter = len(followups) + 1
    fu_id = f"fu-{counter:03d}"
    while fu_id in existing_ids:
        counter += 1
        fu_id = f"fu-{counter:03d}"

    followup = {
        "id": fu_id,
        "prospect_id": prospect_id,
        "persona_id": persona_id,
        "due_date": due_date,
        "type": followup_type,
        "channel": channel,
        "priority": "medium",
        "context": context,
        "suggested_content": None,
        "template_ref": None,
        "status": "pending",
        "created_by": "system",
        "created_at": now_iso(),
        "trigger_ref": None,
    }

    followups.append(followup)
    _save_scheduled(prospect_path, scheduled)

    return followup


def reschedule_followup(
    prospect_id: str,
    followup_id: str,
    new_date: str,
    *,
    data_dir: str = "data",
) -> dict:
    """Reschedule an existing follow-up.

    Args:
        prospect_id: The prospect slug.
        followup_id: ID of the follow-up to reschedule.
        new_date: New due date.
        data_dir: Root data directory.

    Returns:
        The updated follow-up dict.

    Raises:
        FileNotFoundError: If the follow-up is not found.
    """
    prospect_path = _prospect_dir(prospect_id, data_dir)
    scheduled = _load_scheduled(prospect_path)

    for fu in scheduled["follow_ups"]:
        if fu["id"] == followup_id:
            fu["due_date"] = new_date
            fu["status"] = "rescheduled"
            _save_scheduled(prospect_path, scheduled)
            return fu

    raise FileNotFoundError(
        f"Follow-up '{followup_id}' not found for prospect '{prospect_id}'"
    )


def complete_followup(
    prospect_id: str,
    followup_id: str,
    outcome: str,
    *,
    data_dir: str = "data",
) -> dict:
    """Mark a follow-up as completed and record the outcome.

    Args:
        prospect_id: The prospect slug.
        followup_id: ID of the follow-up to complete.
        outcome: Description of the outcome.
        data_dir: Root data directory.

    Returns:
        The updated follow-up dict.

    Raises:
        FileNotFoundError: If the follow-up is not found.
        ValueError: If the follow-up is already completed.
    """
    prospect_path = _prospect_dir(prospect_id, data_dir)
    scheduled = _load_scheduled(prospect_path)

    for fu in scheduled["follow_ups"]:
        if fu["id"] == followup_id:
            if fu["status"] == "completed":
                raise ValueError(f"Follow-up '{followup_id}' is already completed")

            fu["status"] = "completed"
            fu["outcome"] = outcome
            fu["completed_at"] = now_iso()

            # Write audit record first -- losing the scheduled update is
            # less harmful than losing the completed archive entry.
            completed_path = os.path.join(prospect_path, "follow_ups", "completed.json")
            completed = read_json(completed_path) or {"completed": []}
            completed["completed"].append(fu)
            write_json(completed_path, completed)

            _save_scheduled(prospect_path, scheduled)

            return fu

    raise FileNotFoundError(
        f"Follow-up '{followup_id}' not found for prospect '{prospect_id}'"
    )


def get_pending_followups(
    prospect_id: str,
    *,
    data_dir: str = "data",
) -> list[dict]:
    """Return pending follow-ups sorted by due date.

    Args:
        prospect_id: The prospect slug.
        data_dir: Root data directory.

    Returns:
        List of pending follow-up dicts, sorted by due_date ascending.
    """
    prospect_path = _prospect_dir(prospect_id, data_dir)
    scheduled = _load_scheduled(prospect_path)

    pending = [
        fu
        for fu in scheduled["follow_ups"]
        if fu.get("status") in ("pending", "rescheduled")
    ]

    pending.sort(key=lambda fu: fu.get("due_date", ""))

    return pending


def create_trigger(
    prospect_id: str,
    trigger_type: str,
    condition: str,
    action: str,
    channel: str,
    *,
    data_dir: str = "data",
) -> dict:
    """Create a trigger condition for automated follow-up.

    Args:
        prospect_id: The prospect slug.
        trigger_type: Type of trigger.
        condition: Condition description.
        action: Action to take when triggered.
        channel: Channel for the action.
        data_dir: Root data directory.

    Returns:
        The created trigger dict.

    Raises:
        ValueError: If trigger_type is invalid.
    """
    if trigger_type not in VALID_TRIGGER_TYPES:
        raise ValueError(
            f"Invalid trigger type: {trigger_type!r}. "
            f"Valid types: {VALID_TRIGGER_TYPES}"
        )

    prospect_path = _prospect_dir(prospect_id, data_dir)
    triggers_path = os.path.join(prospect_path, "follow_ups", "triggers.json")
    triggers_data = read_json(triggers_path) or {"triggers": []}
    triggers = triggers_data["triggers"]

    # Generate unique ID
    existing_ids = {t.get("id", "") for t in triggers}
    counter = len(triggers) + 1
    trig_id = f"trig-{counter:03d}"
    while trig_id in existing_ids:
        counter += 1
        trig_id = f"trig-{counter:03d}"

    trigger = {
        "id": trig_id,
        "prospect_id": prospect_id,
        "type": trigger_type,
        "condition": condition,
        "action": action,
        "channel": channel,
        "active": True,
        "last_checked": now_iso(),
        "fired_count": 0,
    }

    triggers.append(trigger)
    write_json(triggers_path, triggers_data)

    return trigger


def check_triggers(
    prospect_id: str,
    *,
    data_dir: str = "data",
) -> list[dict]:
    """Evaluate triggers against current prospect data.

    Checks time-based and risk-based triggers. Returns list of fired triggers.

    Args:
        prospect_id: The prospect slug.
        data_dir: Root data directory.

    Returns:
        List of trigger dicts that fired.
    """
    prospect_path = _prospect_dir(prospect_id, data_dir)
    triggers_path = os.path.join(prospect_path, "follow_ups", "triggers.json")
    triggers_data = read_json(triggers_path) or {"triggers": []}

    fired = []
    ts = now_iso()

    # Hoist file reads above the loop so each file is read at most once
    risk_path = os.path.join(prospect_path, "pipeline", "risk_signals.json")
    risks = read_json(risk_path)
    activity_path = os.path.join(prospect_path, "outreach", "activity_log.json")
    activity = read_json(activity_path)

    for trigger in triggers_data["triggers"]:
        if not trigger.get("active", False):
            continue

        trigger["last_checked"] = ts

        # Risk-based triggers: check if risk signals exist
        if trigger["type"] == "risk_based":
            if risks and risks.get("signals"):
                trigger["fired_count"] = trigger.get("fired_count", 0) + 1
                fired.append(trigger)

        # Time-based triggers: check if no recent activity
        elif trigger["type"] == "time_based":
            if activity is None or not activity.get("activities"):
                trigger["fired_count"] = trigger.get("fired_count", 0) + 1
                fired.append(trigger)

    write_json(triggers_path, triggers_data)

    return fired
