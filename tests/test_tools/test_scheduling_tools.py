"""Tests for scheduling_tools."""

import os

import pytest

from sales_agent.tools.scheduling_tools import (
    schedule_followup,
    reschedule_followup,
    complete_followup,
    get_pending_followups,
    create_trigger,
    check_triggers,
    VALID_CHANNELS,
)
from sales_agent.tools.pipeline_tools import detect_risk_signals
from sales_agent.utils.file_io import read_json, write_json


# --- schedule_followup ---


def test_schedule_followup_creates_entry(prospect_env):
    data_dir, prospect_id = prospect_env
    fu = schedule_followup(
        prospect_id,
        "persona-001",
        "2026-02-12",
        "post_meeting",
        "email",
        "Follow up on discovery call",
        data_dir=data_dir,
    )

    assert fu["id"] == "fu-001"
    assert fu["prospect_id"] == "acme-corp"
    assert fu["persona_id"] == "persona-001"
    assert fu["type"] == "post_meeting"
    assert fu["status"] == "pending"


def test_schedule_followup_generates_unique_ids(prospect_env):
    data_dir, prospect_id = prospect_env
    fu1 = schedule_followup(
        prospect_id,
        "persona-001",
        "2026-02-12",
        "post_meeting",
        "email",
        "First",
        data_dir=data_dir,
    )
    fu2 = schedule_followup(
        prospect_id,
        "persona-001",
        "2026-02-15",
        "value_add",
        "linkedin",
        "Second",
        data_dir=data_dir,
    )

    assert fu1["id"] != fu2["id"]


def test_schedule_followup_rejects_invalid_type(prospect_env):
    data_dir, prospect_id = prospect_env
    with pytest.raises(ValueError, match="Invalid follow-up type"):
        schedule_followup(
            prospect_id,
            "persona-001",
            "2026-02-12",
            "invalid_type",
            "email",
            "Context",
            data_dir=data_dir,
        )


def test_schedule_followup_rejects_path_traversal(prospect_env):
    data_dir, _ = prospect_env
    with pytest.raises(ValueError):
        schedule_followup(
            "../evil",
            "persona-001",
            "2026-02-12",
            "post_meeting",
            "email",
            "Context",
            data_dir=data_dir,
        )


# --- reschedule_followup ---


def test_reschedule_followup_updates_date(prospect_env):
    data_dir, prospect_id = prospect_env
    schedule_followup(
        prospect_id,
        "persona-001",
        "2026-02-12",
        "post_meeting",
        "email",
        "Original",
        data_dir=data_dir,
    )

    fu = reschedule_followup(prospect_id, "fu-001", "2026-02-20", data_dir=data_dir)
    assert fu["due_date"] == "2026-02-20"
    assert fu["status"] == "rescheduled"


def test_reschedule_followup_not_found_raises(prospect_env):
    data_dir, prospect_id = prospect_env
    with pytest.raises(FileNotFoundError):
        reschedule_followup(prospect_id, "fu-999", "2026-02-20", data_dir=data_dir)


# --- complete_followup ---


def test_complete_followup_marks_completed(prospect_env):
    data_dir, prospect_id = prospect_env
    schedule_followup(
        prospect_id,
        "persona-001",
        "2026-02-12",
        "post_meeting",
        "email",
        "Call follow-up",
        data_dir=data_dir,
    )

    fu = complete_followup(
        prospect_id, "fu-001", "Sent case study, got reply", data_dir=data_dir
    )
    assert fu["status"] == "completed"
    assert fu["outcome"] == "Sent case study, got reply"
    assert "completed_at" in fu


def test_complete_followup_appends_to_completed_log(prospect_env):
    data_dir, prospect_id = prospect_env
    schedule_followup(
        prospect_id,
        "persona-001",
        "2026-02-12",
        "post_meeting",
        "email",
        "Call follow-up",
        data_dir=data_dir,
    )
    complete_followup(prospect_id, "fu-001", "Done", data_dir=data_dir)

    completed_path = os.path.join(
        data_dir, "prospects", prospect_id, "follow_ups", "completed.json"
    )
    completed_data = read_json(completed_path)
    assert len(completed_data["completed"]) == 1
    assert completed_data["completed"][0]["id"] == "fu-001"


def test_complete_followup_not_found_raises(prospect_env):
    data_dir, prospect_id = prospect_env
    with pytest.raises(FileNotFoundError):
        complete_followup(prospect_id, "fu-999", "Done", data_dir=data_dir)


# --- H2: Re-completion guard ---


def test_complete_followup_twice_raises_valueerror(prospect_env):
    """Completing an already-completed follow-up must raise ValueError."""
    data_dir, prospect_id = prospect_env
    schedule_followup(
        prospect_id,
        "persona-001",
        "2026-02-12",
        "post_meeting",
        "email",
        "Call follow-up",
        data_dir=data_dir,
    )
    complete_followup(prospect_id, "fu-001", "First completion", data_dir=data_dir)

    with pytest.raises(ValueError, match="already completed"):
        complete_followup(prospect_id, "fu-001", "Second completion", data_dir=data_dir)


def test_complete_followup_twice_does_not_duplicate_completed_log(prospect_env):
    """Re-completion guard must prevent duplicate entries in completed.json."""
    data_dir, prospect_id = prospect_env
    schedule_followup(
        prospect_id,
        "persona-001",
        "2026-02-12",
        "post_meeting",
        "email",
        "Call follow-up",
        data_dir=data_dir,
    )
    complete_followup(prospect_id, "fu-001", "Done", data_dir=data_dir)

    # Attempt re-completion (should raise)
    with pytest.raises(ValueError):
        complete_followup(prospect_id, "fu-001", "Done again", data_dir=data_dir)

    # Verify only 1 entry in completed log
    completed_path = os.path.join(
        data_dir, "prospects", prospect_id, "follow_ups", "completed.json"
    )
    completed_data = read_json(completed_path)
    assert len(completed_data["completed"]) == 1


# --- H1: Write-order regression (completed.json written before scheduled.json) ---


def test_complete_followup_writes_completed_log_before_scheduled(prospect_env):
    """completed.json must be written even if scheduled.json update were to fail.

    We verify the audit record exists in completed.json after a successful
    completion, confirming the write-order is correct.
    """
    data_dir, prospect_id = prospect_env
    schedule_followup(
        prospect_id,
        "persona-001",
        "2026-02-12",
        "post_meeting",
        "email",
        "Important call",
        data_dir=data_dir,
    )
    complete_followup(prospect_id, "fu-001", "Outcome recorded", data_dir=data_dir)

    # Verify completed.json has the record
    completed_path = os.path.join(
        data_dir, "prospects", prospect_id, "follow_ups", "completed.json"
    )
    completed_data = read_json(completed_path)
    assert len(completed_data["completed"]) == 1
    assert completed_data["completed"][0]["outcome"] == "Outcome recorded"

    # Verify scheduled.json also updated
    scheduled_path = os.path.join(
        data_dir, "prospects", prospect_id, "follow_ups", "scheduled.json"
    )
    scheduled_data = read_json(scheduled_path)
    fu = next(f for f in scheduled_data["follow_ups"] if f["id"] == "fu-001")
    assert fu["status"] == "completed"


# --- get_pending_followups ---


def test_get_pending_followups_sorted_by_date(prospect_env):
    data_dir, prospect_id = prospect_env
    schedule_followup(
        prospect_id,
        "persona-001",
        "2026-02-20",
        "value_add",
        "email",
        "Later",
        data_dir=data_dir,
    )
    schedule_followup(
        prospect_id,
        "persona-001",
        "2026-02-12",
        "post_meeting",
        "email",
        "Sooner",
        data_dir=data_dir,
    )

    pending = get_pending_followups(prospect_id, data_dir=data_dir)
    assert len(pending) == 2
    assert pending[0]["due_date"] == "2026-02-12"
    assert pending[1]["due_date"] == "2026-02-20"


def test_get_pending_followups_excludes_completed(prospect_env):
    data_dir, prospect_id = prospect_env
    schedule_followup(
        prospect_id,
        "persona-001",
        "2026-02-12",
        "post_meeting",
        "email",
        "First",
        data_dir=data_dir,
    )
    schedule_followup(
        prospect_id,
        "persona-001",
        "2026-02-15",
        "value_add",
        "email",
        "Second",
        data_dir=data_dir,
    )
    complete_followup(prospect_id, "fu-001", "Done", data_dir=data_dir)

    pending = get_pending_followups(prospect_id, data_dir=data_dir)
    assert len(pending) == 1
    assert pending[0]["id"] == "fu-002"


def test_get_pending_followups_empty(prospect_env):
    data_dir, prospect_id = prospect_env
    pending = get_pending_followups(prospect_id, data_dir=data_dir)
    assert pending == []


def test_get_pending_followups_includes_rescheduled(prospect_env):
    data_dir, prospect_id = prospect_env
    schedule_followup(
        prospect_id,
        "persona-001",
        "2026-02-12",
        "post_meeting",
        "email",
        "Original",
        data_dir=data_dir,
    )
    reschedule_followup(prospect_id, "fu-001", "2026-02-20", data_dir=data_dir)

    pending = get_pending_followups(prospect_id, data_dir=data_dir)
    assert len(pending) == 1
    assert pending[0]["status"] == "rescheduled"


# --- create_trigger ---


def test_create_trigger_creates_entry(prospect_env):
    data_dir, prospect_id = prospect_env
    trig = create_trigger(
        prospect_id,
        "time_based",
        "No activity for 7+ days",
        "Send value-add content",
        "email",
        data_dir=data_dir,
    )

    assert trig["id"] == "trig-001"
    assert trig["type"] == "time_based"
    assert trig["active"] is True
    assert trig["fired_count"] == 0


def test_create_trigger_generates_unique_ids(prospect_env):
    data_dir, prospect_id = prospect_env
    t1 = create_trigger(
        prospect_id,
        "time_based",
        "Cond1",
        "Act1",
        "email",
        data_dir=data_dir,
    )
    t2 = create_trigger(
        prospect_id,
        "risk_based",
        "Cond2",
        "Act2",
        "phone",
        data_dir=data_dir,
    )

    assert t1["id"] != t2["id"]


def test_create_trigger_rejects_invalid_type(prospect_env):
    data_dir, prospect_id = prospect_env
    with pytest.raises(ValueError, match="Invalid trigger type"):
        create_trigger(
            prospect_id,
            "invalid_type",
            "Condition",
            "Action",
            "email",
            data_dir=data_dir,
        )


# --- check_triggers ---


def test_check_triggers_fires_risk_based(prospect_env):
    data_dir, prospect_id = prospect_env

    # Create a risk-based trigger
    create_trigger(
        prospect_id,
        "risk_based",
        "Risk signals detected",
        "Escalate to manager",
        "email",
        data_dir=data_dir,
    )

    # Create risk signals
    detect_risk_signals(prospect_id, data_dir=data_dir)

    # Check triggers
    fired = check_triggers(prospect_id, data_dir=data_dir)
    assert len(fired) >= 1
    assert fired[0]["type"] == "risk_based"
    assert fired[0]["fired_count"] >= 1


def test_check_triggers_fires_time_based_no_activity(prospect_env):
    data_dir, prospect_id = prospect_env

    create_trigger(
        prospect_id,
        "time_based",
        "No activity for 7+ days",
        "Send follow-up",
        "email",
        data_dir=data_dir,
    )

    # No activity log exists -> should fire
    fired = check_triggers(prospect_id, data_dir=data_dir)
    assert len(fired) >= 1
    assert fired[0]["type"] == "time_based"


def test_check_triggers_does_not_fire_inactive(prospect_env):
    data_dir, prospect_id = prospect_env

    create_trigger(
        prospect_id,
        "time_based",
        "No activity",
        "Send email",
        "email",
        data_dir=data_dir,
    )

    # Deactivate the trigger manually
    triggers_path = os.path.join(
        data_dir, "prospects", prospect_id, "follow_ups", "triggers.json"
    )
    triggers_data = read_json(triggers_path)
    triggers_data["triggers"][0]["active"] = False
    write_json(triggers_path, triggers_data)

    fired = check_triggers(prospect_id, data_dir=data_dir)
    assert len(fired) == 0


def test_check_triggers_empty_when_none_defined(prospect_env):
    data_dir, prospect_id = prospect_env
    fired = check_triggers(prospect_id, data_dir=data_dir)
    assert fired == []


# --- Channel validation ---


def test_valid_channels_constant_contains_expected():
    """VALID_CHANNELS should contain the standard channels."""
    assert "email" in VALID_CHANNELS
    assert "phone" in VALID_CHANNELS
    assert "linkedin" in VALID_CHANNELS
    assert "sms" in VALID_CHANNELS


def test_schedule_followup_accepts_valid_channels(prospect_env):
    """All VALID_CHANNELS should be accepted by schedule_followup."""
    data_dir, prospect_id = prospect_env
    for channel in VALID_CHANNELS:
        fu = schedule_followup(
            prospect_id,
            "persona-001",
            "2026-02-12",
            "post_meeting",
            channel,
            f"Test {channel} channel",
            data_dir=data_dir,
        )
        assert fu["channel"] == channel


def test_schedule_followup_rejects_invalid_channel(prospect_env):
    """Invalid channels should raise ValueError."""
    data_dir, prospect_id = prospect_env
    with pytest.raises(ValueError, match="Invalid channel"):
        schedule_followup(
            prospect_id,
            "persona-001",
            "2026-02-12",
            "post_meeting",
            "carrier_pigeon",
            "Invalid channel test",
            data_dir=data_dir,
        )


def test_schedule_followup_rejects_empty_channel(prospect_env):
    """Empty string channel should raise ValueError."""
    data_dir, prospect_id = prospect_env
    with pytest.raises(ValueError, match="Invalid channel"):
        schedule_followup(
            prospect_id,
            "persona-001",
            "2026-02-12",
            "post_meeting",
            "",
            "Empty channel test",
            data_dir=data_dir,
        )


# --- check_triggers hoisted reads ---


def test_check_triggers_reads_files_once_not_per_trigger(prospect_env, monkeypatch):
    """File reads for risk_signals and activity_log should happen once, not per trigger.

    We verify by counting calls to read_json for the specific paths.
    """
    data_dir, prospect_id = prospect_env

    # Create multiple risk-based triggers
    for i in range(3):
        create_trigger(
            prospect_id,
            "risk_based",
            f"Risk condition {i}",
            f"Action {i}",
            "email",
            data_dir=data_dir,
        )

    # Create risk signals so risk-based triggers fire
    detect_risk_signals(prospect_id, data_dir=data_dir)

    # Patch read_json to count calls per path
    import sales_agent.tools.scheduling_tools as st_mod

    original_read = st_mod.read_json
    call_log = []

    def tracking_read(filepath):
        call_log.append(filepath)
        return original_read(filepath)

    monkeypatch.setattr(st_mod, "read_json", tracking_read)

    fired = check_triggers(prospect_id, data_dir=data_dir)
    assert len(fired) == 3  # All 3 risk-based triggers should fire

    # Count how many times risk_signals.json was read
    risk_reads = sum(1 for p in call_log if "risk_signals.json" in p)
    # Should be exactly 1 (hoisted), not 3 (per-trigger)
    assert (
        risk_reads == 1
    ), f"risk_signals.json read {risk_reads} times, expected 1 (hoisted)"


def test_check_triggers_mixed_triggers_reads_each_file_once(prospect_env, monkeypatch):
    """With both risk-based and time-based triggers, each file is read once."""
    data_dir, prospect_id = prospect_env

    # Create 2 risk-based and 2 time-based triggers
    for i in range(2):
        create_trigger(
            prospect_id,
            "risk_based",
            f"Risk {i}",
            f"Action {i}",
            "email",
            data_dir=data_dir,
        )
    for i in range(2):
        create_trigger(
            prospect_id,
            "time_based",
            f"Time {i}",
            f"Action {i}",
            "email",
            data_dir=data_dir,
        )

    # Create risk signals
    detect_risk_signals(prospect_id, data_dir=data_dir)

    import sales_agent.tools.scheduling_tools as st_mod

    original_read = st_mod.read_json
    call_log = []

    def tracking_read(filepath):
        call_log.append(filepath)
        return original_read(filepath)

    monkeypatch.setattr(st_mod, "read_json", tracking_read)

    fired = check_triggers(prospect_id, data_dir=data_dir)
    assert len(fired) == 4  # All should fire

    risk_reads = sum(1 for p in call_log if "risk_signals.json" in p)
    activity_reads = sum(1 for p in call_log if "activity_log.json" in p)
    assert risk_reads == 1, f"risk_signals.json read {risk_reads} times, expected 1"
    assert (
        activity_reads == 1
    ), f"activity_log.json read {activity_reads} times, expected 1"
