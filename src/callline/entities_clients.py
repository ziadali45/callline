"""Entity declarations: clients."""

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

CLIENT = EntitySpec(
    name="client",
    group="clients",
    prefix="CLI",
    fields=(
        text("name"),
        text("industry"),
        text("contact_name", required=False),
        text("contact_email", required=False),
        text("country"),
        money("credit_limit"),
        text("account_manager", required=False),
    ),
    transitions=flow(
        "prospect",
        "active",
        "suspended",
        "churned",
        prospect=("churned",),
        active=("suspended",),
        suspended=("active",),
    ),
)

CONTRACT = EntitySpec(
    name="contract",
    group="clients",
    prefix="CON",
    fields=(
        ref("client", "client"),
        text("name"),
        date_f("starts_on"),
        date_f("ends_on"),
        money("monthly_fee"),
        count("seat_commitment"),
        count("service_hours"),
    ),
    transitions=flow("draft", "active", "expiring", "ended", draft=("ended",), active=("ended",)),
    validators=("date_order"),
)

RATE_CARD = EntitySpec(
    name="rate_card",
    group="clients",
    prefix="RAT",
    fields=(
        ref("contract", "contract"),
        text("name"),
        money("per_minute"),
        money("per_ticket"),
        pct("after_hours_uplift"),
        date_f("effective_from"),
    ),
    transitions=flow("draft", "active", "superseded"),
    validators=("rate_card_window"),
)

CLIENT_INVOICE = EntitySpec(
    name="client_invoice",
    group="clients",
    prefix="INV",
    fields=(
        ref("contract", "contract"),
        date_f("period_start"),
        date_f("period_end"),
        money("subtotal"),
        money("tax"),
        money("total"),
        date_f("due_on"),
    ),
    transitions=flow(
        "draft",
        "issued",
        "paid",
        "overdue",
        "void",
        draft=("void",),
        issued=("void",),
        overdue=("paid",),
    ),
    validators=("invoice_math", "date_order"),
    label_field="contract",
)

INVOICE_LINE = EntitySpec(
    name="invoice_line",
    group="clients",
    prefix="INL",
    fields=(
        ref("invoice", "client_invoice"),
        text("description"),
        count("quantity"),
        money("unit_price"),
        money("amount"),
    ),
    transitions=flow("open", "void"),
    validators=("line_amount"),
    label_field="invoice",
)

CREDIT_NOTE = EntitySpec(
    name="credit_note",
    group="clients",
    prefix="CRN",
    fields=(
        ref("invoice", "client_invoice"),
        text("reason"),
        money("amount"),
        date_f("issued_on"),
    ),
    transitions=flow("draft", "issued", "applied", "void", draft=("void",), issued=("void",)),
    validators=("credit_cap"),
    label_field="invoice",
)

ENTITIES = (
    CLIENT,
    CONTRACT,
    RATE_CARD,
    CLIENT_INVOICE,
    INVOICE_LINE,
    CREDIT_NOTE,
)
