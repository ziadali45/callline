"""people audit actions: guarded lifecycle moves declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "agent_audit_active_guard",
    "people",
    "Move a on_leave agent to active when no open dependents block it",
    "agent",
    allowed=("on_leave",),
    target="active",
    blockers=(
        (
            "SELECT COUNT(*) FROM team_member WHERE agent = ? AND status NOT IN ('left')",
            "agent_has_open_team_member",
            "open team member records block this move",
        ),
        (
            "SELECT COUNT(*) FROM agent_skill WHERE agent = ? AND status NOT IN ('revoked')",
            "agent_has_open_agent_skill",
            "open agent skill records block this move",
        ),
    ),
    fields=("name", "email"),
    tally_queries={
        "team_member_records": "SELECT COUNT(*) FROM team_member WHERE agent = ?",
        "agent_skill_records": "SELECT COUNT(*) FROM agent_skill WHERE agent = ?",
    },
)

guarded_action(
    "team_audit_disbanded_guard",
    "people",
    "Move a active team to disbanded when no open dependents block it",
    "team",
    allowed=("active",),
    target="disbanded",
    blockers=(
        (
            "SELECT COUNT(*) FROM team_member WHERE team = ? AND status NOT IN ('left')",
            "team_has_open_team_member",
            "open team member records block this move",
        ),
    ),
    fields=("name", "location"),
    tally_queries={"team_member_records": "SELECT COUNT(*) FROM team_member WHERE team = ?"},
)

guarded_action(
    "team_member_audit_left_guard",
    "people",
    "Move a active team member to left with a recorded reason",
    "team_member",
    allowed=("active",),
    target="left",
    fields=("role",),
    tally_queries={},
)

guarded_action(
    "agent_skill_audit_revoked_guard",
    "people",
    "Move a expired agent skill to revoked with a recorded reason",
    "agent_skill",
    allowed=("expired",),
    target="revoked",
    fields=(),
    tally_queries={},
)

guarded_action(
    "shift_pattern_audit_retired_guard",
    "people",
    "Move a active shift pattern to retired when no open dependents block it",
    "shift_pattern",
    allowed=("active",),
    target="retired",
    blockers=(
        (
            "SELECT COUNT(*) FROM roster_entry WHERE pattern = ? AND status NOT IN ('cancelled')",
            "shift_pattern_has_open_roster_entry",
            "open roster entry records block this move",
        ),
    ),
    fields=("name", "start_time"),
    tally_queries={"roster_entry_records": "SELECT COUNT(*) FROM roster_entry WHERE pattern = ?"},
)

guarded_action(
    "roster_entry_audit_cancelled_guard",
    "people",
    "Move a absent roster entry to cancelled with a recorded reason",
    "roster_entry",
    allowed=("absent",),
    target="cancelled",
    fields=(),
    tally_queries={},
)
