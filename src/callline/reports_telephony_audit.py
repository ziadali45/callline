"""telephony audit reports: status ledgers, dimensions, numeric profiles, horizons."""

from callline.reports_engine import report

report(
    "trunk_status_ledger_audit",
    "telephony",
    "trunk records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "trunk),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(channels),0) AS "
        "total_channels, COALESCE(MAX(channels),0) AS max_channels, "
        "COALESCE(SUM(monthly_cost),0) AS total_monthly_cost, COALESCE(MAX(monthly_cost),0) AS "
        "max_monthly_cost FROM trunk GROUP BY status ORDER BY records DESC, status "
    ),
)

report(
    "trunk_by_name_audit",
    "telephony",
    "trunk records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM trunk),1) AS share_bp, COALESCE(SUM(channels),0) AS total_channels, "
        "COALESCE(MAX(channels),0) AS max_channels, COALESCE(SUM(monthly_cost),0) AS "
        "total_monthly_cost, COALESCE(MAX(monthly_cost),0) AS max_monthly_cost FROM trunk GROUP "
        "BY name, status ORDER BY records DESC, name, status "
    ),
)

report(
    "trunk_numeric_profile_audit",
    "telephony",
    "trunk numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(channels),0) AS total_channels, "
        "COALESCE(SUM(channels),0) * 10 / COUNT(*) AS avg_channels_x10, MIN(channels) AS "
        "min_channels, MAX(channels) AS max_channels, COALESCE(SUM(monthly_cost),0) AS "
        "total_monthly_cost, COALESCE(SUM(monthly_cost),0) * 10 / COUNT(*) AS "
        "avg_monthly_cost_x10, MIN(monthly_cost) AS min_monthly_cost, MAX(monthly_cost) AS "
        "max_monthly_cost FROM trunk GROUP BY status ORDER BY status "
    ),
)

report(
    "trunk_reference_audit",
    "telephony",
    "trunk reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS site_code, r0.status AS "
        "site_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM trunk),1) AS share_bp FROM "
        "trunk t LEFT JOIN site r0 ON r0.id = t.site GROUP BY t.status, r0.code, r0.status "
        "ORDER BY records DESC, t.status "
    ),
)

report(
    "extension_status_ledger_audit",
    "telephony",
    "extension records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "extension),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes FROM extension GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "extension_by_number_audit",
    "telephony",
    "extension records by number and status",
    (
        "SELECT number AS number, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM extension),1) AS share_bp FROM extension GROUP BY number, status ORDER "
        "BY records DESC, number, status "
    ),
)

report(
    "extension_reference_audit",
    "telephony",
    "extension reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS agent_code, r0.status AS "
        "agent_status, r1.code AS queue_code, r1.status AS queue_status, r2.code AS site_code, "
        "r2.status AS site_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM extension),1) "
        "AS share_bp FROM extension t LEFT JOIN agent r0 ON r0.id = t.agent LEFT JOIN queue r1 "
        "ON r1.id = t.queue LEFT JOIN site r2 ON r2.id = t.site GROUP BY t.status, r0.code, "
        "r0.status, r1.code, r1.status, r2.code, r2.status ORDER BY records DESC, t.status "
    ),
)

report(
    "ivr_flow_status_ledger_audit",
    "telephony",
    "ivr flow records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "ivr_flow),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(version),0) AS "
        "total_version, COALESCE(MAX(version),0) AS max_version FROM ivr_flow GROUP BY status "
        "ORDER BY records DESC, status "
    ),
)

report(
    "ivr_flow_by_name_audit",
    "telephony",
    "ivr flow records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM ivr_flow),1) AS share_bp, COALESCE(SUM(version),0) AS total_version, "
        "COALESCE(MAX(version),0) AS max_version FROM ivr_flow GROUP BY name, status ORDER BY "
        "records DESC, name, status "
    ),
)

report(
    "ivr_flow_numeric_profile_audit",
    "telephony",
    "ivr flow numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(version),0) AS total_version, "
        "COALESCE(SUM(version),0) * 10 / COUNT(*) AS avg_version_x10, MIN(version) AS "
        "min_version, MAX(version) AS max_version FROM ivr_flow GROUP BY status ORDER BY status "
    ),
)

report(
    "ivr_flow_reference_audit",
    "telephony",
    "ivr flow reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS queue_code, r0.status AS "
        "queue_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM ivr_flow),1) AS share_bp "
        "FROM ivr_flow t LEFT JOIN queue r0 ON r0.id = t.queue GROUP BY t.status, r0.code, "
        "r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "ivr_node_status_ledger_audit",
    "telephony",
    "ivr node records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "ivr_node),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes FROM ivr_node GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "ivr_node_by_name_audit",
    "telephony",
    "ivr node records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM ivr_node),1) AS share_bp FROM ivr_node GROUP BY name, status ORDER BY "
        "records DESC, name, status "
    ),
)

report(
    "ivr_node_reference_audit",
    "telephony",
    "ivr node reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS flow_code, r0.status AS "
        "flow_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM ivr_node),1) AS share_bp "
        "FROM ivr_node t LEFT JOIN ivr_flow r0 ON r0.id = t.flow GROUP BY t.status, r0.code, "
        "r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "recording_status_ledger_audit",
    "telephony",
    "recording records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "recording),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(duration_seconds),0) AS "
        "total_duration_seconds, COALESCE(MAX(duration_seconds),0) AS max_duration_seconds FROM "
        "recording GROUP BY status ORDER BY records DESC, status "
    ),
)

report(
    "recording_by_storage_ref_audit",
    "telephony",
    "recording records by storage ref and status",
    (
        "SELECT storage_ref AS storage_ref, status, COUNT(*) AS records, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM recording),1) AS share_bp, COALESCE(SUM(duration_seconds),0) "
        "AS total_duration_seconds, COALESCE(MAX(duration_seconds),0) AS max_duration_seconds "
        "FROM recording GROUP BY storage_ref, status ORDER BY records DESC, storage_ref, status "
    ),
)

report(
    "recording_numeric_profile_audit",
    "telephony",
    "recording numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(duration_seconds),0) AS "
        "total_duration_seconds, COALESCE(SUM(duration_seconds),0) * 10 / COUNT(*) AS "
        "avg_duration_seconds_x10, MIN(duration_seconds) AS min_duration_seconds, "
        "MAX(duration_seconds) AS max_duration_seconds FROM recording GROUP BY status ORDER BY "
        "status "
    ),
)

report(
    "recording_recorded_at_horizon_audit",
    "telephony",
    "recording recorded at horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(recorded_at) < date(:as_of)) AS "
        "before_as_of, SUM(date(recorded_at) = date(:as_of)) AS on_as_of, SUM(date(recorded_at) "
        "> date(:as_of) AND date(recorded_at) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(recorded_at) > date(:as_of, '+7 days')) AS later, MIN(date(recorded_at)) AS "
        "earliest, MAX(date(recorded_at)) AS latest FROM recording GROUP BY status ORDER BY "
        "status "
    ),
    alert=("before_as_of", 0),
)

report(
    "recording_reference_audit",
    "telephony",
    "recording reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS call_code, r0.status AS "
        "call_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM recording),1) AS share_bp "
        "FROM recording t LEFT JOIN call r0 ON r0.id = t.call GROUP BY t.status, r0.code, "
        "r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "retention_policy_status_ledger_audit",
    "telephony",
    "retention policy records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "retention_policy),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(retain_days),0) AS "
        "total_retain_days, COALESCE(MAX(retain_days),0) AS max_retain_days FROM "
        "retention_policy GROUP BY status ORDER BY records DESC, status "
    ),
)

report(
    "retention_policy_by_name_audit",
    "telephony",
    "retention policy records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM retention_policy),1) AS share_bp, COALESCE(SUM(retain_days),0) AS "
        "total_retain_days, COALESCE(MAX(retain_days),0) AS max_retain_days FROM "
        "retention_policy GROUP BY name, status ORDER BY records DESC, name, status "
    ),
)

report(
    "retention_policy_numeric_profile_audit",
    "telephony",
    "retention policy numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(retain_days),0) AS total_retain_days, "
        "COALESCE(SUM(retain_days),0) * 10 / COUNT(*) AS avg_retain_days_x10, MIN(retain_days) "
        "AS min_retain_days, MAX(retain_days) AS max_retain_days FROM retention_policy GROUP BY "
        "status ORDER BY status "
    ),
)
