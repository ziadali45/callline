"""scheduling audit reports: status ledgers, dimensions, numeric profiles, horizons."""

from callline.reports_engine import report

report(
    "shift_status_ledger_audit",
    "scheduling",
    "shift records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "shift),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(planned_break_minutes),0) AS "
        "total_planned_break_minutes, COALESCE(MAX(planned_break_minutes),0) AS "
        "max_planned_break_minutes FROM shift GROUP BY status ORDER BY records DESC, status "
    ),
)

report(
    "shift_numeric_profile_audit",
    "scheduling",
    "shift numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(planned_break_minutes),0) AS "
        "total_planned_break_minutes, COALESCE(SUM(planned_break_minutes),0) * 10 / COUNT(*) AS "
        "avg_planned_break_minutes_x10, MIN(planned_break_minutes) AS "
        "min_planned_break_minutes, MAX(planned_break_minutes) AS max_planned_break_minutes "
        "FROM shift GROUP BY status ORDER BY status "
    ),
)

report(
    "shift_starts_at_horizon_audit",
    "scheduling",
    "shift starts at horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(starts_at) < date(:as_of)) AS "
        "before_as_of, SUM(date(starts_at) = date(:as_of)) AS on_as_of, SUM(date(starts_at) > "
        "date(:as_of) AND date(starts_at) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(starts_at) > date(:as_of, '+7 days')) AS later, MIN(date(starts_at)) AS "
        "earliest, MAX(date(starts_at)) AS latest FROM shift GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "shift_reference_audit",
    "scheduling",
    "shift reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS agent_code, r0.status AS "
        "agent_status, r1.code AS queue_code, r1.status AS queue_status, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM shift),1) AS share_bp FROM shift t LEFT JOIN agent r0 ON "
        "r0.id = t.agent LEFT JOIN queue r1 ON r1.id = t.queue GROUP BY t.status, r0.code, "
        "r0.status, r1.code, r1.status ORDER BY records DESC, t.status "
    ),
)

report(
    "shift_swap_status_ledger_audit",
    "scheduling",
    "shift swap records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "shift_swap),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes FROM shift_swap GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "shift_swap_by_reason_audit",
    "scheduling",
    "shift swap records by reason and status",
    (
        "SELECT reason AS reason, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM shift_swap),1) AS share_bp FROM shift_swap GROUP BY reason, status ORDER "
        "BY records DESC, reason, status "
    ),
)

report(
    "shift_swap_reference_audit",
    "scheduling",
    "shift swap reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS shift_code, r0.status AS "
        "shift_status, r1.code AS requester_code, r1.status AS requester_status, r2.code AS "
        "cover_code, r2.status AS cover_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "shift_swap),1) AS share_bp FROM shift_swap t LEFT JOIN shift r0 ON r0.id = t.shift "
        "LEFT JOIN agent r1 ON r1.id = t.requester LEFT JOIN agent r2 ON r2.id = t.cover GROUP "
        "BY t.status, r0.code, r0.status, r1.code, r1.status, r2.code, r2.status ORDER BY "
        "records DESC, t.status "
    ),
)

report(
    "absence_status_ledger_audit",
    "scheduling",
    "absence records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "absence),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes FROM absence GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "absence_by_kind_audit",
    "scheduling",
    "absence records by kind and status",
    (
        "SELECT kind AS kind, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM absence),1) AS share_bp FROM absence GROUP BY kind, status ORDER BY "
        "records DESC, kind, status "
    ),
)

report(
    "absence_absence_date_horizon_audit",
    "scheduling",
    "absence absence date horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(absence_date) < date(:as_of)) AS "
        "before_as_of, SUM(date(absence_date) = date(:as_of)) AS on_as_of, "
        "SUM(date(absence_date) > date(:as_of) AND date(absence_date) <= date(:as_of, '+7 "
        "days')) AS within_week, SUM(date(absence_date) > date(:as_of, '+7 days')) AS later, "
        "MIN(date(absence_date)) AS earliest, MAX(date(absence_date)) AS latest FROM absence "
        "GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "absence_reference_audit",
    "scheduling",
    "absence reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS agent_code, r0.status AS "
        "agent_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM absence),1) AS share_bp "
        "FROM absence t LEFT JOIN agent r0 ON r0.id = t.agent GROUP BY t.status, r0.code, "
        "r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "leave_request_status_ledger_audit",
    "scheduling",
    "leave request records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "leave_request),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(days),0) AS total_days, "
        "COALESCE(MAX(days),0) AS max_days FROM leave_request GROUP BY status ORDER BY records "
        "DESC, status "
    ),
)

report(
    "leave_request_by_kind_audit",
    "scheduling",
    "leave request records by kind and status",
    (
        "SELECT kind AS kind, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM leave_request),1) AS share_bp, COALESCE(SUM(days),0) AS total_days, "
        "COALESCE(MAX(days),0) AS max_days FROM leave_request GROUP BY kind, status ORDER BY "
        "records DESC, kind, status "
    ),
)

report(
    "leave_request_numeric_profile_audit",
    "scheduling",
    "leave request numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(days),0) AS total_days, "
        "COALESCE(SUM(days),0) * 10 / COUNT(*) AS avg_days_x10, MIN(days) AS min_days, "
        "MAX(days) AS max_days FROM leave_request GROUP BY status ORDER BY status "
    ),
)

report(
    "leave_request_starts_on_horizon_audit",
    "scheduling",
    "leave request starts on horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(starts_on) < date(:as_of)) AS "
        "before_as_of, SUM(date(starts_on) = date(:as_of)) AS on_as_of, SUM(date(starts_on) > "
        "date(:as_of) AND date(starts_on) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(starts_on) > date(:as_of, '+7 days')) AS later, MIN(date(starts_on)) AS "
        "earliest, MAX(date(starts_on)) AS latest FROM leave_request GROUP BY status ORDER BY "
        "status "
    ),
    alert=("before_as_of", 0),
)

report(
    "leave_request_reference_audit",
    "scheduling",
    "leave request reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS agent_code, r0.status AS "
        "agent_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM leave_request),1) AS "
        "share_bp FROM leave_request t LEFT JOIN agent r0 ON r0.id = t.agent GROUP BY t.status, "
        "r0.code, r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "overtime_request_status_ledger_audit",
    "scheduling",
    "overtime request records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "overtime_request),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(hours),0) AS total_hours, "
        "COALESCE(MAX(hours),0) AS max_hours, COALESCE(SUM(rate_multiplier_pct),0) AS "
        "total_rate_multiplier_pct, COALESCE(MAX(rate_multiplier_pct),0) AS "
        "max_rate_multiplier_pct FROM overtime_request GROUP BY status ORDER BY records DESC, "
        "status "
    ),
)

report(
    "overtime_request_by_reason_audit",
    "scheduling",
    "overtime request records by reason and status",
    (
        "SELECT reason AS reason, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM overtime_request),1) AS share_bp, COALESCE(SUM(hours),0) AS total_hours, "
        "COALESCE(MAX(hours),0) AS max_hours, COALESCE(SUM(rate_multiplier_pct),0) AS "
        "total_rate_multiplier_pct, COALESCE(MAX(rate_multiplier_pct),0) AS "
        "max_rate_multiplier_pct FROM overtime_request GROUP BY reason, status ORDER BY records "
        "DESC, reason, status "
    ),
)

report(
    "overtime_request_numeric_profile_audit",
    "scheduling",
    "overtime request numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(hours),0) AS total_hours, "
        "COALESCE(SUM(hours),0) * 10 / COUNT(*) AS avg_hours_x10, MIN(hours) AS min_hours, "
        "MAX(hours) AS max_hours, COALESCE(SUM(rate_multiplier_pct),0) AS "
        "total_rate_multiplier_pct, COALESCE(SUM(rate_multiplier_pct),0) * 10 / COUNT(*) AS "
        "avg_rate_multiplier_pct_x10, MIN(rate_multiplier_pct) AS min_rate_multiplier_pct, "
        "MAX(rate_multiplier_pct) AS max_rate_multiplier_pct FROM overtime_request GROUP BY "
        "status ORDER BY status "
    ),
)

report(
    "overtime_request_work_date_horizon_audit",
    "scheduling",
    "overtime request work date horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(work_date) < date(:as_of)) AS "
        "before_as_of, SUM(date(work_date) = date(:as_of)) AS on_as_of, SUM(date(work_date) > "
        "date(:as_of) AND date(work_date) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(work_date) > date(:as_of, '+7 days')) AS later, MIN(date(work_date)) AS "
        "earliest, MAX(date(work_date)) AS latest FROM overtime_request GROUP BY status ORDER "
        "BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "overtime_request_reference_audit",
    "scheduling",
    "overtime request reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS agent_code, r0.status AS "
        "agent_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM overtime_request),1) AS "
        "share_bp FROM overtime_request t LEFT JOIN agent r0 ON r0.id = t.agent GROUP BY "
        "t.status, r0.code, r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "holiday_status_ledger_audit",
    "scheduling",
    "holiday records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "holiday),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes FROM holiday GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "holiday_by_name_audit",
    "scheduling",
    "holiday records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM holiday),1) AS share_bp FROM holiday GROUP BY name, status ORDER BY "
        "records DESC, name, status "
    ),
)

report(
    "holiday_holiday_date_horizon_audit",
    "scheduling",
    "holiday holiday date horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(holiday_date) < date(:as_of)) AS "
        "before_as_of, SUM(date(holiday_date) = date(:as_of)) AS on_as_of, "
        "SUM(date(holiday_date) > date(:as_of) AND date(holiday_date) <= date(:as_of, '+7 "
        "days')) AS within_week, SUM(date(holiday_date) > date(:as_of, '+7 days')) AS later, "
        "MIN(date(holiday_date)) AS earliest, MAX(date(holiday_date)) AS latest FROM holiday "
        "GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "holiday_reference_audit",
    "scheduling",
    "holiday reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS site_code, r0.status AS "
        "site_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM holiday),1) AS share_bp FROM "
        "holiday t LEFT JOIN site r0 ON r0.id = t.site GROUP BY t.status, r0.code, r0.status "
        "ORDER BY records DESC, t.status "
    ),
)
