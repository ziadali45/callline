"""Report declarations: campaigns."""

from callline.reports_engine import declare
from callline.specs import ReportSpec

declare(
    ReportSpec(
        name="campaigns_by_status",
        group="campaigns",
        title="Campaigns by status",
        sql=(
            "SELECT status, COUNT(*) AS campaigns, SUM(budget) AS budget_cents FROM "
            "campaign GROUP BY status ORDER BY status "
        ),
    )
)

declare(
    ReportSpec(
        name="lead_funnel",
        group="campaigns",
        title="Lead funnel by status",
        sql=("SELECT status, COUNT(*) AS leads FROM lead GROUP BY status ORDER BY leads DESC "),
    )
)

declare(
    ReportSpec(
        name="lead_attempt_outcomes",
        group="campaigns",
        title="Lead attempt outcomes",
        sql=(
            "SELECT outcome, COUNT(*) AS attempts FROM lead_attempt GROUP BY outcome "
            "ORDER BY attempts DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="campaign_conversion",
        group="campaigns",
        title="Conversions by campaign",
        sql=(
            "SELECT c.name AS campaign, c.target_conversions, COUNT(l.id) AS "
            "converted FROM campaign c LEFT JOIN campaign_list cl ON cl.campaign = "
            "c.id LEFT JOIN lead l ON l.list = cl.id AND l.status = 'converted' GROUP "
            "BY c.name, c.target_conversions ORDER BY converted DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="lists_by_source",
        group="campaigns",
        title="Campaign lists by source",
        sql=(
            "SELECT source, COUNT(*) AS lists, SUM(record_count) AS records FROM "
            "campaign_list GROUP BY source ORDER BY records DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="scripts_live",
        group="campaigns",
        title="Live scripts by queue",
        sql=(
            "SELECT q.name AS queue, s.name AS script, s.version FROM script s LEFT "
            "JOIN queue q ON q.id = s.queue WHERE s.status = 'active' ORDER BY s.name "
        ),
    )
)

declare(
    ReportSpec(
        name="knowledge_review_due",
        group="campaigns",
        title="Knowledge articles due for review",
        sql=(
            "SELECT title, category, review_due_on FROM knowledge_article WHERE "
            "status IN ('published','review_due') AND review_due_on <= :until ORDER "
            "BY review_due_on "
        ),
    )
)

declare(
    ReportSpec(
        name="do_not_call_leads",
        group="campaigns",
        title="Do-not-call leads by list",
        sql=(
            "SELECT cl.name AS list, COUNT(*) AS leads FROM lead l JOIN campaign_list "
            "cl ON cl.id = l.list WHERE l.status = 'do_not_call' GROUP BY cl.name "
            "ORDER BY leads DESC "
        ),
        alert_column="leads",
        alert_above=0,
    )
)

declare(
    ReportSpec(
        name="lead_conversion_by_campaign",
        group="campaigns",
        title="Converted leads by campaign",
        sql=(
            "SELECT c.name AS campaign, COUNT(*) AS leads, SUM(CASE WHEN l.status "
            "= 'converted' THEN 1 ELSE 0 END) AS converted FROM lead l JOIN "
            "campaign_list cl ON cl.id = l.list JOIN campaign c ON c.id = "
            "cl.campaign GROUP BY c.name ORDER BY leads DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="attempts_by_outcome",
        group="campaigns",
        title="Lead attempts by outcome",
        sql=(
            "SELECT outcome, COUNT(*) AS attempts FROM lead_attempt GROUP BY "
            "outcome ORDER BY attempts DESC "
        ),
    )
)
