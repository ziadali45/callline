"""facilities audit actions: guarded lifecycle moves declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "site_audit_closed_guard",
    "facilities",
    "Move a active site to closed when no open dependents block it",
    "site",
    allowed=("active",),
    target="closed",
    blockers=(
        (
            "SELECT COUNT(*) FROM agent WHERE site = ? AND status NOT IN ('exited')",
            "site_has_open_agent",
            "open agent records block this move",
        ),
        (
            "SELECT COUNT(*) FROM holiday WHERE site = ? AND status NOT IN ('observed')",
            "site_has_open_holiday",
            "open holiday records block this move",
        ),
    ),
    fields=("name", "city"),
    tally_queries={
        "agent_records": "SELECT COUNT(*) FROM agent WHERE site = ?",
        "holiday_records": "SELECT COUNT(*) FROM holiday WHERE site = ?",
    },
)

guarded_action(
    "workstation_audit_available_guard",
    "facilities",
    "Move a maintenance workstation to available with a recorded reason",
    "workstation",
    allowed=("maintenance",),
    target="available",
    fields=("label", "floor"),
    tally_queries={},
)

guarded_action(
    "headset_asset_audit_in_stock_guard",
    "facilities",
    "Move a repair headset asset to in_stock with a recorded reason",
    "headset_asset",
    allowed=("repair",),
    target="in_stock",
    fields=("serial", "model"),
    tally_queries={},
)

guarded_action(
    "software_license_audit_cancelled_guard",
    "facilities",
    "Move a expired software license to cancelled with a recorded reason",
    "software_license",
    allowed=("expired",),
    target="cancelled",
    fields=("product",),
    tally_queries={},
)

guarded_action(
    "vendor_audit_active_guard",
    "facilities",
    "Move a suspended vendor to active when no open dependents block it",
    "vendor",
    allowed=("suspended",),
    target="active",
    blockers=(
        (
            "SELECT COUNT(*) FROM software_license WHERE vendor = ? AND status NOT "
            "IN ('cancelled')",
            "vendor_has_open_software_license",
            "open software license records block this move",
        ),
        (
            "SELECT COUNT(*) FROM purchase_order WHERE vendor = ? AND status NOT IN ('cancelled')",
            "vendor_has_open_purchase_order",
            "open purchase order records block this move",
        ),
    ),
    fields=("name", "category"),
    tally_queries={
        "software_license_records": "SELECT COUNT(*) FROM software_license WHERE vendor = ?",
        "purchase_order_records": "SELECT COUNT(*) FROM purchase_order WHERE vendor = ?",
    },
)

guarded_action(
    "purchase_order_audit_cancelled_guard",
    "facilities",
    "Move a invoiced purchase order to cancelled with a recorded reason",
    "purchase_order",
    allowed=("invoiced",),
    target="cancelled",
    fields=("description",),
    tally_queries={},
)
