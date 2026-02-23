"""Campaigns second review reports: budget, lead, and script views.

Conversion ratios are basis points; attempt outcomes count recorded
and verified attempts separately so verification lag stays visible.
"""

from callline.reports_engine import report

report(
    "campaign_budget_efficiency_review",
    "campaigns",
    "Campaign budget per conversion target",
    (
        "SELECT code, name, status, budget, target_conversions, budget / "
        "MAX(target_conversions, 1) AS budget_per_target, starts_on, ends_on FROM "
        "campaign ORDER BY budget_per_target DESC, code"
    ),
)

report(
    "campaign_list_source_review",
    "campaigns",
    "Lead lists by source",
    (
        "SELECT source, COUNT(*) AS lists, SUM(record_count) AS records, SUM(status = "
        "'in_use') AS in_use, MIN(loaded_on) AS first_loaded FROM campaign_list GROUP "
        "BY source ORDER BY source"
    ),
)

report(
    "lead_priority_attempts_review",
    "campaigns",
    "Leads by priority with attempt load",
    (
        "SELECT priority, COUNT(*) AS leads, SUM(attempts) AS attempts, SUM(status = "
        "'converted') AS converted, SUM(status = 'do_not_call') AS do_not_call, "
        "MAX(attempts) AS most_attempts FROM lead GROUP BY priority ORDER BY priority"
    ),
)

report(
    "lead_attempt_result_mix_review",
    "campaigns",
    "Lead attempt outcomes",
    (
        "SELECT outcome, COUNT(*) AS attempts, SUM(status = 'verified') AS verified, "
        "COUNT(DISTINCT agent) AS agents, COUNT(DISTINCT lead) AS leads FROM "
        "lead_attempt GROUP BY outcome ORDER BY attempts DESC, outcome"
    ),
)

report(
    "script_queue_version_review",
    "campaigns",
    "Scripts per queue with version spread",
    (
        "SELECT q.code AS queue, COUNT(s.id) AS scripts, SUM(s.status = 'active') AS "
        "active, MIN(s.version) AS first_version, MAX(s.version) AS latest_version "
        "FROM queue q JOIN script s ON s.queue = q.id GROUP BY q.id ORDER BY q.code"
    ),
)

report(
    "knowledge_author_review",
    "campaigns",
    "Knowledge articles per author",
    (
        "SELECT author, COUNT(*) AS articles, SUM(status = 'published') AS published, "
        "SUM(status = 'review_due') AS review_due, MIN(review_due_on) AS earliest_due "
        "FROM knowledge_article GROUP BY author ORDER BY articles DESC, author"
    ),
    alert=("review_due", 0),
)
