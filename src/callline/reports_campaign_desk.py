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
        "SELECT CASE WHEN CAST(julianday(:as_of) - julianday(cl.loaded_on) AS INTEGER) "
        "<= 7 THEN '0-7' WHEN CAST(julianday(:as_of) - julianday(cl.loaded_on) AS "
        "INTEGER) <= 30 THEN '8-30' WHEN CAST(julianday(:as_of) - "
        "julianday(cl.loaded_on) AS INTEGER) <= 60 THEN '31-60' ELSE '61+' END AS "
        "bucket, COUNT(*) AS leads, SUM(l.attempts) AS attempts, "
        "SUM(CASE WHEN l.attempts = 0 THEN 1 ELSE 0 END) AS untouched FROM lead l "
        "JOIN campaign_list cl ON cl.id = l.list WHERE l.status IN "
        "('new','queued','contacted') GROUP BY bucket ORDER BY MIN(CAST("
        "julianday(:as_of) - julianday(cl.loaded_on) AS INTEGER))"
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
        "AS target_conversions, COUNT(l.id) AS converted, CASE WHEN "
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
        "SELECT c.name AS campaign, c.status AS status, CAST(julianday(c.ends_on) - "
        "julianday(c.starts_on) AS INTEGER) + 1 AS window_days, MIN(MAX(CAST("
        "julianday(:as_of) - julianday(c.starts_on) AS INTEGER) + 1, 0), CAST("
        "julianday(c.ends_on) - julianday(c.starts_on) AS INTEGER) + 1) AS "
        "elapsed_days, COUNT(l.id) AS converted, c.target_conversions AS "
        "target_conversions, CASE WHEN c.target_conversions = 0 THEN 0 ELSE "
        "COUNT(l.id) * 10000 / c.target_conversions END AS pace_bp, MIN(MAX(CAST("
        "julianday(:as_of) - julianday(c.starts_on) AS INTEGER) + 1, 0), CAST("
        "julianday(c.ends_on) - julianday(c.starts_on) AS INTEGER) + 1) * 10000 / "
        "(CAST(julianday(c.ends_on) - julianday(c.starts_on) AS INTEGER) + 1) AS "
        "elapsed_bp, MIN(MAX(CAST(julianday(:as_of) - julianday(c.starts_on) AS "
        "INTEGER) + 1, 0), CAST(julianday(c.ends_on) - julianday(c.starts_on) AS "
        "INTEGER) + 1) * 10000 / (CAST(julianday(c.ends_on) - julianday(c.starts_on) "
        "AS INTEGER) + 1) - CASE WHEN c.target_conversions = 0 THEN 0 ELSE "
        "COUNT(l.id) * 10000 / c.target_conversions END AS shortfall_bp FROM "
        "campaign c LEFT JOIN campaign_list cl ON cl.campaign = c.id LEFT JOIN lead "
        "l ON l.list = cl.id AND l.status = 'converted' WHERE c.status IN "
        "('active','paused') GROUP BY c.name, c.status, c.starts_on, c.ends_on, "
        "c.target_conversions ORDER BY shortfall_bp DESC, campaign"
    ),
    alert=("shortfall_bp", 0),
)

report(
    "do_not_call_compliance",
    "campaigns",
    "Do-not-call share and attempts by campaign",
    (
        "SELECT c.name AS campaign, COUNT(*) AS leads, SUM(CASE WHEN l.status = "
        "'do_not_call' THEN 1 ELSE 0 END) AS do_not_call, SUM(CASE WHEN l.status = "
        "'do_not_call' THEN 1 ELSE 0 END) * 10000 / COUNT(*) AS do_not_call_bp, "
        "SUM(CASE WHEN l.status = 'do_not_call' THEN l.attempts ELSE 0 END) AS "
        "attempts_on_do_not_call FROM lead l JOIN campaign_list cl ON cl.id = "
        "l.list JOIN campaign c ON c.id = cl.campaign GROUP BY c.name ORDER BY "
        "do_not_call_bp DESC, campaign"
    ),
    alert=("do_not_call_bp", 1000),
)

report(
    "consent_coverage_by_campaign",
    "campaigns",
    "Campaign-calling consent coverage by campaign",
    (
        "SELECT c.name AS campaign, COUNT(*) AS leads, SUM(CASE WHEN EXISTS "
        "(SELECT 1 FROM consent_record cr WHERE cr.customer_ref = l.phone_number "
        "AND cr.purpose = 'campaign_calling' AND cr.status = 'active' AND "
        "cr.granted = 1) THEN 1 ELSE 0 END) AS consented, SUM(CASE WHEN EXISTS "
        "(SELECT 1 FROM consent_record cr WHERE cr.customer_ref = l.phone_number "
        "AND cr.purpose = 'campaign_calling' AND cr.status = 'withdrawn') THEN 1 "
        "ELSE 0 END) AS withdrawn, SUM(CASE WHEN EXISTS (SELECT 1 FROM "
        "consent_record cr WHERE cr.customer_ref = l.phone_number AND cr.purpose = "
        "'campaign_calling' AND cr.status = 'active' AND cr.granted = 1) THEN 0 "
        "ELSE 1 END) AS uncovered FROM lead l JOIN campaign_list cl ON cl.id = "
        "l.list JOIN campaign c ON c.id = cl.campaign WHERE l.status IN "
        "('new','queued','contacted') GROUP BY c.name ORDER BY uncovered DESC, "
        "campaign"
    ),
    alert=("uncovered", 0),
)

report(
    "script_version_coverage",
    "campaigns",
    "Active script coverage by queue",
    (
        "SELECT q.name AS queue, q.status AS queue_status, COUNT(s.id) AS scripts, "
        "SUM(CASE WHEN s.status = 'active' THEN 1 ELSE 0 END) AS active_scripts, "
        "COALESCE(MAX(CASE WHEN s.status = 'active' THEN s.version END), 0) AS "
        "active_version, CASE WHEN SUM(CASE WHEN s.status = 'active' THEN 1 ELSE 0 "
        "END) = 0 THEN 1 ELSE 0 END AS missing_active_script FROM queue q LEFT JOIN "
        "script s ON s.queue = q.id GROUP BY q.name, q.status ORDER BY "
        "missing_active_script DESC, queue"
    ),
    alert=("missing_active_script", 0),
)

report(
    "script_superseded_versions",
    "campaigns",
    "Script versions superseded by a newer release",
    (
        "SELECT s.name AS script, COUNT(*) AS versions, MAX(s.version) AS "
        "highest_version, COALESCE(MAX(CASE WHEN s.status = 'active' THEN s.version "
        "END), 0) AS active_version, SUM(CASE WHEN s.status = 'retired' THEN 1 ELSE "
        "0 END) AS retired, SUM(CASE WHEN s.status IN ('draft','approved') THEN 1 "
        "ELSE 0 END) AS pending, CASE WHEN COALESCE(MAX(CASE WHEN s.status = "
        "'active' THEN s.version END), 0) > 0 AND COALESCE(MAX(CASE WHEN s.status "
        "= 'active' THEN s.version END), 0) < MAX(s.version) THEN 1 ELSE 0 END AS "
        "stale_active FROM script s GROUP BY s.name ORDER BY stale_active DESC, "
        "script"
    ),
    alert=("stale_active", 0),
)

report(
    "knowledge_review_backlog",
    "campaigns",
    "Knowledge review backlog by category",
    (
        "SELECT ka.category AS category, COUNT(*) AS live_articles, SUM(CASE WHEN "
        "ka.review_due_on < :as_of THEN 1 ELSE 0 END) AS overdue, SUM(CASE WHEN "
        "ka.review_due_on >= :as_of AND CAST(julianday(ka.review_due_on) - "
        "julianday(:as_of) AS INTEGER) <= 30 THEN 1 ELSE 0 END) AS due_within_30, "
        "MIN(ka.review_due_on) AS oldest_due_on, MAX(CASE WHEN ka.review_due_on < "
        ":as_of THEN CAST(julianday(:as_of) - julianday(ka.review_due_on) AS "
        "INTEGER) ELSE 0 END) AS max_overdue_days FROM knowledge_article ka WHERE "
        "ka.status IN ('published','review_due') GROUP BY ka.category ORDER BY "
        "overdue DESC, category"
    ),
    alert=("overdue", 0),
)

report(
    "sale_disposition_coverage",
    "campaigns",
    "Sale and callback disposition coverage by category",
    (
        "SELECT d.category AS category, COUNT(*) AS dispositions, SUM(CASE WHEN "
        "d.status = 'active' THEN 1 ELSE 0 END) AS active, SUM(CASE WHEN d.status "
        "= 'active' AND d.counts_as_sale = 1 THEN 1 ELSE 0 END) AS active_sales, "
        "SUM(CASE WHEN d.status = 'active' AND d.requires_callback = 1 THEN 1 ELSE "
        "0 END) AS active_callbacks, SUM(CASE WHEN d.status = 'retired' THEN 1 ELSE "
        "0 END) AS retired, CASE WHEN SUM(CASE WHEN d.status = 'active' AND "
        "d.counts_as_sale = 1 THEN 1 ELSE 0 END) = 0 THEN 1 ELSE 0 END AS "
        "missing_sale_disposition FROM disposition d GROUP BY d.category ORDER BY "
        "missing_sale_disposition DESC, category"
    ),
    alert=("missing_sale_disposition", 0),
)

report(
    "agent_attempt_productivity",
    "campaigns",
    "Agent lead-attempt productivity",
    (
        "SELECT a.name AS agent, a.status AS agent_status, COUNT(la.id) AS "
        "attempts, COUNT(DISTINCT la.lead) AS leads_touched, SUM(CASE WHEN "
        "la.outcome = 'converted' THEN 1 ELSE 0 END) AS conversions, CASE WHEN "
        "COUNT(la.id) = 0 THEN 0 ELSE SUM(CASE WHEN la.outcome = 'converted' THEN 1 "
        "ELSE 0 END) * 10000 / COUNT(la.id) END AS conversion_bp, SUM(CASE WHEN "
        "la.outcome = 'refused' THEN 1 ELSE 0 END) AS refused, SUM(CASE WHEN "
        "la.outcome = 'no_answer' THEN 1 ELSE 0 END) AS no_answer FROM agent a LEFT "
        "JOIN lead_attempt la ON la.agent = a.id GROUP BY a.name, a.status ORDER BY "
        "attempts DESC, agent"
    ),
)

report(
    "agent_attempt_outcome_mix",
    "campaigns",
    "Agent attempt outcome mix",
    (
        "SELECT a.name AS agent, la.outcome AS outcome, COUNT(*) AS attempts, "
        "COUNT(*) * 10000 / SUM(COUNT(*)) OVER (PARTITION BY a.name) AS share_bp "
        "FROM lead_attempt la JOIN agent a ON a.id = la.agent GROUP BY a.name, "
        "la.outcome ORDER BY agent, attempts DESC, outcome"
    ),
)

report(
    "client_queue_script_coverage",
    "campaigns",
    "Client queue and active-script coverage",
    (
        "SELECT cl.name AS client, COUNT(DISTINCT q.id) AS queues, COUNT(DISTINCT "
        "CASE WHEN q.status = 'active' THEN q.id END) AS active_queues, "
        "COUNT(DISTINCT CASE WHEN s.status = 'active' THEN q.id END) AS "
        "queues_with_active_script, COUNT(DISTINCT CASE WHEN q.status = 'active' "
        "THEN q.id END) - COUNT(DISTINCT CASE WHEN q.status = 'active' AND "
        "s.status = 'active' THEN q.id END) AS uncovered_active_queues FROM client "
        "cl LEFT JOIN queue q ON q.client = cl.id LEFT JOIN script s ON s.queue = "
        "q.id GROUP BY cl.name ORDER BY uncovered_active_queues DESC, client"
    ),
    alert=("uncovered_active_queues", 0),
)
