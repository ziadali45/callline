"""quality dependent and parent-context audit reports."""

from callline.reports_engine import report

report(
    "qa_evaluation_parent_context_audit",
    "quality",
    "qa evaluation records in agent context",
    (
        "SELECT p.code AS agent_code, p.status AS agent_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM qa_evaluation),1) AS share_bp, "
        "COALESCE(SUM(t.score),0) AS total_score, COALESCE(MAX(t.score),0) AS max_score FROM "
        "qa_evaluation t LEFT JOIN agent p ON p.id = t.agent GROUP BY p.code, p.status, "
        "t.status ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "coaching_session_parent_context_audit",
    "quality",
    "coaching session records in agent context",
    (
        "SELECT p.code AS agent_code, p.status AS agent_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM coaching_session),1) AS share_bp "
        "FROM coaching_session t LEFT JOIN agent p ON p.id = t.agent GROUP BY p.code, p.status, "
        "t.status ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "training_course_dependents_audit",
    "quality",
    "training course dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, (SELECT COUNT(*) FROM "
        "training_enrollment WHERE course = t.id) AS training_enrollment_records, (SELECT "
        "COUNT(*) FROM training_enrollment WHERE course = t.id AND status NOT IN ('dropped')) "
        "AS training_enrollment_open, (SELECT COALESCE(SUM(score),0) FROM training_enrollment "
        "WHERE course = t.id) AS training_enrollment_score_total FROM training_course t GROUP "
        "BY t.status ORDER BY t.status "
    ),
)

report(
    "training_course_parent_context_audit",
    "quality",
    "training course records in skill context",
    (
        "SELECT p.code AS skill_code, p.status AS skill_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM training_course),1) AS share_bp, "
        "COALESCE(SUM(t.duration_hours),0) AS total_duration_hours, "
        "COALESCE(MAX(t.duration_hours),0) AS max_duration_hours, COALESCE(SUM(t.capacity),0) "
        "AS total_capacity, COALESCE(MAX(t.capacity),0) AS max_capacity FROM training_course t "
        "LEFT JOIN skill p ON p.id = t.skill GROUP BY p.code, p.status, t.status ORDER BY "
        "records DESC, p.code, t.status "
    ),
)

report(
    "training_enrollment_parent_context_audit",
    "quality",
    "training enrollment records in training course context",
    (
        "SELECT p.code AS course_code, p.status AS course_status, t.status AS status, COUNT(*) "
        "AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM training_enrollment),1) AS "
        "share_bp, COALESCE(SUM(t.score),0) AS total_score, COALESCE(MAX(t.score),0) AS "
        "max_score FROM training_enrollment t LEFT JOIN training_course p ON p.id = t.course "
        "GROUP BY p.code, p.status, t.status ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "performance_review_parent_context_audit",
    "quality",
    "performance review records in agent context",
    (
        "SELECT p.code AS agent_code, p.status AS agent_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM performance_review),1) AS "
        "share_bp, COALESCE(SUM(t.rating),0) AS total_rating, COALESCE(MAX(t.rating),0) AS "
        "max_rating FROM performance_review t LEFT JOIN agent p ON p.id = t.agent GROUP BY "
        "p.code, p.status, t.status ORDER BY records DESC, p.code, t.status "
    ),
)
