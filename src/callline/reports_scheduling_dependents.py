"""scheduling dependent and parent-context audit reports."""

from callline.reports_engine import report

report(
    "shift_dependents_audit",
    "scheduling",
    "shift dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, (SELECT COUNT(*) FROM shift_swap WHERE "
        "shift = t.id) AS shift_swap_records, (SELECT COUNT(*) FROM shift_swap WHERE shift = "
        "t.id AND status NOT IN ('completed','rejected')) AS shift_swap_open, (SELECT COUNT(*) "
        "FROM adherence_event WHERE shift = t.id) AS adherence_event_records, (SELECT COUNT(*) "
        "FROM adherence_event WHERE shift = t.id AND status NOT IN ('confirmed')) AS "
        "adherence_event_open, (SELECT COALESCE(SUM(minutes),0) FROM adherence_event WHERE "
        "shift = t.id) AS adherence_event_minutes_total FROM shift t GROUP BY t.status ORDER BY "
        "t.status "
    ),
)

report(
    "shift_parent_context_audit",
    "scheduling",
    "shift records in agent context",
    (
        "SELECT p.code AS agent_code, p.status AS agent_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM shift),1) AS share_bp, "
        "COALESCE(SUM(t.planned_break_minutes),0) AS total_planned_break_minutes, "
        "COALESCE(MAX(t.planned_break_minutes),0) AS max_planned_break_minutes FROM shift t "
        "LEFT JOIN agent p ON p.id = t.agent GROUP BY p.code, p.status, t.status ORDER BY "
        "records DESC, p.code, t.status "
    ),
)

report(
    "shift_swap_parent_context_audit",
    "scheduling",
    "shift swap records in shift context",
    (
        "SELECT p.code AS shift_code, p.status AS shift_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM shift_swap),1) AS share_bp FROM "
        "shift_swap t LEFT JOIN shift p ON p.id = t.shift GROUP BY p.code, p.status, t.status "
        "ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "absence_parent_context_audit",
    "scheduling",
    "absence records in agent context",
    (
        "SELECT p.code AS agent_code, p.status AS agent_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM absence),1) AS share_bp FROM "
        "absence t LEFT JOIN agent p ON p.id = t.agent GROUP BY p.code, p.status, t.status "
        "ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "leave_request_parent_context_audit",
    "scheduling",
    "leave request records in agent context",
    (
        "SELECT p.code AS agent_code, p.status AS agent_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM leave_request),1) AS share_bp, "
        "COALESCE(SUM(t.days),0) AS total_days, COALESCE(MAX(t.days),0) AS max_days FROM "
        "leave_request t LEFT JOIN agent p ON p.id = t.agent GROUP BY p.code, p.status, "
        "t.status ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "overtime_request_parent_context_audit",
    "scheduling",
    "overtime request records in agent context",
    (
        "SELECT p.code AS agent_code, p.status AS agent_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM overtime_request),1) AS "
        "share_bp, COALESCE(SUM(t.hours),0) AS total_hours, COALESCE(MAX(t.hours),0) AS "
        "max_hours, COALESCE(SUM(t.rate_multiplier_pct),0) AS total_rate_multiplier_pct, "
        "COALESCE(MAX(t.rate_multiplier_pct),0) AS max_rate_multiplier_pct FROM "
        "overtime_request t LEFT JOIN agent p ON p.id = t.agent GROUP BY p.code, p.status, "
        "t.status ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "holiday_parent_context_audit",
    "scheduling",
    "holiday records in site context",
    (
        "SELECT p.code AS site_code, p.status AS site_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM holiday),1) AS share_bp FROM "
        "holiday t LEFT JOIN site p ON p.id = t.site GROUP BY p.code, p.status, t.status ORDER "
        "BY records DESC, p.code, t.status "
    ),
)
