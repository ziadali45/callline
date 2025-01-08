"""workforce audit reports: status ledgers, dimensions, numeric profiles, horizons."""

from callline.reports_engine import report

report(
    "forecast_status_ledger_audit",
    "workforce",
    "forecast records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "forecast),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(expected_contacts),0) AS "
        "total_expected_contacts, COALESCE(MAX(expected_contacts),0) AS max_expected_contacts, "
        "COALESCE(SUM(expected_aht_seconds),0) AS total_expected_aht_seconds, "
        "COALESCE(MAX(expected_aht_seconds),0) AS max_expected_aht_seconds FROM forecast GROUP "
        "BY status ORDER BY records DESC, status "
    ),
)

report(
    "forecast_by_interval_start_audit",
    "workforce",
    "forecast records by interval start and status",
    (
        "SELECT interval_start AS interval_start, status, COUNT(*) AS records, COUNT(*) * 10000 "
        "/ MAX((SELECT COUNT(*) FROM forecast),1) AS share_bp, "
        "COALESCE(SUM(expected_contacts),0) AS total_expected_contacts, "
        "COALESCE(MAX(expected_contacts),0) AS max_expected_contacts, "
        "COALESCE(SUM(expected_aht_seconds),0) AS total_expected_aht_seconds, "
        "COALESCE(MAX(expected_aht_seconds),0) AS max_expected_aht_seconds FROM forecast GROUP "
        "BY interval_start, status ORDER BY records DESC, interval_start, status "
    ),
)

report(
    "forecast_numeric_profile_audit",
    "workforce",
    "forecast numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(expected_contacts),0) AS "
        "total_expected_contacts, COALESCE(SUM(expected_contacts),0) * 10 / COUNT(*) AS "
        "avg_expected_contacts_x10, MIN(expected_contacts) AS min_expected_contacts, "
        "MAX(expected_contacts) AS max_expected_contacts, COALESCE(SUM(expected_aht_seconds),0) "
        "AS total_expected_aht_seconds, COALESCE(SUM(expected_aht_seconds),0) * 10 / COUNT(*) "
        "AS avg_expected_aht_seconds_x10, MIN(expected_aht_seconds) AS "
        "min_expected_aht_seconds, MAX(expected_aht_seconds) AS max_expected_aht_seconds FROM "
        "forecast GROUP BY status ORDER BY status "
    ),
)

report(
    "forecast_forecast_date_horizon_audit",
    "workforce",
    "forecast forecast date horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(forecast_date) < date(:as_of)) AS "
        "before_as_of, SUM(date(forecast_date) = date(:as_of)) AS on_as_of, "
        "SUM(date(forecast_date) > date(:as_of) AND date(forecast_date) <= date(:as_of, '+7 "
        "days')) AS within_week, SUM(date(forecast_date) > date(:as_of, '+7 days')) AS later, "
        "MIN(date(forecast_date)) AS earliest, MAX(date(forecast_date)) AS latest FROM forecast "
        "GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "forecast_reference_audit",
    "workforce",
    "forecast reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS queue_code, r0.status AS "
        "queue_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM forecast),1) AS share_bp "
        "FROM forecast t LEFT JOIN queue r0 ON r0.id = t.queue GROUP BY t.status, r0.code, "
        "r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "staffing_plan_status_ledger_audit",
    "workforce",
    "staffing plan records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "staffing_plan),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(required_agents),0) AS "
        "total_required_agents, COALESCE(MAX(required_agents),0) AS max_required_agents, "
        "COALESCE(SUM(planned_agents),0) AS total_planned_agents, "
        "COALESCE(MAX(planned_agents),0) AS max_planned_agents, COALESCE(SUM(shrinkage_pct),0) "
        "AS total_shrinkage_pct, COALESCE(MAX(shrinkage_pct),0) AS max_shrinkage_pct FROM "
        "staffing_plan GROUP BY status ORDER BY records DESC, status "
    ),
)

report(
    "staffing_plan_numeric_profile_audit",
    "workforce",
    "staffing plan numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(required_agents),0) AS "
        "total_required_agents, COALESCE(SUM(required_agents),0) * 10 / COUNT(*) AS "
        "avg_required_agents_x10, MIN(required_agents) AS min_required_agents, "
        "MAX(required_agents) AS max_required_agents, COALESCE(SUM(planned_agents),0) AS "
        "total_planned_agents, COALESCE(SUM(planned_agents),0) * 10 / COUNT(*) AS "
        "avg_planned_agents_x10, MIN(planned_agents) AS min_planned_agents, MAX(planned_agents) "
        "AS max_planned_agents, COALESCE(SUM(shrinkage_pct),0) AS total_shrinkage_pct, "
        "COALESCE(SUM(shrinkage_pct),0) * 10 / COUNT(*) AS avg_shrinkage_pct_x10, "
        "MIN(shrinkage_pct) AS min_shrinkage_pct, MAX(shrinkage_pct) AS max_shrinkage_pct FROM "
        "staffing_plan GROUP BY status ORDER BY status "
    ),
)

report(
    "staffing_plan_plan_date_horizon_audit",
    "workforce",
    "staffing plan plan date horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(plan_date) < date(:as_of)) AS "
        "before_as_of, SUM(date(plan_date) = date(:as_of)) AS on_as_of, SUM(date(plan_date) > "
        "date(:as_of) AND date(plan_date) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(plan_date) > date(:as_of, '+7 days')) AS later, MIN(date(plan_date)) AS "
        "earliest, MAX(date(plan_date)) AS latest FROM staffing_plan GROUP BY status ORDER BY "
        "status "
    ),
    alert=("before_as_of", 0),
)

report(
    "staffing_plan_reference_audit",
    "workforce",
    "staffing plan reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS queue_code, r0.status AS "
        "queue_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM staffing_plan),1) AS "
        "share_bp FROM staffing_plan t LEFT JOIN queue r0 ON r0.id = t.queue GROUP BY t.status, "
        "r0.code, r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "adherence_event_status_ledger_audit",
    "workforce",
    "adherence event records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "adherence_event),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(minutes),0) AS "
        "total_minutes, COALESCE(MAX(minutes),0) AS max_minutes FROM adherence_event GROUP BY "
        "status ORDER BY records DESC, status "
    ),
)

report(
    "adherence_event_by_kind_audit",
    "workforce",
    "adherence event records by kind and status",
    (
        "SELECT kind AS kind, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM adherence_event),1) AS share_bp, COALESCE(SUM(minutes),0) AS "
        "total_minutes, COALESCE(MAX(minutes),0) AS max_minutes FROM adherence_event GROUP BY "
        "kind, status ORDER BY records DESC, kind, status "
    ),
)

report(
    "adherence_event_numeric_profile_audit",
    "workforce",
    "adherence event numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(minutes),0) AS total_minutes, "
        "COALESCE(SUM(minutes),0) * 10 / COUNT(*) AS avg_minutes_x10, MIN(minutes) AS "
        "min_minutes, MAX(minutes) AS max_minutes FROM adherence_event GROUP BY status ORDER BY "
        "status "
    ),
)

report(
    "adherence_event_occurred_at_horizon_audit",
    "workforce",
    "adherence event occurred at horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(occurred_at) < date(:as_of)) AS "
        "before_as_of, SUM(date(occurred_at) = date(:as_of)) AS on_as_of, SUM(date(occurred_at) "
        "> date(:as_of) AND date(occurred_at) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(occurred_at) > date(:as_of, '+7 days')) AS later, MIN(date(occurred_at)) AS "
        "earliest, MAX(date(occurred_at)) AS latest FROM adherence_event GROUP BY status ORDER "
        "BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "adherence_event_reference_audit",
    "workforce",
    "adherence event reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS agent_code, r0.status AS "
        "agent_status, r1.code AS shift_code, r1.status AS shift_status, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM adherence_event),1) AS share_bp FROM adherence_event t LEFT "
        "JOIN agent r0 ON r0.id = t.agent LEFT JOIN shift r1 ON r1.id = t.shift GROUP BY "
        "t.status, r0.code, r0.status, r1.code, r1.status ORDER BY records DESC, t.status "
    ),
)

report(
    "aux_code_status_ledger_audit",
    "workforce",
    "aux code records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "aux_code),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(max_minutes),0) AS "
        "total_max_minutes, COALESCE(MAX(max_minutes),0) AS max_max_minutes FROM aux_code GROUP "
        "BY status ORDER BY records DESC, status "
    ),
)

report(
    "aux_code_by_name_audit",
    "workforce",
    "aux code records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM aux_code),1) AS share_bp, COALESCE(SUM(max_minutes),0) AS "
        "total_max_minutes, COALESCE(MAX(max_minutes),0) AS max_max_minutes FROM aux_code GROUP "
        "BY name, status ORDER BY records DESC, name, status "
    ),
)

report(
    "aux_code_numeric_profile_audit",
    "workforce",
    "aux code numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(max_minutes),0) AS total_max_minutes, "
        "COALESCE(SUM(max_minutes),0) * 10 / COUNT(*) AS avg_max_minutes_x10, MIN(max_minutes) "
        "AS min_max_minutes, MAX(max_minutes) AS max_max_minutes FROM aux_code GROUP BY status "
        "ORDER BY status "
    ),
)

report(
    "break_entry_status_ledger_audit",
    "workforce",
    "break entry records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "break_entry),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(minutes),0) AS "
        "total_minutes, COALESCE(MAX(minutes),0) AS max_minutes FROM break_entry GROUP BY "
        "status ORDER BY records DESC, status "
    ),
)

report(
    "break_entry_numeric_profile_audit",
    "workforce",
    "break entry numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(minutes),0) AS total_minutes, "
        "COALESCE(SUM(minutes),0) * 10 / COUNT(*) AS avg_minutes_x10, MIN(minutes) AS "
        "min_minutes, MAX(minutes) AS max_minutes FROM break_entry GROUP BY status ORDER BY "
        "status "
    ),
)

report(
    "break_entry_started_at_horizon_audit",
    "workforce",
    "break entry started at horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(started_at) < date(:as_of)) AS "
        "before_as_of, SUM(date(started_at) = date(:as_of)) AS on_as_of, SUM(date(started_at) > "
        "date(:as_of) AND date(started_at) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(started_at) > date(:as_of, '+7 days')) AS later, MIN(date(started_at)) AS "
        "earliest, MAX(date(started_at)) AS latest FROM break_entry GROUP BY status ORDER BY "
        "status "
    ),
    alert=("before_as_of", 0),
)

report(
    "break_entry_reference_audit",
    "workforce",
    "break entry reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS agent_code, r0.status AS "
        "agent_status, r1.code AS aux_code_code, r1.status AS aux_code_status, COUNT(*) * 10000 "
        "/ MAX((SELECT COUNT(*) FROM break_entry),1) AS share_bp FROM break_entry t LEFT JOIN "
        "agent r0 ON r0.id = t.agent LEFT JOIN aux_code r1 ON r1.id = t.aux_code GROUP BY "
        "t.status, r0.code, r0.status, r1.code, r1.status ORDER BY records DESC, t.status "
    ),
)

report(
    "service_snapshot_status_ledger_audit",
    "workforce",
    "service snapshot records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "service_snapshot),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(offered),0) AS "
        "total_offered, COALESCE(MAX(offered),0) AS max_offered, COALESCE(SUM(answered),0) AS "
        "total_answered, COALESCE(MAX(answered),0) AS max_answered, COALESCE(SUM(abandoned),0) "
        "AS total_abandoned, COALESCE(MAX(abandoned),0) AS max_abandoned FROM service_snapshot "
        "GROUP BY status ORDER BY records DESC, status "
    ),
)

report(
    "service_snapshot_numeric_profile_audit",
    "workforce",
    "service snapshot numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(offered),0) AS total_offered, "
        "COALESCE(SUM(offered),0) * 10 / COUNT(*) AS avg_offered_x10, MIN(offered) AS "
        "min_offered, MAX(offered) AS max_offered, COALESCE(SUM(answered),0) AS total_answered, "
        "COALESCE(SUM(answered),0) * 10 / COUNT(*) AS avg_answered_x10, MIN(answered) AS "
        "min_answered, MAX(answered) AS max_answered, COALESCE(SUM(abandoned),0) AS "
        "total_abandoned, COALESCE(SUM(abandoned),0) * 10 / COUNT(*) AS avg_abandoned_x10, "
        "MIN(abandoned) AS min_abandoned, MAX(abandoned) AS max_abandoned FROM service_snapshot "
        "GROUP BY status ORDER BY status "
    ),
)

report(
    "service_snapshot_captured_at_horizon_audit",
    "workforce",
    "service snapshot captured at horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(captured_at) < date(:as_of)) AS "
        "before_as_of, SUM(date(captured_at) = date(:as_of)) AS on_as_of, SUM(date(captured_at) "
        "> date(:as_of) AND date(captured_at) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(captured_at) > date(:as_of, '+7 days')) AS later, MIN(date(captured_at)) AS "
        "earliest, MAX(date(captured_at)) AS latest FROM service_snapshot GROUP BY status ORDER "
        "BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "service_snapshot_reference_audit",
    "workforce",
    "service snapshot reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS queue_code, r0.status AS "
        "queue_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM service_snapshot),1) AS "
        "share_bp FROM service_snapshot t LEFT JOIN queue r0 ON r0.id = t.queue GROUP BY "
        "t.status, r0.code, r0.status ORDER BY records DESC, t.status "
    ),
)
