"""workforce second-edge audit guarded moves, declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "forecast_audit_published_guard",
    "workforce",
    "Move a draft forecast to published with a recorded reason",
    "forecast",
    allowed=("draft",),
    target="published",
    fields=("interval_start",),
    tally_queries={},
)

guarded_action(
    "staffing_plan_audit_approved_guard",
    "workforce",
    "Move a draft staffing plan to approved with a recorded reason",
    "staffing_plan",
    allowed=("draft",),
    target="approved",
    fields=(),
    tally_queries={},
)

guarded_action(
    "adherence_event_audit_excused_guard",
    "workforce",
    "Move a recorded adherence event to excused with a recorded reason",
    "adherence_event",
    allowed=("recorded",),
    target="excused",
    fields=("kind",),
    tally_queries={},
)

guarded_action(
    "break_entry_audit_closed_guard",
    "workforce",
    "Move a open break entry to closed with a recorded reason",
    "break_entry",
    allowed=("open",),
    target="closed",
    fields=(),
    tally_queries={},
)
