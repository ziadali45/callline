"""Quality second review reports: criteria, coaching, and rating views.

Criterion weights sum per category; coaching outcomes count only
completed sessions so scheduled work never inflates delivery.
"""

from callline.reports_engine import report

report(
    "qa_criterion_category_review",
    "quality",
    "QA criterion weights by category",
    (
        "SELECT category, COUNT(*) AS criteria, SUM(status = 'active') AS active, "
        "SUM(weight) AS total_weight, SUM(critical) AS critical_criteria, MAX(weight) "
        "AS largest_weight FROM qa_criterion GROUP BY category ORDER BY category"
    ),
)

report(
    "qa_evaluator_volume_review",
    "quality",
    "QA evaluations per evaluator",
    (
        "SELECT a.code AS evaluator, COUNT(e.id) AS evaluations, SUM(e.score) AS "
        "score_total, SUM(e.score) / COUNT(e.id) AS avg_score, SUM(e.status = "
        "'final') AS finalised FROM agent a JOIN qa_evaluation e ON e.evaluator = "
        "a.id GROUP BY a.id ORDER BY evaluations DESC, a.code"
    ),
)

report(
    "coaching_topic_review",
    "quality",
    "Coaching sessions by topic",
    (
        "SELECT topic, COUNT(*) AS sessions, SUM(status = 'completed') AS completed, "
        "SUM(status = 'scheduled') AS scheduled, COUNT(DISTINCT agent) AS agents, "
        "COUNT(DISTINCT coach) AS coaches FROM coaching_session GROUP BY topic ORDER "
        "BY topic"
    ),
)

report(
    "course_category_capacity_review",
    "quality",
    "Training capacity by category",
    (
        "SELECT category, COUNT(*) AS courses, SUM(capacity) AS seats, "
        "SUM(duration_hours) AS duration_hours, SUM(status = 'running') AS running "
        "FROM training_course GROUP BY category ORDER BY category"
    ),
)

report(
    "enrollment_score_band_review",
    "quality",
    "Enrolment scores by band",
    (
        "SELECT CASE WHEN score >= 90 THEN '90+' WHEN score >= 70 THEN '70-89' WHEN "
        "score >= 50 THEN '50-69' ELSE 'below_50' END AS band, COUNT(*) AS "
        "enrollments, SUM(status = 'passed') AS passed, COUNT(DISTINCT agent) AS "
        "agents FROM training_enrollment GROUP BY band ORDER BY band"
    ),
)

report(
    "performance_rating_mix_review",
    "quality",
    "Performance reviews by rating",
    (
        "SELECT rating, COUNT(*) AS reviews, SUM(status = 'closed') AS closed, "
        "COUNT(DISTINCT agent) AS agents, COUNT(DISTINCT reviewer) AS reviewers FROM "
        "performance_review GROUP BY rating ORDER BY rating"
    ),
)
