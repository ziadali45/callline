"""Report declarations: clients."""

from callline.reports_engine import declare
from callline.specs import ReportSpec

declare(
    ReportSpec(
        name="clients_by_status",
        group="clients",
        title="Clients by status",
        sql=(
            "SELECT status, COUNT(*) AS clients, SUM(credit_limit) AS "
            "credit_limit_cents FROM client GROUP BY status ORDER BY status "
        ),
    )
)

declare(
    ReportSpec(
        name="contract_value",
        group="clients",
        title="Active contract value by client",
        sql=(
            "SELECT c.name AS client, COUNT(*) AS contracts, SUM(k.monthly_fee) AS "
            "monthly_fee_cents, SUM(k.seat_commitment) AS seats FROM contract k JOIN "
            "client c ON c.id = k.client WHERE k.status IN ('active','expiring') "
            "GROUP BY c.name ORDER BY monthly_fee_cents DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="invoices_outstanding",
        group="clients",
        title="Outstanding invoices by status",
        sql=(
            "SELECT status, COUNT(*) AS invoices, SUM(total) AS total_cents FROM "
            "client_invoice WHERE status IN ('issued','overdue') GROUP BY status "
            "ORDER BY status "
        ),
        alert_column="total_cents",
        alert_above=1000000,
    )
)

declare(
    ReportSpec(
        name="overdue_invoices",
        group="clients",
        title="Overdue invoices",
        sql=(
            "SELECT i.code, c.name AS client, i.total AS total_cents, i.due_on FROM "
            "client_invoice i JOIN contract k ON k.id = i.contract JOIN client c ON "
            "c.id = k.client WHERE i.status = 'overdue' ORDER BY i.due_on "
        ),
        alert_column="total_cents",
        alert_above=0,
    )
)

declare(
    ReportSpec(
        name="credit_notes_by_status",
        group="clients",
        title="Credit notes by status",
        sql=(
            "SELECT status, COUNT(*) AS notes, SUM(amount) AS amount_cents FROM "
            "credit_note GROUP BY status ORDER BY status "
        ),
    )
)

declare(
    ReportSpec(
        name="rate_card_uplift",
        group="clients",
        title="After-hours uplift by contract",
        sql=(
            "SELECT k.name AS contract, r.per_minute AS per_minute_cents, "
            "r.after_hours_uplift FROM rate_card r JOIN contract k ON k.id = "
            "r.contract WHERE r.status = 'active' ORDER BY r.after_hours_uplift DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="client_credit_headroom",
        group="clients",
        title="Client credit headroom",
        sql=(
            "SELECT c.name AS client, c.credit_limit AS limit_cents, "
            "COALESCE(SUM(i.total),0) AS outstanding_cents, c.credit_limit - "
            "COALESCE(SUM(i.total),0) AS headroom_cents FROM client c LEFT JOIN "
            "contract k ON k.client = c.id LEFT JOIN client_invoice i ON i.contract = "
            "k.id AND i.status IN ('issued','overdue') GROUP BY c.name, "
            "c.credit_limit ORDER BY headroom_cents "
        ),
        alert_column="outstanding_cents",
        alert_above=0,
    )
)

declare(
    ReportSpec(
        name="contracts_expiring",
        group="clients",
        title="Contracts ending within a window",
        sql=(
            "SELECT k.code, c.name AS client, k.ends_on, k.monthly_fee AS "
            "monthly_fee_cents FROM contract k JOIN client c ON c.id = k.client WHERE "
            "k.status IN ('active','expiring') AND k.ends_on <= :until ORDER BY "
            "k.ends_on "
        ),
        params=("until",),
    )
)
