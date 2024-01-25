"""Entity declarations: facilities."""

from callline.specs import (
    EntitySpec,
    choice,
    count,
    date_f,
    flag,
    flow,
    money,
    pct,
    ref,
    stamp_f,
    text,
)

SITE = EntitySpec(
    name="site",
    group="facilities",
    prefix="SIT",
    fields=(
        text("name"),
        text("city"),
        text("country"),
        count("capacity_seats"),
        date_f("opened_on"),
    ),
    transitions=flow("planned", "active", "closed"),
    unique=(("name",),),
)

WORKSTATION = EntitySpec(
    name="workstation",
    group="facilities",
    prefix="WKS",
    fields=(
        ref("site", "site"),
        text("label"),
        ref("agent", "agent", required=False),
        text("floor", required=False),
    ),
    transitions=flow(
        "available",
        "assigned",
        "maintenance",
        "retired",
        assigned=("available",),
        available=("maintenance",),
        maintenance=("available",),
    ),
    unique=(("site", "label"),),
    label_field="site",
)

HEADSET_ASSET = EntitySpec(
    name="headset_asset",
    group="facilities",
    prefix="HED",
    fields=(
        text("serial"),
        text("model"),
        ref("agent", "agent", required=False),
        date_f("purchased_on"),
        money("cost"),
    ),
    transitions=flow(
        "in_stock",
        "issued",
        "repair",
        "retired",
        issued=("in_stock",),
        in_stock=("repair",),
        repair=("in_stock",),
    ),
    unique=(("serial",),),
    label_field="serial",
)

SOFTWARE_LICENSE = EntitySpec(
    name="software_license",
    group="facilities",
    prefix="LIC",
    fields=(
        text("product"),
        ref("vendor", "vendor", required=False),
        count("seats"),
        money("annual_cost"),
        date_f("expires_on"),
    ),
    transitions=flow("active", "expiring", "expired", "cancelled", active=("cancelled",)),
    label_field="product",
)

VENDOR = EntitySpec(
    name="vendor",
    group="facilities",
    prefix="VEN",
    fields=(
        text("name"),
        text("category"),
        text("contact_email", required=False),
        count("payment_terms_days"),
    ),
    transitions=flow(
        "prospect",
        "active",
        "suspended",
        "terminated",
        active=("suspended",),
        suspended=("active",),
    ),
    unique=(("name",),),
)

PURCHASE_ORDER = EntitySpec(
    name="purchase_order",
    group="facilities",
    prefix="PUR",
    fields=(
        ref("vendor", "vendor"),
        text("description"),
        money("amount"),
        date_f("ordered_on"),
        date_f("expected_on"),
    ),
    transitions=flow(
        "draft",
        "approved",
        "received",
        "invoiced",
        "cancelled",
        draft=("cancelled",),
        approved=("cancelled",),
    ),
    validators=("date_order"),
    label_field="vendor",
)

ENTITIES = (
    SITE,
    WORKSTATION,
    HEADSET_ASSET,
    SOFTWARE_LICENSE,
    VENDOR,
    PURCHASE_ORDER,
)
