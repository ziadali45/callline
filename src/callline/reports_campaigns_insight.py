"""Report declarations: campaigns insight depth.

Second-order campaign views: client window load, list source yield,
lead priority/attempt shape, attempt hour profile, script version
span, knowledge review horizon, and per-campaign depth. Shares are
integer basis points; money stays in cents.
"""

from callline.reports_engine import report

report(
    "campaign_client_window_load",
    "campaigns",
    "Campaigns by client and start month",
    (
        "SELECT c.name AS client, substr(p.starts_on, 1, 7) AS start_month, "
        "COUNT(*) AS campaigns, SUM(p.budget) AS budget_cents, "
        "SUM(p.target_conversions) AS target_conversions, "
        "SUM(p.status = 'active') AS active_campaigns, "
        "SUM(p.status = 'paused') AS paused_campaigns, "
        "SUM(p.status = 'completed') AS completed_campaigns, "
        "MIN(p.starts_on) AS earliest_start, MAX(p.ends_on) AS latest_end "
        "FROM campaign p JOIN client c ON c.id = p.client "
        "GROUP BY c.name, start_month ORDER BY start_month, c.name"
    ),
    alert=("paused_campaigns", 1),
)

report(
    "campaign_list_source_yield",
    "campaigns",
    "Campaign list yield by source",
    (
        "SELECT l.source AS source, COUNT(DISTINCT l.id) AS lists, "
        "(SELECT COALESCE(SUM(l2.record_count), 0) FROM campaign_list l2 "
        "WHERE l2.source = l.source) AS record_count, COUNT(d.id) AS leads, "
        "COALESCE(SUM(d.status = 'converted'), 0) AS converted, "
        "COALESCE(SUM(d.status = 'do_not_call'), 0) AS do_not_call, "
        "COALESCE(SUM(d.status = 'exhausted'), 0) AS exhausted, "
        "COALESCE(SUM(d.status = 'converted'), 0) * 10000 / MAX(COUNT(d.id), 1) "
        "AS conversion_bp FROM campaign_list l LEFT JOIN lead d ON d.list = l.id "
        "GROUP BY l.source ORDER BY conversion_bp DESC, l.source"
    ),
    alert=("do_not_call", 5),
)

report(
    "lead_priority_attempt_shape",
    "campaigns",
    "Leads by priority and attempt band",
    (
        "SELECT priority, CASE WHEN attempts = 0 THEN 'none' "
        "WHEN attempts <= 2 THEN '1_2' WHEN attempts <= 4 THEN '3_4' ELSE '5_plus' END "
        "AS attempt_band, COUNT(*) AS leads, SUM(status = 'converted') AS converted, "
        "SUM(status = 'contacted') AS contacted, SUM(status = 'exhausted') AS exhausted, "
        "SUM(status = 'do_not_call') AS do_not_call, "
        "SUM(attempts) * 100 / COUNT(*) AS avg_attempts_x100 "
        "FROM lead GROUP BY priority, attempt_band ORDER BY priority, MIN(attempts)"
    ),
    alert=("exhausted", 3),
)

report(
    "lead_attempt_hour_outcome",
    "campaigns",
    "Lead attempts by hour and outcome",
    (
        "SELECT CAST(strftime('%H', attempted_at) AS INTEGER) AS attempt_hour, outcome, "
        "COUNT(*) AS attempts, COUNT(DISTINCT lead) AS leads, "
        "COUNT(DISTINCT agent) AS agents, SUM(status = 'verified') AS verified "
        "FROM lead_attempt GROUP BY attempt_hour, outcome "
        "ORDER BY attempt_hour, outcome"
    ),
    alert=("attempts", 20),
)

report(
    "script_version_span_by_queue",
    "campaigns",
    "Script versions by queue",
    (
        "SELECT COALESCE(q.name, 'no-queue') AS queue, COUNT(*) AS scripts, "
        "MIN(s.version) AS min_version, MAX(s.version) AS max_version, "
        "SUM(s.status = 'active') AS active_scripts, "
        "SUM(s.status = 'approved') AS approved_scripts, "
        "SUM(s.status = 'draft') AS draft_scripts, "
        "SUM(s.status = 'retired') AS retired_scripts, "
        "SUM(s.approved_by IS NOT NULL AND s.approved_by != '') AS with_approver "
        "FROM script s LEFT JOIN queue q ON q.id = s.queue "
        "GROUP BY q.name ORDER BY queue"
    ),
    alert=("draft_scripts", 2),
)

report(
    "knowledge_review_horizon_by_category",
    "campaigns",
    "Knowledge articles by category and review horizon",
    (
        "SELECT category, CASE WHEN status IN ('draft','archived') THEN status "
        "WHEN review_due_on < :as_of THEN 'overdue' "
        "WHEN review_due_on <= date(:as_of, '+30 days') THEN 'due_30d' ELSE 'later' END "
        "AS horizon, COUNT(*) AS articles, SUM(status = 'published') AS published, "
        "SUM(status = 'review_due') AS review_due, COUNT(DISTINCT author) AS authors, "
        "MIN(review_due_on) AS earliest_review_due "
        "FROM knowledge_article GROUP BY category, horizon "
        "ORDER BY earliest_review_due, category"
    ),
    alert=("review_due", 2),
)

report(
    "campaign_depth_by_campaign",
    "campaigns",
    "List, lead, and attempt depth by campaign",
    (
        "SELECT p.name AS campaign, p.status AS campaign_status, "
        "(SELECT COUNT(*) FROM campaign_list l WHERE l.campaign = p.id) AS lists, "
        "(SELECT COALESCE(SUM(l.record_count), 0) FROM campaign_list l "
        "WHERE l.campaign = p.id) AS record_count, "
        "(SELECT COUNT(*) FROM lead d JOIN campaign_list l ON l.id = d.list "
        "WHERE l.campaign = p.id) AS leads, "
        "(SELECT COUNT(*) FROM lead d JOIN campaign_list l ON l.id = d.list "
        "WHERE l.campaign = p.id AND d.status = 'converted') AS converted, "
        "(SELECT COUNT(*) FROM lead_attempt a JOIN lead d ON d.id = a.lead "
        "JOIN campaign_list l ON l.id = d.list WHERE l.campaign = p.id) AS attempts, "
        "p.budget AS budget_cents, p.target_conversions AS target_conversions "
        "FROM campaign p ORDER BY p.name"
    ),
    alert=("attempts", 50),
)

report(
    "lead_attempt_agent_outcome_mix",
    "campaigns",
    "Lead attempt outcomes by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS attempts, "
        "SUM(t.outcome = 'converted') AS converted, "
        "SUM(t.outcome = 'callback') AS callbacks, "
        "SUM(t.outcome = 'refused') AS refused, "
        "SUM(t.outcome IN ('no_answer','busy','wrong_number')) AS unreachable, "
        "SUM(t.outcome = 'converted') * 10000 / COUNT(*) AS conversion_bp, "
        "COUNT(DISTINCT t.lead) AS leads_touched "
        "FROM lead_attempt t JOIN agent a ON a.id = t.agent "
        "GROUP BY a.name ORDER BY conversion_bp DESC, a.name"
    ),
    alert=("refused", 5),
)
