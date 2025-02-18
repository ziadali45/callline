"""queues second-edge audit guarded moves, declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "skill_audit_active_guard",
    "queues",
    "Move a draft skill to active with a recorded reason",
    "skill",
    allowed=("draft",),
    target="active",
    fields=("name", "category"),
    tally_queries={
        "queue_skill_records": "SELECT COUNT(*) FROM queue_skill WHERE skill = ?",
        "agent_skill_records": "SELECT COUNT(*) FROM agent_skill WHERE skill = ?",
    },
)

guarded_action(
    "sla_policy_audit_active_guard",
    "queues",
    "Move a draft sla policy to active with a recorded reason",
    "sla_policy",
    allowed=("draft",),
    target="active",
    fields=("name",),
    tally_queries={},
)
