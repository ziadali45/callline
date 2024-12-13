"""Report declarations: telephony."""

from callline.reports_engine import report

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

