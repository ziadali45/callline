"""Entity declarations: telephony."""

from callline.specs import (
    EntitySpec,
    choice,
    count,
    date_f,
    flag,
    flow,
    money,
    ref,
    stamp_f,
    text,
)

TRUNK = EntitySpec(
    name="trunk",
    group="telephony",
    prefix="TRK",
    fields=(
        text("name"),
        text("provider"),
        count("channels"),
        money("monthly_cost"),
        ref("site", "site", required=False),
    ),
    transitions=flow(
        "provisioning",
        "active",
        "suspended",
        "decommissioned",
        active=("suspended",),
        suspended=("active",),
    ),
    unique=(("name",),),
)

EXTENSION = EntitySpec(
    name="extension",
    group="telephony",
    prefix="EXT",
    fields=(
        text("number"),
        ref("agent", "agent", required=False),
        ref("queue", "queue", required=False),
        ref("site", "site", required=False),
    ),
    transitions=flow("available", "assigned", "disabled", assigned=("available",)),
    validators=("extension_owner",),
    unique=(("number",),),
    label_field="number",
)

IVR_FLOW = EntitySpec(
    name="ivr_flow",
    group="telephony",
    prefix="IVR",
    fields=(
        text("name"),
        ref("queue", "queue"),
        count("version"),
        text("entry_number"),
    ),
    transitions=flow("draft", "testing", "live", "retired"),
    unique=(("name", "version"),),
)

IVR_NODE = EntitySpec(
    name="ivr_node",
    group="telephony",
    prefix="IVN",
    fields=(
        ref("flow", "ivr_flow"),
        text("name"),
        choice("kind", "menu", "prompt", "transfer", "voicemail", "hangup"),
        text("digit", required=False),
    ),
    transitions=flow("active", "retired"),
    unique=(("flow", "name"),),
)

RECORDING = EntitySpec(
    name="recording",
    group="telephony",
    prefix="REC",
    fields=(
        ref("call", "call"),
        text("storage_ref"),
        count("duration_seconds"),
        stamp_f("recorded_at"),
        date_f("retention_until"),
        flag("consent"),
    ),
    transitions=flow(
        "stored",
        "reviewed",
        "legal_hold",
        "deleted",
        stored=("legal_hold",),
        reviewed=("legal_hold", "deleted"),
        legal_hold=("reviewed",),
    ),
    validators=("recording_retention",),
    label_field="call",
)

RETENTION_POLICY = EntitySpec(
    name="retention_policy",
    group="telephony",
    prefix="RTP",
    fields=(
        text("name"),
        text("category"),
        count("retain_days"),
        text("legal_basis"),
    ),
    transitions=flow("draft", "active", "superseded"),
    unique=(("name",),),
)

ENTITIES = (
    TRUNK,
    EXTENSION,
    IVR_FLOW,
    IVR_NODE,
    RECORDING,
    RETENTION_POLICY,
)
