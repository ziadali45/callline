"""facilities second-edge audit guarded moves, declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "site_audit_active_guard",
    "facilities",
    "Move a planned site to active with a recorded reason",
    "site",
    allowed=("planned",),
    target="active",
    fields=("name", "city"),
    tally_queries={
        "agent_records": "SELECT COUNT(*) FROM agent WHERE site = ?",
        "holiday_records": "SELECT COUNT(*) FROM holiday WHERE site = ?",
    },
)

guarded_action(
    "workstation_audit_assigned_guard",
    "facilities",
    "Move a available workstation to assigned with a recorded reason",
    "workstation",
    allowed=("available",),
    target="assigned",
    fields=("label", "floor"),
    tally_queries={},
)

guarded_action(
    "headset_asset_audit_issued_guard",
    "facilities",
    "Move a in_stock headset asset to issued with a recorded reason",
    "headset_asset",
    allowed=("in_stock",),
    target="issued",
    fields=("serial", "model"),
    tally_queries={},
)

guarded_action(
    "software_license_audit_expiring_guard",
    "facilities",
    "Move a active software license to expiring with a recorded reason",
    "software_license",
    allowed=("active",),
    target="expiring",
    fields=("product",),
    tally_queries={},
)

guarded_action(
    "purchase_order_audit_approved_guard",
    "facilities",
    "Move a draft purchase order to approved with a recorded reason",
    "purchase_order",
    allowed=("draft",),
    target="approved",
    fields=("description",),
    tally_queries={},
)
