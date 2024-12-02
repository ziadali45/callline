"""Second-order campaign desk reports: ageing, exhaustion, yield, pace.

Rates are integer basis points and money stays in cents; every ratio is
cross-multiplied in SQL so no float ever enters a reported figure.
"""

from callline.reports_engine import report

report(
    "lead_ageing_buckets",
    "campaigns",
    "Open lead ageing by list load date",
    (
        "SELECT CASE WHEN ((unixepoch(:as_of) - unixepoch(cl.loaded_on) )/86400) "
        "<= 7 THEN '0-7' WHEN ((unixepoch(:as_of) - unixepoch(cl.loaded_on) )/86400) <= 30 "
        "THEN '8-30' WHEN ((unixepoch(:as_of) - "
        "unixepoch(cl.loaded_on) )/86400) <= 60 THEN '31-60' ELSE '61+' END AS "
        "bucket, COUNT(*) AS leads, SUM(l.attempts) AS attempts, "
        "SUM(CASE WHEN l.attempts = 0 THEN 1 ELSE 0 END) AS untouched FROM lead l "
        "JOIN campaign_list cl ON cl.id = l.list WHERE l.status IN "
        "('new','queued','contacted') GROUP BY bucket ORDER BY MIN(((unixepoch(:as_of) - "
        "unixepoch(cl.loaded_on) )/86400))"
    ),
)

report(
    "lead_attempt_exhaustion",
    "campaigns",
    "Lead attempt exhaustion by campaign",
    (
        "SELECT c.name AS campaign, COUNT(*) AS open_leads, SUM(CASE WHEN "
        "l.attempts >= 6 THEN 1 ELSE 0 END) AS at_cap, SUM(CASE WHEN l.attempts "
        "BETWEEN 4 AND 5 THEN 1 ELSE 0 END) AS near_cap, SUM(l.attempts) AS "
        "attempts, SUM(6 - MIN(l.attempts, 6)) AS attempts_remaining FROM lead l "
        "JOIN campaign_list cl ON cl.id = l.list JOIN campaign c ON c.id = "
        "cl.campaign WHERE l.status IN ('new','queued','contacted') GROUP BY c.name "
        "ORDER BY at_cap DESC, campaign"
    ),
    alert=("at_cap", 0),
)

report(
    "lead_exhaustion_by_list",
    "campaigns",
    "Lead exhaustion and yield by list",
    (
        "SELECT cl.name AS list, c.name AS campaign, COUNT(*) AS leads, "
        "SUM(CASE WHEN l.status = 'exhausted' THEN 1 ELSE 0 END) AS exhausted, "
        "SUM(CASE WHEN l.status = 'converted' THEN 1 ELSE 0 END) AS converted, "
        "SUM(CASE WHEN l.status IN ('new','queued','contacted') THEN 1 ELSE 0 END) "
        "AS open_leads, SUM(l.attempts) AS attempts, SUM(l.attempts) * 100 / "
        "COUNT(*) AS avg_attempts_x100 FROM lead l JOIN campaign_list cl ON cl.id = "
        "l.list JOIN campaign c ON c.id = cl.campaign GROUP BY cl.name, c.name "
        "ORDER BY exhausted DESC, list"
    ),
)

report(
    "conversion_by_list_source",
    "campaigns",
    "Lead conversion by list source",
    (
        "SELECT cl.source AS source, COUNT(DISTINCT cl.id) AS lists, COUNT(*) AS "
        "leads, SUM(CASE WHEN l.status = 'converted' THEN 1 ELSE 0 END) AS "
        "converted, SUM(CASE WHEN l.status = 'converted' THEN 1 ELSE 0 END) * "
        "10000 / COUNT(*) AS conversion_bp, SUM(l.attempts) AS attempts, "
        "SUM(CASE WHEN l.status = 'do_not_call' THEN 1 ELSE 0 END) AS do_not_call "
        "FROM lead l JOIN campaign_list cl ON cl.id = l.list GROUP BY cl.source "
        "ORDER BY conversion_bp DESC, source"
    ),
)

report(
    "conversion_by_lead_priority",
    "campaigns",
    "Lead conversion by priority",
    (
        "SELECT l.priority AS priority, COUNT(*) AS leads, SUM(CASE WHEN l.status "
        "= 'converted' THEN 1 ELSE 0 END) AS converted, SUM(CASE WHEN l.status = "
        "'converted' THEN 1 ELSE 0 END) * 10000 / COUNT(*) AS conversion_bp, "
        "SUM(CASE WHEN l.status = 'do_not_call' THEN 1 ELSE 0 END) AS do_not_call, "
        "SUM(l.attempts) AS attempts FROM lead l GROUP BY l.priority ORDER BY "
        "l.priority"
    ),
)

report(
    "list_yield_vs_records",
    "campaigns",
    "List yield against loaded record count",
    (
        "SELECT cl.name AS list, cl.source AS source, cl.record_count AS "
        "record_count, COUNT(l.id) AS leads_loaded, CASE WHEN cl.record_count = 0 "
        "THEN 0 ELSE COUNT(l.id) * 10000 / cl.record_count END AS loaded_bp, "
        "cl.record_count - COUNT(l.id) AS shortfall_records, SUM(CASE WHEN "
        "l.status = 'converted' THEN 1 ELSE 0 END) AS converted, SUM(CASE WHEN "
        "l.status IN ('new','queued','contacted') THEN 1 ELSE 0 END) AS open_leads "
        "FROM campaign_list cl LEFT JOIN lead l ON l.list = cl.id GROUP BY cl.name, "
        "cl.source, cl.record_count ORDER BY shortfall_records DESC, list"
    ),
    alert=("shortfall_records", 0),
)

report(
    "attempt_timing_by_campaign",
    "campaigns",
    "Attempt timing and spread by campaign",
    (
        "SELECT c.name AS campaign, COUNT(*) AS attempts, COUNT(DISTINCT la.lead) "
        "AS leads_touched, COUNT(DISTINCT la.agent) AS agents, COUNT(*) * 100 / "
        "COUNT(DISTINCT la.lead) AS attempts_per_lead_x100, MIN(la.attempted_at) "
        "AS first_attempt_at, MAX(la.attempted_at) AS last_attempt_at FROM "
        "lead_attempt la JOIN lead l ON l.id = la.lead JOIN campaign_list cl ON "
        "cl.id = l.list JOIN campaign c ON c.id = cl.campaign GROUP BY c.name "
        "ORDER BY attempts DESC, campaign"
    ),
)

report(
    "cost_per_conversion_by_campaign",
    "campaigns",
    "Budget cost per conversion against target",
    (
        "SELECT c.name AS campaign, c.budget AS budget_cents, c.target_conversions "
        "AS target_conversions, COUNT(l.id) AS converted, "
        "(SELECT COUNT(*) FROM lead all_leads JOIN campaign_list owner_list "
        "ON owner_list.id = all_leads.list WHERE owner_list.campaign = c.id) AS leads, "
        "CASE WHEN "
        "c.target_conversions = 0 THEN 0 ELSE c.budget / c.target_conversions END "
        "AS budget_per_target_cents, CASE WHEN COUNT(l.id) = 0 THEN 0 ELSE c.budget "
        "/ COUNT(l.id) END AS cost_per_conversion_cents, CASE WHEN COUNT(l.id) = 0 "
        "OR c.target_conversions = 0 THEN 0 ELSE c.target_conversions * 10000 / "
        "COUNT(l.id) END AS cost_vs_plan_bp FROM campaign c LEFT JOIN campaign_list "
        "cl ON cl.campaign = c.id LEFT JOIN lead l ON l.list = cl.id AND l.status "
        "= 'converted' GROUP BY c.name, c.budget, c.target_conversions ORDER BY "
        "cost_vs_plan_bp DESC, campaign"
    ),
    alert=("cost_vs_plan_bp", 10000),
)

report(
    "campaign_budget_by_client",
    "campaigns",
    "Campaign budget and targets by client",
    (
        "SELECT cl.name AS client, COUNT(*) AS campaigns, SUM(CASE WHEN c.status = "
        "'active' THEN 1 ELSE 0 END) AS active_campaigns, SUM(c.budget) AS "
        "budget_cents, SUM(c.target_conversions) AS target_conversions, CASE WHEN "
        "SUM(c.target_conversions) = 0 THEN 0 ELSE SUM(c.budget) / "
        "SUM(c.target_conversions) END AS budget_per_target_cents FROM campaign c "
        "JOIN client cl ON cl.id = c.client GROUP BY cl.name ORDER BY budget_cents "
        "DESC, client"
    ),
)

report(
    "campaign_pace_vs_target",
    "campaigns",
    "Campaign pace against conversion target",
    (
        "SELECT c.name AS campaign, c.status AS status, ((unixepoch(c.ends_on) - "
        "unixepoch(c.starts_on) )/86400) + 1 AS window_days, MIN(MAX(((unixepoch(:as_of) - "
        "unixepoch(c.starts_on) )/86400) + 1, 0), ((unixepoch(c.ends_on) - "
        "unixepoch(c.starts_on) )/86400) + 1) AS "
        "elapsed_days, COUNT(l.id) AS converted, c.target_conversions AS "
        "target_conversions, CASE WHEN c.target_conversions = 0 THEN 0 ELSE "
        "COUNT(l.id) * 10000 / c.target_conversions END AS pace_bp, "
        "MIN(MAX(((unixepoch(:as_of) - unixepoch(c.starts_on) )/86400) + 1, 0), "
        "((unixepoch(c.ends_on) - unixepoch(c.starts_on) )/86400) + 1) * 10000 / "
        "(((unixepoch(c.ends_on) - unixepoch(c.starts_on) )/86400) + 1) AS "
        "elapsed_bp, MIN(MAX(((unixepoch(:as_of) - unixepoch(c.starts_on) )/86400) + 1, 0), "
        "((unixepoch(c.ends_on) - unixepoch(c.starts_on) )/86400) + 1) * 10000 / "
        "(((unixepoch(c.ends_on) - unixepoch(c.starts_on) "
        ")/86400) + 1) - CASE WHEN c.target_conversions = 0 THEN 0 ELSE "
        "COUNT(l.id) * 10000 / c.target_conversions END AS shortfall_bp FROM "
        "campaign c LEFT JOIN campaign_list cl ON cl.campaign = c.id LEFT JOIN lead "
        "l ON l.list = cl.id AND l.status = 'converted' WHERE c.status IN "
        "('active','paused') GROUP BY c.name, c.status, c.starts_on, c.ends_on, "
        "c.target_conversions ORDER BY shortfall_bp DESC, campaign"
    ),
    alert=("shortfall_bp", 0),
)
