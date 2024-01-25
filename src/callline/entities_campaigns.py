"""Entity declarations: campaigns."""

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

CAMPAIGN = EntitySpec(
    name="campaign",
    group="campaigns",
    prefix="CMP",
    fields=(
        ref("client", "client"),
        text("name"),
        date_f("starts_on"),
        date_f("ends_on"),
        money("budget"),
        count("target_conversions"),
    ),
    transitions=flow(
        "draft",
        "active",
        "paused",
        "completed",
        "cancelled",
        active=(
            "paused",
            "cancelled",
        ),
        paused=("active",),
        draft=("cancelled",),
    ),
    validators=("date_order"),
)

CAMPAIGN_LIST = EntitySpec(
    name="campaign_list",
    group="campaigns",
    prefix="CML",
    fields=(
        ref("campaign", "campaign"),
        text("name"),
        text("source"),
        count("record_count"),
        date_f("loaded_on"),
    ),
    transitions=flow("loading", "ready", "in_use", "exhausted", "archived"),
)

LEAD = EntitySpec(
    name="lead",
    group="campaigns",
    prefix="LED",
    fields=(
        ref("list", "campaign_list"),
        text("name"),
        text("phone_number"),
        count("priority", minimum=1, maximum=9),
        count("attempts"),
        stamp_f("last_attempt_at", required=False),
    ),
    transitions=flow(
        "new",
        "queued",
        "contacted",
        "converted",
        "exhausted",
        "do_not_call",
        new=("do_not_call",),
        queued=("do_not_call",),
        contacted=("do_not_call",),
    ),
    validators=("lead_attempts"),
)

LEAD_ATTEMPT = EntitySpec(
    name="lead_attempt",
    group="campaigns",
    prefix="LAT",
    fields=(
        ref("lead", "lead"),
        ref("agent", "agent"),
        stamp_f("attempted_at"),
        choice("outcome", "no_answer", "busy", "callback", "converted", "refused", "wrong_number"),
    ),
    transitions=flow("recorded", "verified"),
    label_field="lead",
)

SCRIPT = EntitySpec(
    name="script",
    group="campaigns",
    prefix="SCR",
    fields=(
        text("name"),
        ref("queue", "queue", required=False),
        count("version"),
        text("body_summary"),
        text("approved_by", required=False),
    ),
    transitions=flow("draft", "approved", "active", "retired"),
    unique=(("name", "version"),),
)

KNOWLEDGE_ARTICLE = EntitySpec(
    name="knowledge_article",
    group="campaigns",
    prefix="KBA",
    fields=(
        text("title"),
        text("category"),
        text("author"),
        text("body_summary"),
        date_f("review_due_on"),
    ),
    transitions=flow("draft", "published", "review_due", "archived", published=("archived",)),
    unique=(("title",),),
    label_field="title",
)

ENTITIES = (
    CAMPAIGN,
    CAMPAIGN_LIST,
    LEAD,
    LEAD_ATTEMPT,
    SCRIPT,
    KNOWLEDGE_ARTICLE,
)
