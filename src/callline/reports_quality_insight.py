"""Report declarations: quality insight depth.

Second-order quality views: criterion category weight, evaluator
month load, coaching topic outcomes, course category fill, enrollment
score bands, review period ratings, and per-agent quality depth.
Scores are integer percents; shares are basis points.
"""

from callline.reports_engine import report

report(
    "qa_criterion_category_weight",
    "quality",
    "QA criterion weight by category",
    (
        "SELECT category, COUNT(*) AS criteria, SUM(status = 'active') AS active_criteria, "
        "SUM(status = 'draft') AS draft_criteria, SUM(status = 'retired') AS retired_criteria, "
        "SUM(weight) AS total_weight, SUM(critical) AS critical_criteria, "
        "SUM(CASE WHEN critical = 1 THEN weight ELSE 0 END) AS critical_weight, "
        "SUM(CASE WHEN critical = 1 THEN weight ELSE 0 END) * 10000 / MAX(SUM(weight), 1) "
        "AS critical_weight_bp FROM qa_criterion GROUP BY category ORDER BY category"
    ),
    alert=("draft_criteria", 2),
)

report(
    "qa_evaluator_month_load",
    "quality",
    "QA evaluations by evaluator and month",
    (
        "SELECT a.name AS evaluator, substr(e.evaluated_at, 1, 7) AS evaluated_month, "
        "COUNT(*) AS evaluations, COUNT(DISTINCT e.agent) AS agents, "
        "SUM(e.score) * 100 / COUNT(*) AS avg_score_x100, MIN(e.score) AS min_score, "
        "MAX(e.score) AS max_score, SUM(e.status = 'final') AS final_evaluations, "
        "SUM(e.status = 'disputed') AS disputed, SUM(e.call IS NOT NULL) AS with_call "
        "FROM qa_evaluation e JOIN agent a ON a.id = e.evaluator "
        "GROUP BY a.name, evaluated_month ORDER BY evaluated_month, a.name"
    ),
    alert=("disputed", 1),
)

report(
    "coaching_topic_outcomes",
    "quality",
    "Coaching sessions by topic",
    (
        "SELECT topic, COUNT(*) AS sessions, SUM(status = 'completed') AS completed, "
        "SUM(status = 'scheduled') AS scheduled, SUM(status = 'missed') AS missed, "
        "SUM(status = 'cancelled') AS cancelled, COUNT(DISTINCT agent) AS agents, "
        "COUNT(DISTINCT coach) AS coaches, "
        "SUM(status = 'completed') * 10000 / MAX(SUM(status IN ('completed','missed')), 1) "
        "AS completion_bp FROM coaching_session GROUP BY topic ORDER BY topic"
    ),
    alert=("missed", 2),
)

report(
    "training_course_category_fill",
    "quality",
    "Training course fill by category",
    (
        "SELECT c.category AS category, COUNT(DISTINCT c.id) AS courses, "
        "COUNT(DISTINCT CASE WHEN c.status IN ('open','running') THEN c.id END) "
        "AS live_courses, (SELECT COALESCE(SUM(c2.capacity), 0) FROM training_course c2 "
        "WHERE c2.category = c.category) AS capacity, COUNT(e.id) AS enrollments, "
        "COALESCE(SUM(e.status IN ('enrolled','attending')), 0) AS active_enrollments, "
        "COALESCE(SUM(e.status = 'passed'), 0) AS passed, "
        "COALESCE(SUM(e.status = 'failed'), 0) AS failed "
        "FROM training_course c LEFT JOIN training_enrollment e ON e.course = c.id "
        "GROUP BY c.category ORDER BY c.category"
    ),
    alert=("failed", 2),
)

report(
    "training_enrollment_score_bands",
    "quality",
    "Training enrollments by score band",
    (
        "SELECT CASE WHEN score IS NULL THEN 'unscored' WHEN score < 50 THEN 'below_50' "
        "WHEN score < 70 THEN '50_69' WHEN score < 85 THEN '70_84' ELSE '85_plus' END "
        "AS score_band, COUNT(*) AS enrollments, SUM(status = 'passed') AS passed, "
        "SUM(status = 'failed') AS failed, SUM(status = 'dropped') AS dropped, "
        "COUNT(DISTINCT course) AS courses, COUNT(DISTINCT agent) AS agents "
        "FROM training_enrollment GROUP BY score_band ORDER BY MIN(COALESCE(score, -1))"
    ),
    alert=("failed", 2),
)

report(
    "performance_review_period_ratings",
    "quality",
    "Performance reviews by period start month",
    (
        "SELECT substr(period_start, 1, 7) AS period_month, COUNT(*) AS reviews, "
        "COUNT(DISTINCT agent) AS agents, COUNT(DISTINCT reviewer) AS reviewers, "
        "SUM(rating) * 100 / COUNT(*) AS avg_rating_x100, MIN(rating) AS min_rating, "
        "MAX(rating) AS max_rating, SUM(status = 'closed') AS closed, "
        "SUM(status = 'draft') AS draft FROM performance_review "
        "GROUP BY period_month ORDER BY period_month"
    ),
    alert=("draft", 2),
)

report(
    "agent_quality_depth",
    "quality",
    "QA, coaching, training, and review depth by agent",
    (
        "SELECT a.name AS agent, a.status AS agent_status, "
        "(SELECT COUNT(*) FROM qa_evaluation e WHERE e.agent = a.id "
        "AND e.status IN ('calibrated','final')) AS scored_evaluations, "
        "(SELECT COALESCE(SUM(e.score) * 100 / MAX(COUNT(*), 1), 0) "
        "FROM qa_evaluation e WHERE e.agent = a.id "
        "AND e.status IN ('calibrated','final')) AS avg_qa_score_x100, "
        "(SELECT COUNT(*) FROM coaching_session c WHERE c.agent = a.id "
        "AND c.status = 'completed') AS completed_coaching, "
        "(SELECT COUNT(*) FROM training_enrollment t WHERE t.agent = a.id "
        "AND t.status = 'passed') AS passed_training, "
        "(SELECT COUNT(*) FROM performance_review r WHERE r.agent = a.id "
        "AND r.status = 'closed') AS closed_reviews "
        "FROM agent a WHERE a.status != 'exited' ORDER BY avg_qa_score_x100 DESC, a.name"
    ),
    alert=("scored_evaluations", 10),
)

report(
    "qa_score_status_mix",
    "quality",
    "QA evaluations by status and score band",
    (
        "SELECT status, CASE WHEN score < 60 THEN 'below_60' "
        "WHEN score < 80 THEN '60_79' ELSE '80_plus' END AS score_band, "
        "COUNT(*) AS evaluations, COUNT(DISTINCT agent) AS agents, "
        "COUNT(DISTINCT evaluator) AS evaluators, "
        "SUM(score) * 100 / COUNT(*) AS avg_score_x100 "
        "FROM qa_evaluation GROUP BY status, score_band "
        "ORDER BY status, MIN(score)"
    ),
    alert=("evaluations", 20),
)
