"""Report declarations: quality."""

from callline.reports_engine import declare
from callline.specs import ReportSpec

declare(
    ReportSpec(
        name="qa_scores_by_agent",
        group="quality",
        title="QA score by agent",
        sql=(
            "SELECT a.name AS agent, COUNT(*) AS evaluations, AVG(e.score) AS "
            "avg_score FROM qa_evaluation e JOIN agent a ON a.id = e.agent WHERE "
            "e.status IN ('calibrated','final') GROUP BY a.name ORDER BY avg_score "
            "DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="qa_criteria_weights",
        group="quality",
        title="QA criteria weight by category",
        sql=(
            "SELECT category, COUNT(*) AS criteria, SUM(weight) AS total_weight, "
            "SUM(critical) AS critical FROM qa_criterion WHERE status = 'active' "
            "GROUP BY category ORDER BY category "
        ),
    )
)

declare(
    ReportSpec(
        name="coaching_by_coach",
        group="quality",
        title="Coaching sessions by coach",
        sql=(
            "SELECT a.name AS coach, COUNT(*) AS sessions, SUM(CASE WHEN c.status = "
            "'completed' THEN 1 ELSE 0 END) AS completed FROM coaching_session c JOIN "
            "agent a ON a.id = c.coach GROUP BY a.name ORDER BY sessions DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="training_fill",
        group="quality",
        title="Training course fill",
        sql=(
            "SELECT c.name AS course, c.capacity, COUNT(e.id) AS enrolled FROM "
            "training_course c LEFT JOIN training_enrollment e ON e.course = c.id AND "
            "e.status IN ('enrolled','attending') GROUP BY c.name, c.capacity ORDER "
            "BY enrolled DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="training_pass_rate",
        group="quality",
        title="Training outcomes by course",
        sql=(
            "SELECT c.name AS course, SUM(CASE WHEN e.status = 'passed' THEN 1 ELSE 0 "
            "END) AS passed, SUM(CASE WHEN e.status = 'failed' THEN 1 ELSE 0 END) AS "
            "failed FROM training_course c LEFT JOIN training_enrollment e ON "
            "e.course = c.id GROUP BY c.name ORDER BY passed DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="reviews_by_rating",
        group="quality",
        title="Performance reviews by rating",
        sql=(
            "SELECT rating, COUNT(*) AS reviews FROM performance_review WHERE status "
            "!= 'draft' GROUP BY rating ORDER BY rating "
        ),
    )
)

declare(
    ReportSpec(
        name="qa_disputes",
        group="quality",
        title="Disputed QA evaluations",
        sql=(
            "SELECT e.code, a.name AS agent, e.score, e.evaluated_at FROM "
            "qa_evaluation e JOIN agent a ON a.id = e.agent WHERE e.status = "
            "'disputed' ORDER BY e.evaluated_at "
        ),
        alert_column="score",
        alert_above=0,
    )
)

declare(
    ReportSpec(
        name="low_qa_scores",
        group="quality",
        title="Low QA scores needing coaching",
        sql=(
            "SELECT a.name AS agent, AVG(e.score) AS avg_score, COUNT(*) AS "
            "evaluations FROM qa_evaluation e JOIN agent a ON a.id = e.agent WHERE "
            "e.status IN ('calibrated','final') GROUP BY a.name HAVING avg_score < "
            ":below ORDER BY avg_score "
        ),
    )
)

declare(
    ReportSpec(
        name="qa_pass_rate_by_agent",
        group="quality",
        title="QA evaluations at or above pass mark",
        sql=(
            "SELECT a.name AS agent, COUNT(*) AS evaluations, SUM(CASE WHEN "
            "e.score >= 80 THEN 1 ELSE 0 END) AS passes FROM qa_evaluation e JOIN "
            "agent a ON a.id = e.agent WHERE e.status = 'final' GROUP BY a.name "
            "ORDER BY evaluations DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="coaching_outcomes",
        group="quality",
        title="Completed coaching by outcome",
        sql=(
            "SELECT outcome, COUNT(*) AS sessions FROM coaching_session WHERE "
            "status = 'completed' GROUP BY outcome ORDER BY sessions DESC "
        ),
    )
)
