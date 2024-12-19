"""queues audit actions: guarded lifecycle moves declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "queue_audit_active_guard",
    "queues",
    "Move a paused queue to active when no open dependents block it",
    "queue",
    allowed=("paused",),
    target="active",
    blockers=(
        (
            "SELECT COUNT(*) FROM queue_skill WHERE queue = ? AND status NOT IN ('retired')",
            "queue_has_open_queue_skill",
            "open queue skill records block this move",
        ),
        (
            "SELECT COUNT(*) FROM sla_policy WHERE queue = ? AND status NOT IN ('superseded')",
            "queue_has_open_sla_policy",
            "open sla policy records block this move",
        ),
    ),
    fields=("name", "channel"),
    tally_queries={
        "queue_skill_records": "SELECT COUNT(*) FROM queue_skill WHERE queue = ?",
        "sla_policy_records": "SELECT COUNT(*) FROM sla_policy WHERE queue = ?",
    },
)

guarded_action(
    "skill_audit_retired_guard",
    "queues",
    "Move a active skill to retired when no open dependents block it",
    "skill",
    allowed=("active",),
    target="retired",
    blockers=(
        (
            "SELECT COUNT(*) FROM queue_skill WHERE skill = ? AND status NOT IN ('retired')",
            "skill_has_open_queue_skill",
            "open queue skill records block this move",
        ),
        (
            "SELECT COUNT(*) FROM agent_skill WHERE skill = ? AND status NOT IN ('revoked')",
            "skill_has_open_agent_skill",
            "open agent skill records block this move",
        ),
    ),
    fields=("name", "category"),
    tally_queries={
        "queue_skill_records": "SELECT COUNT(*) FROM queue_skill WHERE skill = ?",
        "agent_skill_records": "SELECT COUNT(*) FROM agent_skill WHERE skill = ?",
    },
)

guarded_action(
    "queue_skill_audit_retired_guard",
    "queues",
    "Move a active queue skill to retired with a recorded reason",
    "queue_skill",
    allowed=("active",),
    target="retired",
    fields=(),
    tally_queries={},
)

guarded_action(
    "sla_policy_audit_superseded_guard",
    "queues",
    "Move a active sla policy to superseded with a recorded reason",
    "sla_policy",
    allowed=("active",),
    target="superseded",
    fields=("name",),
    tally_queries={},
)

guarded_action(
    "disposition_audit_retired_guard",
    "queues",
    "Move a active disposition to retired when no open dependents block it",
    "disposition",
    allowed=("active",),
    target="retired",
    blockers=(
        (
            "SELECT COUNT(*) FROM call WHERE disposition = ? AND status NOT IN ('abandoned')",
            "disposition_has_open_call",
            "open call records block this move",
        ),
    ),
    fields=("name", "category"),
    tally_queries={"call_records": "SELECT COUNT(*) FROM call WHERE disposition = ?"},
)

guarded_action(
    "wrapup_code_audit_retired_guard",
    "queues",
    "Move a active wrapup code to retired with a recorded reason",
    "wrapup_code",
    allowed=("active",),
    target="retired",
    fields=("name", "category"),
    tally_queries={},
)
