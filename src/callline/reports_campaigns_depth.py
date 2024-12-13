"""Report declarations: campaigns depth views.

Second-order campaign views: client campaign load, list source
load, lead priority mix, attempt outcome load, script version
load, article category load, campaign lead depth, and agent
attempt depth. Shares are basis points.
"""

from callline.reports_engine import report

report(
    "client_campaign_load",
    "campaigns",
    "Campaigns by client",
    (
        "SELECT c.name AS client, COUNT(*) AS campaigns, SUM(k.budget) AS budget_cents, "
        "SUM(k.target_conversions) AS target_conversions, SUM(k.status = 'active') AS active "
        "FROM campaign k JOIN client c ON c.id = k.client GROUP BY c.name ORDER BY c.name"
    ),
)
report(
    "list_source_load",
    "campaigns",
    "Campaign lists by source",
    (
        "SELECT source, COUNT(*) AS lists, SUM(record_count) AS records, "
        "SUM(status = 'ready') AS ready, SUM(status = 'exhausted') AS exhausted "
        "FROM campaign_list GROUP BY source ORDER BY source"
    ),
)
report(
    "lead_priority_mix",
    "campaigns",
    "Leads by priority",
    (
        "SELECT priority, COUNT(*) AS leads, SUM(status = 'converted') AS converted, "
        "SUM(attempts) AS attempts, SUM(status = 'do_not_call') AS do_not_call "
        "FROM lead GROUP BY priority ORDER BY priority"
    ),
    alert=("do_not_call", 2),
)
report(
    "attempt_outcome_load",
    "campaigns",
    "Lead attempts by outcome",
    (
        "SELECT outcome, COUNT(*) AS attempts, COUNT(DISTINCT lead) AS leads, "
        "COUNT(DISTINCT agent) AS agents, SUM(status = 'verified') AS verified "
        "FROM lead_attempt GROUP BY outcome ORDER BY outcome"
    ),
)
report(
    "script_version_load",
    "campaigns",
    "Scripts by version",
    (
        "SELECT version, COUNT(*) AS scripts, SUM(status = 'active') AS active, "
        "COUNT(DISTINCT queue) AS queues FROM script GROUP BY version ORDER BY version"
    ),
)
report(
    "article_category_load",
    "campaigns",
    "Knowledge articles by category",
    (
        "SELECT category, COUNT(*) AS articles, SUM(status = 'published') AS published, "
        "SUM(status = 'review_due') AS review_due, MIN(review_due_on) AS earliest_review "
        "FROM knowledge_article GROUP BY category ORDER BY category"
    ),
    alert=("review_due", 1),
)
report(
    "campaign_lead_depth",
    "campaigns",
    "Lead depth by campaign",
    (
        "SELECT k.name AS campaign, COUNT(DISTINCT l.id) AS lists, "
        "COUNT(d.id) AS leads, SUM(d.status = 'converted') AS converted, "
        "COALESCE(SUM(d.attempts), 0) AS attempts FROM campaign k "
        "LEFT JOIN campaign_list l ON l.campaign = k.id "
        "LEFT JOIN lead d ON d.list = l.id GROUP BY k.name ORDER BY k.name"
    ),
)
report(
    "agent_attempt_depth",
    "campaigns",
    "Attempt depth by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS attempts, COUNT(DISTINCT t.lead) AS leads, "
        "SUM(t.outcome = 'converted') AS conversions FROM lead_attempt t "
        "JOIN agent a ON a.id = t.agent GROUP BY a.name ORDER BY a.name"
    ),
)
