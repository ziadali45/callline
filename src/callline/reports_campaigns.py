"""Report declarations: campaigns."""

from callline.reports_engine import report

report(
    "lead_funnel",
    "campaigns",
    "Lead funnel by status",
    ("SELECT status, COUNT(*) AS leads FROM lead GROUP BY status ORDER BY leads DESC "),
)

report(
    "lead_attempt_outcomes",
    "campaigns",
    "Lead attempt outcomes",
    (
        "SELECT outcome, COUNT(*) AS attempts FROM lead_attempt GROUP BY outcome "
        "ORDER BY attempts DESC "
    ),
)

report(
    "knowledge_review_due",
    "campaigns",
    "Knowledge articles due for review",
    (
        "SELECT title, category, review_due_on FROM knowledge_article WHERE status "
        "IN ('published','review_due') AND review_due_on <= :until ORDER BY "
        "review_due_on "
    ),
)

