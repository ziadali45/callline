"""workforce audit actions: guarded lifecycle moves declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "forecast_audit_superseded_guard",
    "workforce",
    "Move a published forecast to superseded with a recorded reason",
    "forecast",
    allowed=("published",),
    target="superseded",
    fields=("interval_start",),
    tally_queries={},
)

guarded_action(
    "staffing_plan_audit_superseded_guard",
    "workforce",
    "Move a executed staffing plan to superseded with a recorded reason",
    "staffing_plan",
    allowed=("executed",),
    target="superseded",
    fields=(),
    tally_queries={},
)

guarded_action(
    "adherence_event_audit_confirmed_guard",
    "workforce",
    "Move a excused adherence event to confirmed with a recorded reason",
    "adherence_event",
    allowed=("excused",),
    target="confirmed",
    fields=("kind",),
    tally_queries={},
)

guarded_action(
    "aux_code_audit_retired_guard",
    "workforce",
    "Move a active aux code to retired when no open dependents block it",
    "aux_code",
    allowed=("active",),
    target="retired",
    blockers=(
        (
            "SELECT COUNT(*) FROM break_entry WHERE aux_code = ? AND status NOT IN ('flagged')",
            "aux_code_has_open_break_entry",
            "open break entry records block this move",
        ),
    ),
    fields=("name", "category"),
    tally_queries={"break_entry_records": "SELECT COUNT(*) FROM break_entry WHERE aux_code = ?"},
)

guarded_action(
    "break_entry_audit_flagged_guard",
    "workforce",
    "Move a closed break entry to flagged with a recorded reason",
    "break_entry",
    allowed=("closed",),
    target="flagged",
    fields=(),
    tally_queries={},
)

guarded_action(
    "service_snapshot_audit_reviewed_guard",
    "workforce",
    "Move a captured service snapshot to reviewed with a recorded reason",
    "service_snapshot",
    allowed=("captured",),
    target="reviewed",
    fields=(),
    tally_queries={},
)
