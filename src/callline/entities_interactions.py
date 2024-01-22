"""Entity declarations: interactions."""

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

CALL = EntitySpec(
    name="call",
    group="interactions",
    prefix="CAL",
    fields=(
        ref("queue", "queue"),
        ref("agent", "agent", required=False),
        text("caller_number"),
        stamp_f("started_at"),
        count("wait_seconds"),
        count("talk_seconds"),
        count("wrapup_seconds"),
        ref("disposition", "disposition", required=False),
    ),
    transitions=flow(
        "queued",
        "ringing",
        "answered",
        "completed",
        "abandoned",
        queued=("abandoned",),
        ringing=("abandoned",),
        answered=("completed",),
    ),
    validators=("call_timing"),
    label_field="queue",
)

INTERACTION = EntitySpec(
    name="interaction",
    group="interactions",
    prefix="INT",
    fields=(
        ref("queue", "queue"),
        ref("agent", "agent", required=False),
        choice("channel", "chat", "email", "social", "sms"),
        text("customer_ref"),
        stamp_f("started_at"),
        count("first_response_seconds", required=False),
        flag("resolved"),
    ),
    transitions=flow("open", "pending", "resolved", "closed", open=("closed",)),
    label_field="queue",
)

CALLBACK = EntitySpec(
    name="callback",
    group="interactions",
    prefix="CBK",
    fields=(
        ref("queue", "queue"),
        ref("agent", "agent", required=False),
        text("phone_number"),
        stamp_f("due_at"),
        count("attempts"),
        text("reason"),
    ),
    transitions=flow(
        "scheduled",
        "due",
        "completed",
        "failed",
        "cancelled",
        scheduled=("cancelled",),
        due=("failed",),
    ),
    validators=("callback_attempts"),
    label_field="queue",
)

TICKET = EntitySpec(
    name="ticket",
    group="interactions",
    prefix="TCK",
    fields=(
        ref("queue", "queue"),
        ref("agent", "agent", required=False),
        text("subject"),
        choice("priority", "low", "normal", "high", "urgent"),
        stamp_f("opened_at"),
        stamp_f("due_at"),
        text("customer_ref"),
    ),
    transitions=flow(
        "open",
        "assigned",
        "in_progress",
        "waiting",
        "resolved",
        "closed",
        open=("closed",),
        resolved=("closed",),
    ),
    validators=("ticket_due"),
    label_field="queue",
)

ESCALATION = EntitySpec(
    name="escalation",
    group="interactions",
    prefix="ESC",
    fields=(
        ref("ticket", "ticket"),
        ref("raised_by", "agent"),
        count("level", minimum=1, maximum=3),
        text("reason"),
        stamp_f("raised_at"),
    ),
    transitions=flow("raised", "acknowledged", "resolved"),
    label_field="ticket",
)

SURVEY_RESPONSE = EntitySpec(
    name="survey_response",
    group="interactions",
    prefix="SUR",
    fields=(
        ref("call", "call", required=False),
        ref("agent", "agent"),
        count("score", minimum=1, maximum=5),
        text("comment", required=False),
        stamp_f("received_at"),
    ),
    transitions=flow("received", "reviewed", "actioned"),
    label_field="call",
)

ENTITIES = (
    CALL,
    INTERACTION,
    CALLBACK,
    TICKET,
    ESCALATION,
    SURVEY_RESPONSE,
)
