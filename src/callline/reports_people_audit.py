"""people audit reports, declared from entity specs."""

from callline.reports_audit import declare_ageing, declare_audit, declare_trend
from callline.reports_profile import declare_profile
from callline.reports_profile2 import declare_profile2

declare_audit(
    "agent",
    "team",
    "team_member",
    "agent_skill",
    "shift_pattern",
    "roster_entry",
)

declare_ageing(
    "agent",
    "team",
    "team_member",
    "agent_skill",
    "shift_pattern",
    "roster_entry",
)

declare_trend(
    "agent",
    "team",
    "team_member",
    "agent_skill",
    "shift_pattern",
    "roster_entry",
)

declare_profile(
    "agent",
    "team",
    "team_member",
    "agent_skill",
    "shift_pattern",
    "roster_entry",
)

declare_profile2(
    "agent",
    "team",
    "team_member",
    "agent_skill",
    "shift_pattern",
    "roster_entry",
)
