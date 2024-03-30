"""Report declarations: quality."""

from callline.reports_engine import report

report(
    "qa_scores_by_agent",
    "quality",
    "QA score by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS evaluations, AVG(e.score) AS avg_score "
        "FROM qa_evaluation e JOIN agent a ON a.id = e.agent WHERE e.status IN "
        "('calibrated','final') GROUP BY a.name ORDER BY avg_score DESC "
    ),
)

report(
    "qa_criteria_weights",
    "quality",
    "QA criteria weight by category",
    (
        "SELECT category, COUNT(*) AS criteria, SUM(weight) AS total_weight, "
        "SUM(critical) AS critical FROM qa_criterion WHERE status = 'active' GROUP "
        "BY category ORDER BY category "
    ),
)

report(
    "coaching_by_coach",
    "quality",
    "Coaching sessions by coach",
    (
        "SELECT a.name AS coach, COUNT(*) AS sessions, SUM(CASE WHEN c.status = "
        "'completed' THEN 1 ELSE 0 END) AS completed FROM coaching_session c JOIN "
        "agent a ON a.id = c.coach GROUP BY a.name ORDER BY sessions DESC "
    ),
)

report(
    "training_fill",
    "quality",
    "Training course fill",
    (
        "SELECT c.name AS course, c.capacity, COUNT(e.id) AS enrolled FROM "
        "training_course c LEFT JOIN training_enrollment e ON e.course = c.id AND "
        "e.status IN ('enrolled','attending') GROUP BY c.name, c.capacity ORDER BY "
        "enrolled DESC "
    ),
)

report(
    "training_pass_rate",
    "quality",
    "Training outcomes by course",
    (
        "SELECT c.name AS course, SUM(CASE WHEN e.status = 'passed' THEN 1 ELSE 0 "
        "END) AS passed, SUM(CASE WHEN e.status = 'failed' THEN 1 ELSE 0 END) AS "
        "failed FROM training_course c LEFT JOIN training_enrollment e ON e.course "
        "= c.id GROUP BY c.name ORDER BY passed DESC "
    ),
)

report(
    "reviews_by_rating",
    "quality",
    "Performance reviews by rating",
    (
        "SELECT rating, COUNT(*) AS reviews FROM performance_review WHERE status != "
        "'draft' GROUP BY rating ORDER BY rating "
    ),
)

report(
    "qa_disputes",
    "quality",
    "Disputed QA evaluations",
    (
        "SELECT e.code, a.name AS agent, e.score, e.evaluated_at FROM qa_evaluation "
        "e JOIN agent a ON a.id = e.agent WHERE e.status = 'disputed' ORDER BY "
        "e.evaluated_at "
    ),
    alert=("score", 0),
)

report(
    "low_qa_scores",
    "quality",
    "Low QA scores needing coaching",
    (
        "SELECT a.name AS agent, AVG(e.score) AS avg_score, COUNT(*) AS evaluations "
        "FROM qa_evaluation e JOIN agent a ON a.id = e.agent WHERE e.status IN "
        "('calibrated','final') GROUP BY a.name HAVING avg_score < :below ORDER BY "
        "avg_score "
    ),
)

report(
    "qa_pass_rate_by_agent",
    "quality",
    "QA evaluations at or above pass mark",
    (
        "SELECT a.name AS agent, COUNT(*) AS evaluations, SUM(CASE WHEN e.score >= "
        "80 THEN 1 ELSE 0 END) AS passes FROM qa_evaluation e JOIN agent a ON a.id "
        "= e.agent WHERE e.status = 'final' GROUP BY a.name ORDER BY evaluations "
        "DESC "
    ),
)

report(
    "coaching_outcomes",
    "quality",
    "Completed coaching by outcome",
    (
        "SELECT outcome, COUNT(*) AS sessions FROM coaching_session WHERE status = "
        "'completed' GROUP BY outcome ORDER BY sessions DESC "
    ),
)
