"""telephony second-edge audit guarded moves, declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "extension_audit_assigned_guard",
    "telephony",
    "Move a available extension to assigned with a recorded reason",
    "extension",
    allowed=("available",),
    target="assigned",
    fields=("number",),
    tally_queries={},
)

guarded_action(
    "ivr_flow_audit_testing_guard",
    "telephony",
    "Move a draft ivr flow to testing with a recorded reason",
    "ivr_flow",
    allowed=("draft",),
    target="testing",
    fields=("name", "entry_number"),
    tally_queries={"ivr_node_records": "SELECT COUNT(*) FROM ivr_node WHERE flow = ?"},
)

guarded_action(
    "retention_policy_audit_active_guard",
    "telephony",
    "Move a draft retention policy to active with a recorded reason",
    "retention_policy",
    allowed=("draft",),
    target="active",
    fields=("name", "category"),
    tally_queries={},
)
