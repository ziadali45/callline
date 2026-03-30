"""facilities control actions, declared from entity specs."""

from callline.actions_control import declare_control_actions

declare_control_actions(
    "site",
    "workstation",
    "headset_asset",
    "software_license",
    "vendor",
    "purchase_order",
)
