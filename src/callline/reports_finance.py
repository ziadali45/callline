"""Report declarations: finance."""

from callline.reports_engine import declare
from callline.specs import ReportSpec

declare(
    ReportSpec(
        name="budgets_by_status",
        group="finance",
        title="Budgets by status",
        sql=(
            "SELECT status, COUNT(*) AS budgets, SUM(amount) AS amount_cents FROM "
            "budget GROUP BY status ORDER BY status "
        ),
    )
)

declare(
    ReportSpec(
        name="expenses_by_category",
        group="finance",
        title="Approved expenses by category",
        sql=(
            "SELECT category, COUNT(*) AS claims, SUM(amount) AS amount_cents FROM "
            "expense_claim WHERE status IN ('approved','paid') GROUP BY category "
            "ORDER BY amount_cents DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="payroll_totals",
        group="finance",
        title="Payroll runs by status",
        sql=(
            "SELECT status, COUNT(*) AS runs, SUM(gross_total) AS gross_cents, "
            "SUM(headcount) AS headcount FROM payroll_run GROUP BY status ORDER BY "
            "status "
        ),
    )
)

declare(
    ReportSpec(
        name="timesheet_hours_by_agent",
        group="finance",
        title="Timesheet hours by agent",
        sql=(
            "SELECT a.name AS agent, SUM(t.regular_hours) AS regular, "
            "SUM(t.overtime_hours) AS overtime FROM timesheet t JOIN agent a ON a.id "
            "= t.agent WHERE t.status IN ('approved','paid') GROUP BY a.name ORDER BY "
            "overtime DESC "
        ),
        alert_column="overtime",
        alert_above=40,
    )
)

declare(
    ReportSpec(
        name="bonuses_by_agent",
        group="finance",
        title="Bonuses by agent",
        sql=(
            "SELECT a.name AS agent, COUNT(*) AS awards, SUM(b.amount) AS "
            "amount_cents FROM bonus_award b JOIN agent a ON a.id = b.agent WHERE "
            "b.status IN ('approved','paid') GROUP BY a.name ORDER BY amount_cents "
            "DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="referral_funnel",
        group="finance",
        title="Referrals by status",
        sql=(
            "SELECT status, COUNT(*) AS referrals, SUM(bonus) AS bonus_cents FROM "
            "referral GROUP BY status ORDER BY referrals DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="expense_claims_pending",
        group="finance",
        title="Pending expense claims",
        sql=(
            "SELECT e.code, a.name AS agent, e.category, e.amount AS amount_cents, "
            "e.incurred_on FROM expense_claim e JOIN agent a ON a.id = e.agent WHERE "
            "e.status = 'submitted' ORDER BY e.incurred_on "
        ),
        alert_column="amount_cents",
        alert_above=0,
    )
)

declare(
    ReportSpec(
        name="budget_window",
        group="finance",
        title="Budgets covering a date",
        sql=(
            "SELECT name, amount AS amount_cents, owner FROM budget WHERE status IN "
            "('approved','active') AND period_start <= :on_date AND period_end >= "
            ":on_date ORDER BY amount_cents DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="payroll_by_period",
        group="finance",
        title="Payroll totals by period",
        sql=(
            "SELECT period_start, COUNT(*) AS runs, SUM(gross_total) AS "
            "gross_cents, SUM(headcount) AS headcount FROM payroll_run GROUP BY "
            "period_start ORDER BY period_start "
        ),
    )
)

declare(
    ReportSpec(
        name="budgets_by_owner",
        group="finance",
        title="Budget allocation by owner",
        sql=(
            "SELECT owner, COUNT(*) AS budgets, SUM(amount) AS amount_cents FROM "
            "budget WHERE status IN ('approved','active') GROUP BY owner ORDER BY "
            "amount_cents DESC "
        ),
    )
)
