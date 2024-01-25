"""Entity declarations: workforce."""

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

FORECAST = EntitySpec(
    name="forecast",
    group="workforce",
    prefix="FOR",
    fields=(
        ref("queue", "queue"),
        date_f("forecast_date"),
        text("interval_start"),
        count("expected_contacts"),
        count("expected_aht_seconds"),
    ),
    transitions=flow("draft", "published", "superseded"),
    unique=(("queue", "forecast_date", "interval_start"),),
    label_field="queue",
)

STAFFING_PLAN = EntitySpec(
    name="staffing_plan",
    group="workforce",
    prefix="STF",
    fields=(
        ref("queue", "queue"),
        date_f("plan_date"),
        count("required_agents"),
        count("planned_agents"),
        pct("shrinkage_pct"),
    ),
    transitions=flow("draft", "approved", "executed", "superseded"),
    validators=("staffing_gap"),
    unique=(("queue", "plan_date"),),
    label_field="queue",
)

ADHERENCE_EVENT = EntitySpec(
    name="adherence_event",
    group="workforce",
    prefix="ADH",
    fields=(
        ref("agent", "agent"),
        ref("shift", "shift", required=False),
        choice("kind", "late_login", "early_logout", "long_break", "aux_overrun"),
        count("minutes"),
        stamp_f("occurred_at"),
    ),
    transitions=flow("recorded", "excused", "confirmed"),
    label_field="agent",
)

AUX_CODE = EntitySpec(
    name="aux_code",
    group="workforce",
    prefix="AUX",
    fields=(
        text("name"),
        text("category"),
        flag("paid"),
        count("max_minutes"),
    ),
    transitions=flow("active", "retired"),
    unique=(("name",),),
)

BREAK_ENTRY = EntitySpec(
    name="break_entry",
    group="workforce",
    prefix="BRK",
    fields=(
        ref("agent", "agent"),
        ref("aux_code", "aux_code"),
        stamp_f("started_at"),
        stamp_f("ended_at", required=False),
        count("minutes"),
    ),
    transitions=flow("open", "closed", "flagged", closed=("flagged",)),
    validators=("break_limit"),
    label_field="agent",
)

SERVICE_SNAPSHOT = EntitySpec(
    name="service_snapshot",
    group="workforce",
    prefix="SNP",
    fields=(
        ref("queue", "queue"),
        stamp_f("captured_at"),
        count("offered"),
        count("answered"),
        count("abandoned"),
        count("avg_wait_seconds"),
    ),
    transitions=flow("captured", "reviewed"),
    validators=("snapshot_math"),
    label_field="queue",
)

ENTITIES = (
    FORECAST,
    STAFFING_PLAN,
    ADHERENCE_EVENT,
    AUX_CODE,
    BREAK_ENTRY,
    SERVICE_SNAPSHOT,
)
