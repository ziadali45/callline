"""Report declarations: quality depth views.

Second-order quality views: criterion critical load, evaluator
score load, coaching coach load, course skill fill, enrollment
course load, review reviewer load, agent quality view, and
evaluator dispute view. Scores are integer percents.
"""

from callline.reports_engine import report

report(
    "criterion_critical_load",
    "quality",
    "QA criteria by critical flag",
    (
        "SELECT critical, COUNT(*) AS criteria, SUM(weight) AS total_weight, "
        "SUM(status = 'active') AS active, COUNT(DISTINCT category) AS categories "
        "FROM qa_criterion GROUP BY critical ORDER BY critical"
    ),
)
report(
    "evaluator_score_load",
    "quality",
    "QA scores by evaluator",
    (
        "SELECT a.name AS evaluator, COUNT(*) AS evaluations, "
        "SUM(e.score) * 100 / COUNT(*) AS avg_score_x100, MIN(e.score) AS min_score, "
        "MAX(e.score) AS max_score, SUM(e.status = 'disputed') AS disputed "
        "FROM qa_evaluation e JOIN agent a ON a.id = e.evaluator "
        "GROUP BY a.name ORDER BY a.name"
    ),
    alert=("disputed", 1),
)
report(
    "coaching_coach_load",
    "quality",
    "Coaching by coach",
    (
        "SELECT a.name AS coach, COUNT(*) AS sessions, "
        "SUM(s.status = 'completed') AS completed, SUM(s.status = 'missed') AS missed, "
        "COUNT(DISTINCT s.agent) AS agents FROM coaching_session s "
        "JOIN agent a ON a.id = s.coach GROUP BY a.name ORDER BY a.name"
    ),
    alert=("missed", 2),
)
report(
    "course_skill_fill",
    "quality",
    "Training courses by skill",
    (
        "SELECT COALESCE(s.name, 'general') AS skill, COUNT(*) AS courses, "
        "SUM(c.capacity) AS capacity, SUM(c.status = 'running') AS running, "
        "SUM(c.duration_hours) AS duration_hours FROM training_course c "
        "LEFT JOIN skill s ON s.id = c.skill GROUP BY skill ORDER BY skill"
    ),
)
report(
    "enrollment_course_load",
    "quality",
    "Enrollments by course",
    (
        "SELECT c.name AS course, COUNT(*) AS enrollments, "
        "SUM(e.status = 'passed') AS passed, SUM(e.status = 'failed') AS failed, "
        "COALESCE(SUM(e.score) * 100 / NULLIF(COUNT(e.score), 0), 0) AS avg_score_x100 "
        "FROM training_enrollment e JOIN training_course c ON c.id = e.course "
        "GROUP BY c.name ORDER BY c.name"
    ),
    alert=("failed", 2),
)
report(
    "review_reviewer_load",
    "quality",
    "Performance reviews by reviewer",
    (
        "SELECT a.name AS reviewer, COUNT(*) AS reviews, "
        "SUM(r.rating) * 100 / COUNT(*) AS avg_rating_x100, "
        "SUM(r.status = 'acknowledged') AS acknowledged FROM performance_review r "
        "JOIN agent a ON a.id = r.reviewer GROUP BY a.name ORDER BY a.name"
    ),
)
report(
    "agent_quality_view",
    "quality",
    "Quality depth by agent",
    (
        "SELECT a.name AS agent, "
        "(SELECT COUNT(*) FROM qa_evaluation e WHERE e.agent = a.id) AS evaluations, "
        "(SELECT COUNT(*) FROM coaching_session s WHERE s.agent = a.id) AS coaching, "
        "(SELECT COUNT(*) FROM training_enrollment t WHERE t.agent = a.id) AS enrollments, "
        "(SELECT COUNT(*) FROM performance_review r WHERE r.agent = a.id) AS reviews "
        "FROM agent a WHERE EXISTS (SELECT 1 FROM qa_evaluation e WHERE e.agent = a.id) "
        "ORDER BY a.name"
    ),
)
report(
    "evaluator_dispute_view",
    "quality",
    "Disputes by evaluator",
    (
        "SELECT a.name AS evaluator, COUNT(*) AS evaluations, "
        "SUM(e.status = 'disputed') AS disputed, "
        "SUM(e.status = 'disputed') * 10000 / COUNT(*) AS dispute_bp "
        "FROM qa_evaluation e JOIN agent a ON a.id = e.evaluator "
        "GROUP BY a.name ORDER BY a.name"
    ),
    alert=("disputed", 1),
)
