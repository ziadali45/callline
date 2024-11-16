"""Report declarations: telephony."""

from callline.reports_engine import report

report(
    "ivr_flows_live",
    "telephony",
    "Live IVR flows",
    (
        "SELECT f.name, f.version, q.name AS queue, f.entry_number FROM ivr_flow f "
        "JOIN queue q ON q.id = f.queue WHERE f.status = 'live' ORDER BY f.name "
    ),
)

report(
    "ivr_nodes_by_kind",
    "telephony",
    "IVR nodes by kind",
    (
        "SELECT kind, COUNT(*) AS nodes FROM ivr_node WHERE status = 'active' GROUP "
        "BY kind ORDER BY nodes DESC "
    ),
)

report(
    "recordings_past_retention",
    "telephony",
    "Recordings past retention",
    (
        "SELECT r.code, r.retention_until, r.duration_seconds FROM recording r "
        "WHERE r.status IN ('stored','reviewed') AND r.retention_until < :as_of "
        "ORDER BY r.retention_until "
    ),
    alert=("duration_seconds", 0),
)

report(
    "trunk_utilisation_headroom",
    "telephony",
    "Trunk channel headroom",
    (
        "SELECT t.name AS trunk, t.channels, COUNT(e.id) AS assigned_extensions, "
        "t.channels - COUNT(e.id) AS headroom_channels FROM trunk t LEFT JOIN "
        "extension e ON e.site = t.site AND e.status = 'assigned' GROUP BY "
        "t.name, t.channels ORDER BY headroom_channels DESC "
    ),
)

