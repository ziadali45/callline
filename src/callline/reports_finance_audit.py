"""finance audit reports: status ledgers, dimensions, numeric profiles, horizons."""

from callline.reports_engine import report

report(
    "budget_status_ledger_audit",
    "finance",
    "budget records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "budget),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(amount),0) AS total_amount, "
        "COALESCE(MAX(amount),0) AS max_amount FROM budget GROUP BY status ORDER BY records "
        "DESC, status "
    ),
)

report(
    "budget_by_name_audit",
    "finance",
    "budget records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM budget),1) AS share_bp, COALESCE(SUM(amount),0) AS total_amount, "
        "COALESCE(MAX(amount),0) AS max_amount FROM budget GROUP BY name, status ORDER BY "
        "records DESC, name, status "
    ),
)

report(
    "budget_numeric_profile_audit",
    "finance",
    "budget numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(amount),0) AS total_amount, "
        "COALESCE(SUM(amount),0) * 10 / COUNT(*) AS avg_amount_x10, MIN(amount) AS min_amount, "
        "MAX(amount) AS max_amount FROM budget GROUP BY status ORDER BY status "
    ),
)

report(
    "budget_period_start_horizon_audit",
    "finance",
    "budget period start horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(period_start) < date(:as_of)) AS "
        "before_as_of, SUM(date(period_start) = date(:as_of)) AS on_as_of, "
        "SUM(date(period_start) > date(:as_of) AND date(period_start) <= date(:as_of, '+7 "
        "days')) AS within_week, SUM(date(period_start) > date(:as_of, '+7 days')) AS later, "
        "MIN(date(period_start)) AS earliest, MAX(date(period_start)) AS latest FROM budget "
        "GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "expense_claim_status_ledger_audit",
    "finance",
    "expense claim records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "expense_claim),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(amount),0) AS total_amount, "
        "COALESCE(MAX(amount),0) AS max_amount FROM expense_claim GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "expense_claim_by_category_audit",
    "finance",
    "expense claim records by category and status",
    (
        "SELECT category AS category, status, COUNT(*) AS records, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM expense_claim),1) AS share_bp, COALESCE(SUM(amount),0) AS "
        "total_amount, COALESCE(MAX(amount),0) AS max_amount FROM expense_claim GROUP BY "
        "category, status ORDER BY records DESC, category, status "
    ),
)

report(
    "expense_claim_numeric_profile_audit",
    "finance",
    "expense claim numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(amount),0) AS total_amount, "
        "COALESCE(SUM(amount),0) * 10 / COUNT(*) AS avg_amount_x10, MIN(amount) AS min_amount, "
        "MAX(amount) AS max_amount FROM expense_claim GROUP BY status ORDER BY status "
    ),
)

report(
    "expense_claim_incurred_on_horizon_audit",
    "finance",
    "expense claim incurred on horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(incurred_on) < date(:as_of)) AS "
        "before_as_of, SUM(date(incurred_on) = date(:as_of)) AS on_as_of, SUM(date(incurred_on) "
        "> date(:as_of) AND date(incurred_on) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(incurred_on) > date(:as_of, '+7 days')) AS later, MIN(date(incurred_on)) AS "
        "earliest, MAX(date(incurred_on)) AS latest FROM expense_claim GROUP BY status ORDER BY "
        "status "
    ),
    alert=("before_as_of", 0),
)

report(
    "expense_claim_reference_audit",
    "finance",
    "expense claim reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS agent_code, r0.status AS "
        "agent_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM expense_claim),1) AS "
        "share_bp FROM expense_claim t LEFT JOIN agent r0 ON r0.id = t.agent GROUP BY t.status, "
        "r0.code, r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "payroll_run_status_ledger_audit",
    "finance",
    "payroll run records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "payroll_run),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(gross_total),0) AS "
        "total_gross_total, COALESCE(MAX(gross_total),0) AS max_gross_total, "
        "COALESCE(SUM(headcount),0) AS total_headcount, COALESCE(MAX(headcount),0) AS "
        "max_headcount FROM payroll_run GROUP BY status ORDER BY records DESC, status "
    ),
)

report(
    "payroll_run_numeric_profile_audit",
    "finance",
    "payroll run numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(gross_total),0) AS total_gross_total, "
        "COALESCE(SUM(gross_total),0) * 10 / COUNT(*) AS avg_gross_total_x10, MIN(gross_total) "
        "AS min_gross_total, MAX(gross_total) AS max_gross_total, COALESCE(SUM(headcount),0) AS "
        "total_headcount, COALESCE(SUM(headcount),0) * 10 / COUNT(*) AS avg_headcount_x10, "
        "MIN(headcount) AS min_headcount, MAX(headcount) AS max_headcount FROM payroll_run "
        "GROUP BY status ORDER BY status "
    ),
)

report(
    "payroll_run_period_start_horizon_audit",
    "finance",
    "payroll run period start horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(period_start) < date(:as_of)) AS "
        "before_as_of, SUM(date(period_start) = date(:as_of)) AS on_as_of, "
        "SUM(date(period_start) > date(:as_of) AND date(period_start) <= date(:as_of, '+7 "
        "days')) AS within_week, SUM(date(period_start) > date(:as_of, '+7 days')) AS later, "
        "MIN(date(period_start)) AS earliest, MAX(date(period_start)) AS latest FROM "
        "payroll_run GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "timesheet_status_ledger_audit",
    "finance",
    "timesheet records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "timesheet),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(regular_hours),0) AS "
        "total_regular_hours, COALESCE(MAX(regular_hours),0) AS max_regular_hours, "
        "COALESCE(SUM(overtime_hours),0) AS total_overtime_hours, "
        "COALESCE(MAX(overtime_hours),0) AS max_overtime_hours FROM timesheet GROUP BY status "
        "ORDER BY records DESC, status "
    ),
)

report(
    "timesheet_numeric_profile_audit",
    "finance",
    "timesheet numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(regular_hours),0) AS "
        "total_regular_hours, COALESCE(SUM(regular_hours),0) * 10 / COUNT(*) AS "
        "avg_regular_hours_x10, MIN(regular_hours) AS min_regular_hours, MAX(regular_hours) AS "
        "max_regular_hours, COALESCE(SUM(overtime_hours),0) AS total_overtime_hours, "
        "COALESCE(SUM(overtime_hours),0) * 10 / COUNT(*) AS avg_overtime_hours_x10, "
        "MIN(overtime_hours) AS min_overtime_hours, MAX(overtime_hours) AS max_overtime_hours "
        "FROM timesheet GROUP BY status ORDER BY status "
    ),
)

report(
    "timesheet_period_start_horizon_audit",
    "finance",
    "timesheet period start horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(period_start) < date(:as_of)) AS "
        "before_as_of, SUM(date(period_start) = date(:as_of)) AS on_as_of, "
        "SUM(date(period_start) > date(:as_of) AND date(period_start) <= date(:as_of, '+7 "
        "days')) AS within_week, SUM(date(period_start) > date(:as_of, '+7 days')) AS later, "
        "MIN(date(period_start)) AS earliest, MAX(date(period_start)) AS latest FROM timesheet "
        "GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "timesheet_reference_audit",
    "finance",
    "timesheet reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS agent_code, r0.status AS "
        "agent_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM timesheet),1) AS share_bp "
        "FROM timesheet t LEFT JOIN agent r0 ON r0.id = t.agent GROUP BY t.status, r0.code, "
        "r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "bonus_award_status_ledger_audit",
    "finance",
    "bonus award records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "bonus_award),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(amount),0) AS total_amount, "
        "COALESCE(MAX(amount),0) AS max_amount FROM bonus_award GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "bonus_award_by_reason_audit",
    "finance",
    "bonus award records by reason and status",
    (
        "SELECT reason AS reason, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM bonus_award),1) AS share_bp, COALESCE(SUM(amount),0) AS total_amount, "
        "COALESCE(MAX(amount),0) AS max_amount FROM bonus_award GROUP BY reason, status ORDER "
        "BY records DESC, reason, status "
    ),
)

report(
    "bonus_award_numeric_profile_audit",
    "finance",
    "bonus award numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(amount),0) AS total_amount, "
        "COALESCE(SUM(amount),0) * 10 / COUNT(*) AS avg_amount_x10, MIN(amount) AS min_amount, "
        "MAX(amount) AS max_amount FROM bonus_award GROUP BY status ORDER BY status "
    ),
)

report(
    "bonus_award_awarded_on_horizon_audit",
    "finance",
    "bonus award awarded on horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(awarded_on) < date(:as_of)) AS "
        "before_as_of, SUM(date(awarded_on) = date(:as_of)) AS on_as_of, SUM(date(awarded_on) > "
        "date(:as_of) AND date(awarded_on) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(awarded_on) > date(:as_of, '+7 days')) AS later, MIN(date(awarded_on)) AS "
        "earliest, MAX(date(awarded_on)) AS latest FROM bonus_award GROUP BY status ORDER BY "
        "status "
    ),
    alert=("before_as_of", 0),
)

report(
    "bonus_award_reference_audit",
    "finance",
    "bonus award reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS agent_code, r0.status AS "
        "agent_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM bonus_award),1) AS share_bp "
        "FROM bonus_award t LEFT JOIN agent r0 ON r0.id = t.agent GROUP BY t.status, r0.code, "
        "r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "referral_status_ledger_audit",
    "finance",
    "referral records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "referral),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(bonus),0) AS total_bonus, "
        "COALESCE(MAX(bonus),0) AS max_bonus FROM referral GROUP BY status ORDER BY records "
        "DESC, status "
    ),
)

report(
    "referral_by_candidate_name_audit",
    "finance",
    "referral records by candidate name and status",
    (
        "SELECT candidate_name AS candidate_name, status, COUNT(*) AS records, COUNT(*) * 10000 "
        "/ MAX((SELECT COUNT(*) FROM referral),1) AS share_bp, COALESCE(SUM(bonus),0) AS "
        "total_bonus, COALESCE(MAX(bonus),0) AS max_bonus FROM referral GROUP BY "
        "candidate_name, status ORDER BY records DESC, candidate_name, status "
    ),
)

report(
    "referral_numeric_profile_audit",
    "finance",
    "referral numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(bonus),0) AS total_bonus, "
        "COALESCE(SUM(bonus),0) * 10 / COUNT(*) AS avg_bonus_x10, MIN(bonus) AS min_bonus, "
        "MAX(bonus) AS max_bonus FROM referral GROUP BY status ORDER BY status "
    ),
)

report(
    "referral_reference_audit",
    "finance",
    "referral reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS referrer_code, r0.status AS "
        "referrer_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM referral),1) AS share_bp "
        "FROM referral t LEFT JOIN agent r0 ON r0.id = t.referrer GROUP BY t.status, r0.code, "
        "r0.status ORDER BY records DESC, t.status "
    ),
)
