"""quality audit reports: status ledgers, dimensions, numeric profiles, horizons."""

from callline.reports_engine import report

report(
    "qa_criterion_status_ledger_audit",
    "quality",
    "qa criterion records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "qa_criterion),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(weight),0) AS total_weight, "
        "COALESCE(MAX(weight),0) AS max_weight FROM qa_criterion GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "qa_criterion_by_name_audit",
    "quality",
    "qa criterion records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM qa_criterion),1) AS share_bp, COALESCE(SUM(weight),0) AS total_weight, "
        "COALESCE(MAX(weight),0) AS max_weight FROM qa_criterion GROUP BY name, status ORDER BY "
        "records DESC, name, status "
    ),
)

report(
    "qa_criterion_numeric_profile_audit",
    "quality",
    "qa criterion numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(weight),0) AS total_weight, "
        "COALESCE(SUM(weight),0) * 10 / COUNT(*) AS avg_weight_x10, MIN(weight) AS min_weight, "
        "MAX(weight) AS max_weight FROM qa_criterion GROUP BY status ORDER BY status "
    ),
)

report(
    "qa_evaluation_status_ledger_audit",
    "quality",
    "qa evaluation records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "qa_evaluation),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(score),0) AS total_score, "
        "COALESCE(MAX(score),0) AS max_score FROM qa_evaluation GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "qa_evaluation_by_notes_summary_audit",
    "quality",
    "qa evaluation records by notes summary and status",
    (
        "SELECT notes_summary AS notes_summary, status, COUNT(*) AS records, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM qa_evaluation),1) AS share_bp, COALESCE(SUM(score),0) AS "
        "total_score, COALESCE(MAX(score),0) AS max_score FROM qa_evaluation GROUP BY "
        "notes_summary, status ORDER BY records DESC, notes_summary, status "
    ),
)

report(
    "qa_evaluation_numeric_profile_audit",
    "quality",
    "qa evaluation numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(score),0) AS total_score, "
        "COALESCE(SUM(score),0) * 10 / COUNT(*) AS avg_score_x10, MIN(score) AS min_score, "
        "MAX(score) AS max_score FROM qa_evaluation GROUP BY status ORDER BY status "
    ),
)

report(
    "qa_evaluation_evaluated_at_horizon_audit",
    "quality",
    "qa evaluation evaluated at horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(evaluated_at) < date(:as_of)) AS "
        "before_as_of, SUM(date(evaluated_at) = date(:as_of)) AS on_as_of, "
        "SUM(date(evaluated_at) > date(:as_of) AND date(evaluated_at) <= date(:as_of, '+7 "
        "days')) AS within_week, SUM(date(evaluated_at) > date(:as_of, '+7 days')) AS later, "
        "MIN(date(evaluated_at)) AS earliest, MAX(date(evaluated_at)) AS latest FROM "
        "qa_evaluation GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "qa_evaluation_reference_audit",
    "quality",
    "qa evaluation reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS agent_code, r0.status AS "
        "agent_status, r1.code AS evaluator_code, r1.status AS evaluator_status, r2.code AS "
        "call_code, r2.status AS call_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "qa_evaluation),1) AS share_bp FROM qa_evaluation t LEFT JOIN agent r0 ON r0.id = "
        "t.agent LEFT JOIN agent r1 ON r1.id = t.evaluator LEFT JOIN call r2 ON r2.id = t.call "
        "GROUP BY t.status, r0.code, r0.status, r1.code, r1.status, r2.code, r2.status ORDER BY "
        "records DESC, t.status "
    ),
)

report(
    "coaching_session_status_ledger_audit",
    "quality",
    "coaching session records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "coaching_session),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes FROM coaching_session GROUP BY status "
        "ORDER BY records DESC, status "
    ),
)

report(
    "coaching_session_by_topic_audit",
    "quality",
    "coaching session records by topic and status",
    (
        "SELECT topic AS topic, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM coaching_session),1) AS share_bp FROM coaching_session GROUP BY topic, "
        "status ORDER BY records DESC, topic, status "
    ),
)

report(
    "coaching_session_scheduled_at_horizon_audit",
    "quality",
    "coaching session scheduled at horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(scheduled_at) < date(:as_of)) AS "
        "before_as_of, SUM(date(scheduled_at) = date(:as_of)) AS on_as_of, "
        "SUM(date(scheduled_at) > date(:as_of) AND date(scheduled_at) <= date(:as_of, '+7 "
        "days')) AS within_week, SUM(date(scheduled_at) > date(:as_of, '+7 days')) AS later, "
        "MIN(date(scheduled_at)) AS earliest, MAX(date(scheduled_at)) AS latest FROM "
        "coaching_session GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "coaching_session_reference_audit",
    "quality",
    "coaching session reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS agent_code, r0.status AS "
        "agent_status, r1.code AS coach_code, r1.status AS coach_status, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM coaching_session),1) AS share_bp FROM coaching_session t "
        "LEFT JOIN agent r0 ON r0.id = t.agent LEFT JOIN agent r1 ON r1.id = t.coach GROUP BY "
        "t.status, r0.code, r0.status, r1.code, r1.status ORDER BY records DESC, t.status "
    ),
)

report(
    "training_course_status_ledger_audit",
    "quality",
    "training course records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "training_course),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(duration_hours),0) AS "
        "total_duration_hours, COALESCE(MAX(duration_hours),0) AS max_duration_hours, "
        "COALESCE(SUM(capacity),0) AS total_capacity, COALESCE(MAX(capacity),0) AS max_capacity "
        "FROM training_course GROUP BY status ORDER BY records DESC, status "
    ),
)

report(
    "training_course_by_name_audit",
    "quality",
    "training course records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM training_course),1) AS share_bp, COALESCE(SUM(duration_hours),0) AS "
        "total_duration_hours, COALESCE(MAX(duration_hours),0) AS max_duration_hours, "
        "COALESCE(SUM(capacity),0) AS total_capacity, COALESCE(MAX(capacity),0) AS max_capacity "
        "FROM training_course GROUP BY name, status ORDER BY records DESC, name, status "
    ),
)

report(
    "training_course_numeric_profile_audit",
    "quality",
    "training course numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(duration_hours),0) AS "
        "total_duration_hours, COALESCE(SUM(duration_hours),0) * 10 / COUNT(*) AS "
        "avg_duration_hours_x10, MIN(duration_hours) AS min_duration_hours, MAX(duration_hours) "
        "AS max_duration_hours, COALESCE(SUM(capacity),0) AS total_capacity, "
        "COALESCE(SUM(capacity),0) * 10 / COUNT(*) AS avg_capacity_x10, MIN(capacity) AS "
        "min_capacity, MAX(capacity) AS max_capacity FROM training_course GROUP BY status ORDER "
        "BY status "
    ),
)

report(
    "training_course_reference_audit",
    "quality",
    "training course reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS skill_code, r0.status AS "
        "skill_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM training_course),1) AS "
        "share_bp FROM training_course t LEFT JOIN skill r0 ON r0.id = t.skill GROUP BY "
        "t.status, r0.code, r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "training_enrollment_status_ledger_audit",
    "quality",
    "training enrollment records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "training_enrollment),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) "
        "AS last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(score),0) AS total_score, "
        "COALESCE(MAX(score),0) AS max_score FROM training_enrollment GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "training_enrollment_numeric_profile_audit",
    "quality",
    "training enrollment numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(score),0) AS total_score, "
        "COALESCE(SUM(score),0) * 10 / COUNT(*) AS avg_score_x10, MIN(score) AS min_score, "
        "MAX(score) AS max_score FROM training_enrollment GROUP BY status ORDER BY status "
    ),
)

report(
    "training_enrollment_enrolled_on_horizon_audit",
    "quality",
    "training enrollment enrolled on horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(enrolled_on) < date(:as_of)) AS "
        "before_as_of, SUM(date(enrolled_on) = date(:as_of)) AS on_as_of, SUM(date(enrolled_on) "
        "> date(:as_of) AND date(enrolled_on) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(enrolled_on) > date(:as_of, '+7 days')) AS later, MIN(date(enrolled_on)) AS "
        "earliest, MAX(date(enrolled_on)) AS latest FROM training_enrollment GROUP BY status "
        "ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "training_enrollment_reference_audit",
    "quality",
    "training enrollment reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS course_code, r0.status AS "
        "course_status, r1.code AS agent_code, r1.status AS agent_status, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM training_enrollment),1) AS share_bp FROM training_enrollment "
        "t LEFT JOIN training_course r0 ON r0.id = t.course LEFT JOIN agent r1 ON r1.id = "
        "t.agent GROUP BY t.status, r0.code, r0.status, r1.code, r1.status ORDER BY records "
        "DESC, t.status "
    ),
)

report(
    "performance_review_status_ledger_audit",
    "quality",
    "performance review records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "performance_review),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) "
        "AS last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(rating),0) AS "
        "total_rating, COALESCE(MAX(rating),0) AS max_rating FROM performance_review GROUP BY "
        "status ORDER BY records DESC, status "
    ),
)

report(
    "performance_review_numeric_profile_audit",
    "quality",
    "performance review numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(rating),0) AS total_rating, "
        "COALESCE(SUM(rating),0) * 10 / COUNT(*) AS avg_rating_x10, MIN(rating) AS min_rating, "
        "MAX(rating) AS max_rating FROM performance_review GROUP BY status ORDER BY status "
    ),
)

report(
    "performance_review_period_start_horizon_audit",
    "quality",
    "performance review period start horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(period_start) < date(:as_of)) AS "
        "before_as_of, SUM(date(period_start) = date(:as_of)) AS on_as_of, "
        "SUM(date(period_start) > date(:as_of) AND date(period_start) <= date(:as_of, '+7 "
        "days')) AS within_week, SUM(date(period_start) > date(:as_of, '+7 days')) AS later, "
        "MIN(date(period_start)) AS earliest, MAX(date(period_start)) AS latest FROM "
        "performance_review GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "performance_review_reference_audit",
    "quality",
    "performance review reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS agent_code, r0.status AS "
        "agent_status, r1.code AS reviewer_code, r1.status AS reviewer_status, COUNT(*) * 10000 "
        "/ MAX((SELECT COUNT(*) FROM performance_review),1) AS share_bp FROM performance_review "
        "t LEFT JOIN agent r0 ON r0.id = t.agent LEFT JOIN agent r1 ON r1.id = t.reviewer GROUP "
        "BY t.status, r0.code, r0.status, r1.code, r1.status ORDER BY records DESC, t.status "
    ),
)
