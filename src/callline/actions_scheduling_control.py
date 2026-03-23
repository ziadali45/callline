"""scheduling control actions, declared from entity specs."""

from callline.actions_control import declare_control_actions

declare_control_actions(
    "shift",
    "shift_swap",
    "absence",
    "leave_request",
    "overtime_request",
    "holiday",
)
