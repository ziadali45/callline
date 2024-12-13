"""Report declarations: finance."""

from callline.reports_engine import report

report(
    "budget_window",
    "finance",
    "Budgets covering a date",
    (
        "SELECT name, amount AS amount_cents, owner FROM budget WHERE status IN "
        "('approved','active') AND period_start <= :on_date AND period_end >= "
        ":on_date ORDER BY amount_cents DESC "
    ),
)

