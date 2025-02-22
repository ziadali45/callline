"""people second-edge audit guarded moves, declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "agent_audit_training_guard",
    "people",
    "Move a applicant agent to training with a recorded reason",
    "agent",
    allowed=("applicant",),
    target="training",
    fields=("name", "email"),
    tally_queries={
        "team_member_records": "SELECT COUNT(*) FROM team_member WHERE agent = ?",
        "agent_skill_records": "SELECT COUNT(*) FROM agent_skill WHERE agent = ?",
    },
)

guarded_action(
    "team_audit_active_guard",
    "people",
    "Move a forming team to active with a recorded reason",
    "team",
    allowed=("forming",),
    target="active",
    fields=("name", "location"),
    tally_queries={"team_member_records": "SELECT COUNT(*) FROM team_member WHERE team = ?"},
)

guarded_action(
    "agent_skill_audit_expired_guard",
    "people",
    "Move a active agent skill to expired with a recorded reason",
    "agent_skill",
    allowed=("active",),
    target="expired",
    fields=(),
    tally_queries={},
)

guarded_action(
    "shift_pattern_audit_active_guard",
    "people",
    "Move a draft shift pattern to active with a recorded reason",
    "shift_pattern",
    allowed=("draft",),
    target="active",
    fields=("name", "start_time"),
    tally_queries={"roster_entry_records": "SELECT COUNT(*) FROM roster_entry WHERE pattern = ?"},
)

guarded_action(
    "roster_entry_audit_published_guard",
    "people",
    "Move a planned roster entry to published with a recorded reason",
    "roster_entry",
    allowed=("planned",),
    target="published",
    fields=(),
    tally_queries={},
)
