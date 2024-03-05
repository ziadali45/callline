"""Entity declarations: scheduling."""

from callline.specs import (
    EntitySpec,
    choice,
    count,
    date_f,
    flag,
    flow,
    pct,
    ref,
    stamp_f,
    text,
)

SHIFT = EntitySpec(
    name="shift",
    group="scheduling",
    prefix="SHF",
    fields=(
        ref("agent", "agent"),
        ref("queue", "queue"),
        stamp_f("starts_at"),
        stamp_f("ends_at"),
        count("planned_break_minutes"),
    ),
    transitions=flow(
        "scheduled",
        "in_progress",
        "completed",
        "missed",
        "cancelled",
        scheduled=(
            "cancelled",
            "missed",
        ),
    ),
    validators=(
        "shift_window",
        "shift_overlap",
    ),
    label_field="agent",
)

SHIFT_SWAP = EntitySpec(
    name="shift_swap",
    group="scheduling",
    prefix="SWP",
    fields=(
        ref("shift", "shift"),
        ref("requester", "agent"),
        ref("cover", "agent"),
        text("reason", required=False),
    ),
    transitions=flow(
        "requested", "approved", "completed", requested=("rejected",), approved=("rejected",)
    ),
    validators=("swap_parties",),
    label_field="shift",
)

ABSENCE = EntitySpec(
    name="absence",
    group="scheduling",
    prefix="ABS",
    fields=(
        ref("agent", "agent"),
        date_f("absence_date"),
        choice("kind", "sick", "unauthorised", "emergency", "other"),
        stamp_f("notified_at", required=False),
    ),
    transitions=flow("reported", "verified", "closed"),
    label_field="agent",
)

LEAVE_REQUEST = EntitySpec(
    name="leave_request",
    group="scheduling",
    prefix="LEV",
    fields=(
        ref("agent", "agent"),
        choice("kind", "annual", "sick", "parental", "unpaid"),
        date_f("starts_on"),
        date_f("ends_on"),
        count("days"),
    ),
    transitions=flow("requested", "approved", "rejected", "taken", requested=("rejected",)),
    validators=(
        "date_order",
        "leave_balance",
    ),
    label_field="agent",
)

OVERTIME_REQUEST = EntitySpec(
    name="overtime_request",
    group="scheduling",
    prefix="OVT",
    fields=(
        ref("agent", "agent"),
        date_f("work_date"),
        count("hours"),
        pct("rate_multiplier_pct"),
        text("reason"),
    ),
    transitions=flow("requested", "approved", "rejected", "worked", requested=("rejected",)),
    validators=("overtime_cap",),
    label_field="agent",
)

HOLIDAY = EntitySpec(
    name="holiday",
    group="scheduling",
    prefix="HOL",
    fields=(
        text("name"),
        date_f("holiday_date"),
        ref("site", "site", required=False),
        flag("paid"),
    ),
    transitions=flow("declared", "observed"),
    unique=(("name", "holiday_date"),),
)

ENTITIES = (
    SHIFT,
    SHIFT_SWAP,
    ABSENCE,
    LEAVE_REQUEST,
    OVERTIME_REQUEST,
    HOLIDAY,
)
