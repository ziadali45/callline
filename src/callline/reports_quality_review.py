"""Quality review reports: QA calibration, coaching, training yield.

Scores stay integer points; averages are scaled by 100 before
division so no float ever enters a total.
"""

from callline.reports_engine import report

report(
    "qa_agent_score_review",
    "quality",
    "QA score profile per agent",
    (
        "SELECT a.code AS agent, COUNT(e.id) AS evaluations, SUM(e.status IN "
        "('calibrated','final')) AS settled, SUM(e.score) AS score_total, "
        "SUM(e.score) * 100 / COUNT(e.id) AS avg_score_x100, MIN(e.score) AS "
        "lowest_score, MAX(e.score) AS highest_score, SUM(e.status = 'disputed') AS "
        "disputed FROM agent a JOIN qa_evaluation e ON e.agent = a.id GROUP BY a.id "
        "ORDER BY avg_score_x100 DESC, a.code"
    ),
)

report(
    "qa_evaluator_load_review",
    "quality",
    "Evaluator calibration load",
    (
        "SELECT a.code AS evaluator, COUNT(e.id) AS evaluations, COUNT(DISTINCT "
        "e.agent) AS agents, SUM(e.score) * 100 / COUNT(e.id) AS avg_score_x100, "
        "SUM(e.status = 'submitted') AS awaiting_calibration, SUM(e.status = "
        "'disputed') AS disputed FROM agent a JOIN qa_evaluation e ON e.evaluator = "
        "a.id GROUP BY a.id ORDER BY evaluations DESC, a.code"
    ),
)

report(
    "qa_criterion_weight_review",
    "quality",
    "QA criterion weight by category",
    (
        "SELECT category, COUNT(*) AS criteria, SUM(status = 'active') AS "
        "active_criteria, SUM(weight) AS total_weight, SUM(CASE WHEN status = "
        "'active' THEN weight ELSE 0 END) AS active_weight, SUM(critical) AS "
        "critical_criteria, MAX(weight) AS heaviest FROM qa_criterion GROUP BY "
        "category ORDER BY category"
    ),
)

report(
    "coaching_outcome_review",
    "quality",
    "Coaching sessions by coach and status",
    (
        "SELECT a.code AS coach, s.status AS status, COUNT(*) AS sessions, "
        "COUNT(DISTINCT s.agent) AS agents, SUM(s.completed_at IS NOT NULL) AS "
        "with_completion_stamp, MIN(s.scheduled_at) AS first_scheduled FROM "
        "coaching_session s JOIN agent a ON a.id = s.coach GROUP BY a.id, s.status "
        "ORDER BY a.code, s.status"
    ),
)

report(
    "training_course_yield_review",
    "quality",
    "Training course enrolment yield",
    (
        "SELECT c.code AS course, c.name AS name, c.status AS status, c.capacity AS "
        "capacity, (SELECT COUNT(*) FROM training_enrollment e WHERE e.course = c.id) "
        "AS enrolments, (SELECT COUNT(*) FROM training_enrollment e WHERE e.course = "
        "c.id AND e.status = 'passed') AS passed, (SELECT COUNT(*) FROM "
        "training_enrollment e WHERE e.course = c.id AND e.status IN "
        "('failed','dropped')) AS not_passed, (SELECT COALESCE(SUM(e.score), 0) FROM "
        "training_enrollment e WHERE e.course = c.id AND e.status = 'passed') AS "
        "passed_score_total FROM training_course c ORDER BY c.code"
    ),
)

report(
    "training_agent_progress_review",
    "quality",
    "Training progress per agent",
    (
        "SELECT a.code AS agent, COUNT(e.id) AS enrolments, SUM(e.status = 'passed') "
        "AS passed, SUM(e.status = 'attending') AS attending, SUM(e.status IN "
        "('failed','dropped')) AS not_passed, COALESCE(MAX(e.score), 0) AS best_score "
        "FROM agent a JOIN training_enrollment e ON e.agent = a.id GROUP BY a.id "
        "ORDER BY a.code"
    ),
)

report(
    "performance_rating_review",
    "quality",
    "Performance ratings by status",
    (
        "SELECT status, COUNT(*) AS reviews, COUNT(DISTINCT agent) AS agents, "
        "SUM(rating) AS rating_total, SUM(rating) * 100 / COUNT(*) AS "
        "avg_rating_x100, SUM(rating >= 4) AS strong, SUM(rating <= 2) AS weak FROM "
        "performance_review GROUP BY status ORDER BY status"
    ),
)

report(
    "agent_quality_balance_review",
    "quality",
    "Quality balance per agent across QA coaching and training",
    (
        "SELECT a.code AS agent, a.name AS name, (SELECT COUNT(*) FROM qa_evaluation "
        "e WHERE e.agent = a.id AND e.status IN ('calibrated','final')) AS "
        "settled_evaluations, (SELECT COALESCE(SUM(e.score), 0) FROM qa_evaluation e "
        "WHERE e.agent = a.id AND e.status IN ('calibrated','final')) AS "
        "settled_score, (SELECT COUNT(*) FROM coaching_session s WHERE s.agent = a.id "
        "AND s.status = 'completed') AS coaching_completed, (SELECT COUNT(*) FROM "
        "coaching_session s WHERE s.agent = a.id AND s.status = 'scheduled') AS "
        "coaching_scheduled, (SELECT COUNT(*) FROM training_enrollment e WHERE "
        "e.agent = a.id AND e.status = 'passed') AS courses_passed FROM agent a WHERE "
        "a.status = 'active' ORDER BY a.code"
    ),
)
