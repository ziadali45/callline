"""Report declarations: telephony."""

from callline.reports_engine import declare
from callline.specs import ReportSpec

declare(
    ReportSpec(
        name="trunks_by_provider",
        group="telephony",
        title="Trunk channels and cost by provider",
        sql=(
            "SELECT provider, COUNT(*) AS trunks, SUM(channels) AS channels, "
            "SUM(monthly_cost) AS monthly_cost_cents FROM trunk WHERE status = "
            "'active' GROUP BY provider ORDER BY channels DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="extensions_by_status",
        group="telephony",
        title="Extensions by status",
        sql=(
            "SELECT status, COUNT(*) AS extensions FROM extension GROUP BY status ORDER BY status "
        ),
    )
)

declare(
    ReportSpec(
        name="ivr_flows_live",
        group="telephony",
        title="Live IVR flows",
        sql=(
            "SELECT f.name, f.version, q.name AS queue, f.entry_number FROM ivr_flow "
            "f JOIN queue q ON q.id = f.queue WHERE f.status = 'live' ORDER BY f.name "
        ),
    )
)

declare(
    ReportSpec(
        name="ivr_nodes_by_kind",
        group="telephony",
        title="IVR nodes by kind",
        sql=(
            "SELECT kind, COUNT(*) AS nodes FROM ivr_node WHERE status = 'active' "
            "GROUP BY kind ORDER BY nodes DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="recordings_by_status",
        group="telephony",
        title="Recordings by status",
        sql=(
            "SELECT status, COUNT(*) AS recordings, SUM(duration_seconds) AS seconds "
            "FROM recording GROUP BY status ORDER BY status "
        ),
    )
)

declare(
    ReportSpec(
        name="recordings_past_retention",
        group="telephony",
        title="Recordings past retention",
        sql=(
            "SELECT r.code, r.retention_until, r.duration_seconds FROM recording r "
            "WHERE r.status IN ('stored','reviewed') AND r.retention_until < :as_of "
            "ORDER BY r.retention_until "
        ),
        alert_column="duration_seconds",
        alert_above=0,
    )
)

declare(
    ReportSpec(
        name="retention_policies",
        group="telephony",
        title="Retention policies by category",
        sql=(
            "SELECT category, COUNT(*) AS policies, MAX(retain_days) AS max_days FROM "
            "retention_policy WHERE status = 'active' GROUP BY category ORDER BY "
            "category "
        ),
    )
)

declare(
    ReportSpec(
        name="trunk_utilisation_headroom",
        group="telephony",
        title="Trunk channel headroom",
        sql=(
            "SELECT t.name AS trunk, t.channels, COUNT(c.id) AS completed_calls FROM "
            "trunk t LEFT JOIN call c ON c.status = 'completed' GROUP BY t.name, "
            "t.channels ORDER BY t.channels DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="extensions_by_site",
        group="telephony",
        title="Extensions by site and status",
        sql=(
            "SELECT s.name AS site, e.status, COUNT(*) AS extensions FROM "
            "extension e LEFT JOIN site s ON s.id = e.site GROUP BY s.name, "
            "e.status ORDER BY extensions DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="recordings_by_queue",
        group="telephony",
        title="Recordings by queue",
        sql=(
            "SELECT q.name AS queue, COUNT(*) AS recordings FROM recording r JOIN "
            "call c ON c.id = r.call JOIN queue q ON q.id = c.queue GROUP BY "
            "q.name ORDER BY recordings DESC "
        ),
    )
)
