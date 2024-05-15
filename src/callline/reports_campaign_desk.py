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
