"""Entity declarations: finance."""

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

BUDGET = EntitySpec(
    name="budget",
    group="finance",
    prefix="BUD",
    fields=(
        text("name"),
        date_f("period_start"),
        date_f("period_end"),
        money("amount"),
        text("owner"),
    ),
    transitions=flow("draft", "approved", "active", "closed"),
    validators=("date_order"),
)

EXPENSE_CLAIM = EntitySpec(
    name="expense_claim",
    group="finance",
    prefix="EXP",
    fields=(
        ref("agent", "agent"),
        text("category"),
        money("amount"),
        date_f("incurred_on"),
        text("description"),
    ),
    transitions=flow("submitted", "approved", "rejected", "paid", submitted=("rejected",)),
    label_field="agent",
)

PAYROLL_RUN = EntitySpec(
    name="payroll_run",
    group="finance",
    prefix="PAY",
    fields=(
        date_f("period_start"),
        date_f("period_end"),
        money("gross_total"),
        count("headcount"),
    ),
    transitions=flow("draft", "calculated", "approved", "paid"),
    validators=("date_order"),
    label_field="period_start",
)

TIMESHEET = EntitySpec(
    name="timesheet",
    group="finance",
    prefix="TIM",
    fields=(
        ref("agent", "agent"),
        date_f("period_start"),
        date_f("period_end"),
        count("regular_hours"),
        count("overtime_hours"),
    ),
    transitions=flow("open", "submitted", "approved", "paid"),
    validators=("date_order", "timesheet_hours"),
    label_field="agent",
)

BONUS_AWARD = EntitySpec(
    name="bonus_award",
    group="finance",
    prefix="BON",
    fields=(
        ref("agent", "agent"),
        text("reason"),
        money("amount"),
        date_f("awarded_on"),
    ),
    transitions=flow("nominated", "approved", "paid", "rejected", nominated=("rejected",)),
    label_field="agent",
)

REFERRAL = EntitySpec(
    name="referral",
    group="finance",
    prefix="REF",
    fields=(
        ref("referrer", "agent"),
        text("candidate_name"),
        text("candidate_email"),
        money("bonus"),
    ),
    transitions=flow(
        "submitted",
        "screening",
        "hired",
        "bonus_paid",
        "rejected",
        submitted=("rejected",),
        screening=("rejected",),
    ),
    label_field="referrer",
)

ENTITIES = (
    BUDGET,
    EXPENSE_CLAIM,
    PAYROLL_RUN,
    TIMESHEET,
    BONUS_AWARD,
    REFERRAL,
)
