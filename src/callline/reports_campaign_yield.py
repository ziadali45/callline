"""Second-order (continued) campaign desk reports: ageing, exhaustion, yield, pace.

Rates are integer basis points and money stays in cents; every ratio is
cross-multiplied in SQL so no float ever enters a reported figure.
"""

from callline.reports_engine import report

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
        "ka.review_due_on >= :as_of AND ((unixepoch(ka.review_due_on) - "
        "unixepoch(:as_of) )/86400) <= 30 THEN 1 ELSE 0 END) AS due_within_30, "
        "MIN(ka.review_due_on) AS oldest_due_on, MAX(CASE WHEN ka.review_due_on < "
        ":as_of THEN ((unixepoch(:as_of) - unixepoch(ka.review_due_on) )/86400) ELSE 0 END) "
        "AS max_overdue_days FROM knowledge_article ka WHERE "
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
