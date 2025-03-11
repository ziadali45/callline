"""facilities audit reports, declared from entity specs."""

from callline.reports_audit import declare_ageing, declare_audit

declare_audit(
    "site",
    "workstation",
    "headset_asset",
    "software_license",
    "vendor",
    "purchase_order",
)

declare_ageing(
    "site",
    "workstation",
    "headset_asset",
    "software_license",
    "vendor",
    "purchase_order",
)
