"""workforce control actions, declared from entity specs."""

from callline.actions_control import declare_control_actions

declare_control_actions(
    "forecast",
    "staffing_plan",
    "adherence_event",
    "aux_code",
    "break_entry",
    "service_snapshot",
)
