"""Entity declarations: queues."""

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

QUEUE = EntitySpec(
    name="queue",
    group="queues",
    prefix="QUE",
    fields=(
        text("name"),
        ref("client", "client"),
        choice("channel", "voice", "chat", "email", "social"),
        count("priority", minimum=1, maximum=9),
        count("target_answer_seconds"),
        ref("overflow_queue", "queue", required=False),
    ),
    transitions=flow(
        "planned", "active", "paused", "retired", active=("paused",), paused=("active",)
    ),
    unique=(("name", "client"),),
)

SKILL = EntitySpec(
    name="skill",
    group="queues",
    prefix="SKL",
    fields=(
        text("name"),
        text("category"),
        text("description", required=False),
        flag("certification_required"),
    ),
    transitions=flow("draft", "active", "retired"),
    unique=(("name",),),
)

QUEUE_SKILL = EntitySpec(
    name="queue_skill",
    group="queues",
    prefix="QSK",
    fields=(
        ref("queue", "queue"),
        ref("skill", "skill"),
        count("minimum_level", minimum=1, maximum=5),
        pct("weight"),
    ),
    transitions=flow("active", "retired"),
    unique=(("queue", "skill"),),
    label_field="queue",
)

SLA_POLICY = EntitySpec(
    name="sla_policy",
    group="queues",
    prefix="SLA",
    fields=(
        ref("queue", "queue"),
        text("name"),
        count("answer_within_seconds"),
        pct("answer_pct"),
        count("resolution_hours"),
        money("penalty_per_point"),
    ),
    transitions=flow("draft", "active", "superseded"),
)

DISPOSITION = EntitySpec(
    name="disposition",
    group="queues",
    prefix="DSP",
    fields=(
        text("name"),
        text("category"),
        flag("requires_callback"),
        flag("counts_as_sale"),
    ),
    transitions=flow("active", "retired"),
    unique=(("name",),),
)

WRAPUP_CODE = EntitySpec(
    name="wrapup_code",
    group="queues",
    prefix="WRP",
    fields=(
        text("name"),
        text("category"),
        count("max_seconds"),
    ),
    transitions=flow("active", "retired"),
    unique=(("name",),),
)

ENTITIES = (
    QUEUE,
    SKILL,
    QUEUE_SKILL,
    SLA_POLICY,
    DISPOSITION,
    WRAPUP_CODE,
)
