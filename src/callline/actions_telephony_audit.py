"""telephony audit actions: guarded lifecycle moves declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "trunk_audit_active_guard",
    "telephony",
    "Move a suspended trunk to active with a recorded reason",
    "trunk",
    allowed=("suspended",),
    target="active",
    fields=("name", "provider"),
    tally_queries={},
)

guarded_action(
    "extension_audit_available_guard",
    "telephony",
    "Move a assigned extension to available with a recorded reason",
    "extension",
    allowed=("assigned",),
    target="available",
    fields=("number",),
    tally_queries={},
)

guarded_action(
    "ivr_flow_audit_retired_guard",
    "telephony",
    "Move a live ivr flow to retired when no open dependents block it",
    "ivr_flow",
    allowed=("live",),
    target="retired",
    blockers=(
        (
            "SELECT COUNT(*) FROM ivr_node WHERE flow = ? AND status NOT IN ('retired')",
            "ivr_flow_has_open_ivr_node",
            "open ivr node records block this move",
        ),
    ),
    fields=("name", "entry_number"),
    tally_queries={"ivr_node_records": "SELECT COUNT(*) FROM ivr_node WHERE flow = ?"},
)

guarded_action(
    "ivr_node_audit_retired_guard",
    "telephony",
    "Move a active ivr node to retired with a recorded reason",
    "ivr_node",
    allowed=("active",),
    target="retired",
    fields=("name", "kind"),
    tally_queries={},
)

guarded_action(
    "recording_audit_reviewed_guard",
    "telephony",
    "Move a legal_hold recording to reviewed with a recorded reason",
    "recording",
    allowed=("legal_hold",),
    target="reviewed",
    fields=("storage_ref",),
    tally_queries={},
)

guarded_action(
    "retention_policy_audit_superseded_guard",
    "telephony",
    "Move a active retention policy to superseded with a recorded reason",
    "retention_policy",
    allowed=("active",),
    target="superseded",
    fields=("name", "category"),
    tally_queries={},
)
