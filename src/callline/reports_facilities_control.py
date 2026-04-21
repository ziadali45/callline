"""facilities control reports, declared from entity specs."""

from callline.reports_control import declare_control_reports

declare_control_reports(
    "site",
    "workstation",
    "headset_asset",
    "software_license",
    "vendor",
    "purchase_order",
)
