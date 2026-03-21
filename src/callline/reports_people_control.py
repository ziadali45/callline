"""people control reports, declared from entity specs."""

from callline.reports_control import declare_control_reports

declare_control_reports(
    "agent",
    "team",
    "team_member",
    "agent_skill",
    "shift_pattern",
    "roster_entry",
)
