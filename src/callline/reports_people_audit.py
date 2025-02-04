"""people audit reports, declared from entity specs."""

from callline.reports_audit import declare_audit

declare_audit(
    "agent",
    "team",
    "team_member",
    "agent_skill",
    "shift_pattern",
    "roster_entry",
)
