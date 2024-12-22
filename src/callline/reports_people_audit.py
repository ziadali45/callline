"""people audit reports: status ledgers, dimensions, numeric profiles, horizons."""

from callline.reports_engine import report

report(
    "agent_status_ledger_audit",
    "people",
    "agent records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "agent),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes FROM agent GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "agent_by_name_audit",
    "people",
    "agent records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM agent),1) AS share_bp FROM agent GROUP BY name, status ORDER BY records "
        "DESC, name, status "
    ),
)

report(
    "agent_hired_on_horizon_audit",
    "people",
    "agent hired on horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(hired_on) < date(:as_of)) AS "
        "before_as_of, SUM(date(hired_on) = date(:as_of)) AS on_as_of, SUM(date(hired_on) > "
        "date(:as_of) AND date(hired_on) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(hired_on) > date(:as_of, '+7 days')) AS later, MIN(date(hired_on)) AS "
        "earliest, MAX(date(hired_on)) AS latest FROM agent GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "agent_reference_audit",
    "people",
    "agent reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS site_code, r0.status AS "
        "site_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM agent),1) AS share_bp FROM "
        "agent t LEFT JOIN site r0 ON r0.id = t.site GROUP BY t.status, r0.code, r0.status "
        "ORDER BY records DESC, t.status "
    ),
)

report(
    "team_status_ledger_audit",
    "people",
    "team records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "team),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(max_size),0) AS "
        "total_max_size, COALESCE(MAX(max_size),0) AS max_max_size FROM team GROUP BY status "
        "ORDER BY records DESC, status "
    ),
)

report(
    "team_by_name_audit",
    "people",
    "team records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM team),1) AS share_bp, COALESCE(SUM(max_size),0) AS total_max_size, "
        "COALESCE(MAX(max_size),0) AS max_max_size FROM team GROUP BY name, status ORDER BY "
        "records DESC, name, status "
    ),
)

report(
    "team_numeric_profile_audit",
    "people",
    "team numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(max_size),0) AS total_max_size, "
        "COALESCE(SUM(max_size),0) * 10 / COUNT(*) AS avg_max_size_x10, MIN(max_size) AS "
        "min_max_size, MAX(max_size) AS max_max_size FROM team GROUP BY status ORDER BY status "
    ),
)

report(
    "team_reference_audit",
    "people",
    "team reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS queue_code, r0.status AS "
        "queue_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM team),1) AS share_bp FROM "
        "team t LEFT JOIN queue r0 ON r0.id = t.queue GROUP BY t.status, r0.code, r0.status "
        "ORDER BY records DESC, t.status "
    ),
)

report(
    "team_member_status_ledger_audit",
    "people",
    "team member records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "team_member),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes FROM team_member GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "team_member_by_role_audit",
    "people",
    "team member records by role and status",
    (
        "SELECT role AS role, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM team_member),1) AS share_bp FROM team_member GROUP BY role, status ORDER "
        "BY records DESC, role, status "
    ),
)

report(
    "team_member_joined_on_horizon_audit",
    "people",
    "team member joined on horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(joined_on) < date(:as_of)) AS "
        "before_as_of, SUM(date(joined_on) = date(:as_of)) AS on_as_of, SUM(date(joined_on) > "
        "date(:as_of) AND date(joined_on) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(joined_on) > date(:as_of, '+7 days')) AS later, MIN(date(joined_on)) AS "
        "earliest, MAX(date(joined_on)) AS latest FROM team_member GROUP BY status ORDER BY "
        "status "
    ),
    alert=("before_as_of", 0),
)

report(
    "team_member_reference_audit",
    "people",
    "team member reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS team_code, r0.status AS "
        "team_status, r1.code AS agent_code, r1.status AS agent_status, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM team_member),1) AS share_bp FROM team_member t LEFT JOIN "
        "team r0 ON r0.id = t.team LEFT JOIN agent r1 ON r1.id = t.agent GROUP BY t.status, "
        "r0.code, r0.status, r1.code, r1.status ORDER BY records DESC, t.status "
    ),
)

report(
    "agent_skill_status_ledger_audit",
    "people",
    "agent skill records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "agent_skill),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(level),0) AS total_level, "
        "COALESCE(MAX(level),0) AS max_level FROM agent_skill GROUP BY status ORDER BY records "
        "DESC, status "
    ),
)

report(
    "agent_skill_numeric_profile_audit",
    "people",
    "agent skill numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(level),0) AS total_level, "
        "COALESCE(SUM(level),0) * 10 / COUNT(*) AS avg_level_x10, MIN(level) AS min_level, "
        "MAX(level) AS max_level FROM agent_skill GROUP BY status ORDER BY status "
    ),
)

report(
    "agent_skill_certified_on_horizon_audit",
    "people",
    "agent skill certified on horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(certified_on) < date(:as_of)) AS "
        "before_as_of, SUM(date(certified_on) = date(:as_of)) AS on_as_of, "
        "SUM(date(certified_on) > date(:as_of) AND date(certified_on) <= date(:as_of, '+7 "
        "days')) AS within_week, SUM(date(certified_on) > date(:as_of, '+7 days')) AS later, "
        "MIN(date(certified_on)) AS earliest, MAX(date(certified_on)) AS latest FROM "
        "agent_skill GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "agent_skill_reference_audit",
    "people",
    "agent skill reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS agent_code, r0.status AS "
        "agent_status, r1.code AS skill_code, r1.status AS skill_status, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM agent_skill),1) AS share_bp FROM agent_skill t LEFT JOIN "
        "agent r0 ON r0.id = t.agent LEFT JOIN skill r1 ON r1.id = t.skill GROUP BY t.status, "
        "r0.code, r0.status, r1.code, r1.status ORDER BY records DESC, t.status "
    ),
)

report(
    "shift_pattern_status_ledger_audit",
    "people",
    "shift pattern records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "shift_pattern),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(break_minutes),0) AS "
        "total_break_minutes, COALESCE(MAX(break_minutes),0) AS max_break_minutes FROM "
        "shift_pattern GROUP BY status ORDER BY records DESC, status "
    ),
)

report(
    "shift_pattern_by_name_audit",
    "people",
    "shift pattern records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM shift_pattern),1) AS share_bp, COALESCE(SUM(break_minutes),0) AS "
        "total_break_minutes, COALESCE(MAX(break_minutes),0) AS max_break_minutes FROM "
        "shift_pattern GROUP BY name, status ORDER BY records DESC, name, status "
    ),
)

report(
    "shift_pattern_numeric_profile_audit",
    "people",
    "shift pattern numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(break_minutes),0) AS "
        "total_break_minutes, COALESCE(SUM(break_minutes),0) * 10 / COUNT(*) AS "
        "avg_break_minutes_x10, MIN(break_minutes) AS min_break_minutes, MAX(break_minutes) AS "
        "max_break_minutes FROM shift_pattern GROUP BY status ORDER BY status "
    ),
)

report(
    "roster_entry_status_ledger_audit",
    "people",
    "roster entry records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "roster_entry),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes FROM roster_entry GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "roster_entry_work_date_horizon_audit",
    "people",
    "roster entry work date horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(work_date) < date(:as_of)) AS "
        "before_as_of, SUM(date(work_date) = date(:as_of)) AS on_as_of, SUM(date(work_date) > "
        "date(:as_of) AND date(work_date) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(work_date) > date(:as_of, '+7 days')) AS later, MIN(date(work_date)) AS "
        "earliest, MAX(date(work_date)) AS latest FROM roster_entry GROUP BY status ORDER BY "
        "status "
    ),
    alert=("before_as_of", 0),
)

report(
    "roster_entry_reference_audit",
    "people",
    "roster entry reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS agent_code, r0.status AS "
        "agent_status, r1.code AS pattern_code, r1.status AS pattern_status, r2.code AS "
        "queue_code, r2.status AS queue_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "roster_entry),1) AS share_bp FROM roster_entry t LEFT JOIN agent r0 ON r0.id = t.agent "
        "LEFT JOIN shift_pattern r1 ON r1.id = t.pattern LEFT JOIN queue r2 ON r2.id = t.queue "
        "GROUP BY t.status, r0.code, r0.status, r1.code, r1.status, r2.code, r2.status ORDER BY "
        "records DESC, t.status "
    ),
)
