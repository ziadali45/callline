"""finance dependent and parent-context audit reports."""

from callline.reports_engine import report

report(
    "expense_claim_parent_context_audit",
    "finance",
    "expense claim records in agent context",
    (
        "SELECT p.code AS agent_code, p.status AS agent_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM expense_claim),1) AS share_bp, "
        "COALESCE(SUM(t.amount),0) AS total_amount, COALESCE(MAX(t.amount),0) AS max_amount "
        "FROM expense_claim t LEFT JOIN agent p ON p.id = t.agent GROUP BY p.code, p.status, "
        "t.status ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "timesheet_parent_context_audit",
    "finance",
    "timesheet records in agent context",
    (
        "SELECT p.code AS agent_code, p.status AS agent_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM timesheet),1) AS share_bp, "
        "COALESCE(SUM(t.regular_hours),0) AS total_regular_hours, "
        "COALESCE(MAX(t.regular_hours),0) AS max_regular_hours, "
        "COALESCE(SUM(t.overtime_hours),0) AS total_overtime_hours, "
        "COALESCE(MAX(t.overtime_hours),0) AS max_overtime_hours FROM timesheet t LEFT JOIN "
        "agent p ON p.id = t.agent GROUP BY p.code, p.status, t.status ORDER BY records DESC, "
        "p.code, t.status "
    ),
)

report(
    "bonus_award_parent_context_audit",
    "finance",
    "bonus award records in agent context",
    (
        "SELECT p.code AS agent_code, p.status AS agent_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM bonus_award),1) AS share_bp, "
        "COALESCE(SUM(t.amount),0) AS total_amount, COALESCE(MAX(t.amount),0) AS max_amount "
        "FROM bonus_award t LEFT JOIN agent p ON p.id = t.agent GROUP BY p.code, p.status, "
        "t.status ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "referral_parent_context_audit",
    "finance",
    "referral records in agent context",
    (
        "SELECT p.code AS referrer_code, p.status AS referrer_status, t.status AS status, "
        "COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM referral),1) AS "
        "share_bp, COALESCE(SUM(t.bonus),0) AS total_bonus, COALESCE(MAX(t.bonus),0) AS "
        "max_bonus FROM referral t LEFT JOIN agent p ON p.id = t.referrer GROUP BY p.code, "
        "p.status, t.status ORDER BY records DESC, p.code, t.status "
    ),
)
