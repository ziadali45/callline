"""Report declarations: campaigns."""

from callline.reports_engine import report

report(
    "campaigns_by_status",
    "campaigns",
    "Campaigns by status",
    (
        "SELECT status, COUNT(*) AS campaigns, SUM(budget) AS budget_cents FROM "
        "campaign GROUP BY status ORDER BY status "
    ),
)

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
    "campaign_conversion",
    "campaigns",
    "Conversions by campaign",
    (
        "SELECT c.name AS campaign, c.target_conversions, COUNT(l.id) AS converted "
        "FROM campaign c LEFT JOIN campaign_list cl ON cl.campaign = c.id LEFT JOIN "
        "lead l ON l.list = cl.id AND l.status = 'converted' GROUP BY c.name, "
        "c.target_conversions ORDER BY converted DESC "
    ),
)

report(
    "lists_by_source",
    "campaigns",
    "Campaign lists by source",
    (
        "SELECT source, COUNT(*) AS lists, SUM(record_count) AS records FROM "
        "campaign_list GROUP BY source ORDER BY records DESC "
    ),
)

report(
    "scripts_live",
    "campaigns",
    "Live scripts by queue",
    (
        "SELECT q.name AS queue, s.name AS script, s.version FROM script s LEFT "
        "JOIN queue q ON q.id = s.queue WHERE s.status = 'active' ORDER BY s.name "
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

report(
    "do_not_call_leads",
    "campaigns",
    "Do-not-call leads by list",
    (
        "SELECT cl.name AS list, COUNT(*) AS leads FROM lead l JOIN campaign_list "
        "cl ON cl.id = l.list WHERE l.status = 'do_not_call' GROUP BY cl.name ORDER "
        "BY leads DESC "
    ),
    alert=("leads", 0),
)

report(
    "lead_conversion_by_campaign",
    "campaigns",
    "Converted leads by campaign",
    (
        "SELECT c.name AS campaign, COUNT(*) AS leads, SUM(CASE WHEN l.status = "
        "'converted' THEN 1 ELSE 0 END) AS converted FROM lead l JOIN campaign_list "
        "cl ON cl.id = l.list JOIN campaign c ON c.id = cl.campaign GROUP BY c.name "
        "ORDER BY leads DESC "
    ),
)

report(
    "attempts_by_outcome",
    "campaigns",
    "Lead attempts by outcome",
    (
        "SELECT outcome, COUNT(*) AS attempts FROM lead_attempt GROUP BY outcome "
        "ORDER BY attempts DESC "
    ),
)
