"""Campaigns review reports: funnel yield, list burn, script currency.

Conversion ratios are basis points from integer counts; budget burn
compares declared budget with target conversions, never floats.
"""

from callline.reports_engine import report

report(
    "campaign_funnel_review",
    "campaigns",
    "Lead funnel yield per campaign",
    (
        "SELECT c.code AS campaign, c.name AS name, c.status AS status, (SELECT "
        "COUNT(*) FROM lead l JOIN campaign_list cl ON cl.id = l.list WHERE "
        "cl.campaign = c.id) AS leads, (SELECT COUNT(*) FROM lead l JOIN "
        "campaign_list cl ON cl.id = l.list WHERE cl.campaign = c.id AND l.status = "
        "'converted') AS converted, (SELECT COUNT(*) FROM lead l JOIN campaign_list "
        "cl ON cl.id = l.list WHERE cl.campaign = c.id AND l.status = 'do_not_call') "
        "AS do_not_call, CASE WHEN (SELECT COUNT(*) FROM lead l JOIN campaign_list cl "
        "ON cl.id = l.list WHERE cl.campaign = c.id) > 0 THEN (SELECT COUNT(*) FROM "
        "lead l JOIN campaign_list cl ON cl.id = l.list WHERE cl.campaign = c.id AND "
        "l.status = 'converted') * 10000 / (SELECT COUNT(*) FROM lead l JOIN "
        "campaign_list cl ON cl.id = l.list WHERE cl.campaign = c.id) ELSE 0 END AS "
        "conversion_bp, c.target_conversions AS target_conversions, c.budget AS "
        "budget FROM campaign c ORDER BY c.code"
    ),
)

report(
    "campaign_list_burn_review",
    "campaigns",
    "Campaign list burn against loaded records",
    (
        "SELECT cl.code AS list, cl.name AS name, cl.status AS status, "
        "cl.record_count AS record_count, (SELECT COUNT(*) FROM lead l WHERE l.list = "
        "cl.id) AS leads, (SELECT COUNT(*) FROM lead l WHERE l.list = cl.id AND "
        "l.status IN ('converted','exhausted','do_not_call')) AS terminal_leads, "
        "(SELECT COALESCE(SUM(l.attempts), 0) FROM lead l WHERE l.list = cl.id) AS "
        "attempts, cl.source AS source FROM campaign_list cl ORDER BY cl.code"
    ),
)

report(
    "lead_attempt_outcome_review",
    "campaigns",
    "Lead attempt outcomes",
    (
        "SELECT outcome, status, COUNT(*) AS attempts, COUNT(DISTINCT lead) AS leads, "
        "COUNT(DISTINCT agent) AS agents, MIN(attempted_at) AS first_attempt, "
        "MAX(attempted_at) AS last_attempt FROM lead_attempt GROUP BY outcome, status "
        "ORDER BY outcome, status"
    ),
)

report(
    "lead_priority_review",
    "campaigns",
    "Open leads by priority",
    (
        "SELECT priority, COUNT(*) AS leads, SUM(attempts) AS attempts, MAX(attempts) "
        "AS most_attempts, SUM(status = 'queued') AS queued, SUM(status = "
        "'contacted') AS contacted FROM lead WHERE status IN "
        "('new','queued','contacted') GROUP BY priority ORDER BY priority"
    ),
)

report(
    "script_currency_review",
    "campaigns",
    "Script versions per queue",
    (
        "SELECT q.code AS queue, COUNT(s.id) AS scripts, COALESCE(SUM(s.status = "
        "'active'), 0) AS active_scripts, MAX(s.version) AS highest_version, MAX(CASE "
        "WHEN s.status = 'active' THEN s.version END) AS active_version FROM queue q "
        "LEFT JOIN script s ON s.queue = q.id GROUP BY q.id ORDER BY q.code"
    ),
)

report(
    "knowledge_review_horizon",
    "campaigns",
    "Knowledge articles by review horizon",
    (
        "SELECT CASE WHEN review_due_on < :as_of THEN 'overdue' WHEN review_due_on <= "
        "date(:as_of, '+30 days') THEN 'within_30d' WHEN review_due_on <= "
        "date(:as_of, '+90 days') THEN 'within_90d' ELSE 'later' END AS horizon, "
        "COUNT(*) AS articles, SUM(status = 'published') AS published, COUNT(DISTINCT "
        "category) AS categories, MIN(review_due_on) AS earliest_due FROM "
        "knowledge_article WHERE status <> 'archived' GROUP BY horizon ORDER BY "
        "earliest_due"
    ),
)

report(
    "campaign_client_spend_review",
    "campaigns",
    "Campaign budget and target by client",
    (
        "SELECT cl.code AS client, COUNT(c.id) AS campaigns, SUM(c.status = 'active') "
        "AS active_campaigns, SUM(c.budget) AS budget, SUM(c.target_conversions) AS "
        "target_conversions, SUM(c.budget) / MAX(SUM(c.target_conversions), 1) AS "
        "budget_per_target FROM client cl JOIN campaign c ON c.client = cl.id GROUP "
        "BY cl.id ORDER BY budget DESC, cl.code"
    ),
)

report(
    "agent_campaign_attempt_review",
    "campaigns",
    "Campaign attempts per agent",
    (
        "SELECT a.code AS agent, COUNT(t.id) AS attempts, COUNT(DISTINCT t.lead) AS "
        "leads, SUM(t.outcome = 'converted') AS converted, SUM(t.outcome = "
        "'converted') * 10000 / COUNT(t.id) AS conversion_bp, SUM(t.status = "
        "'verified') AS verified FROM agent a JOIN lead_attempt t ON t.agent = a.id "
        "GROUP BY a.id ORDER BY conversion_bp DESC, a.code"
    ),
)
