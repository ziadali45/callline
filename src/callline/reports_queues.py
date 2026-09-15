"""Report declarations: queues."""

from callline.reports_engine import report

report(
    "queues_by_channel",
    "queues",
    "Queue count per channel",
    "SELECT channel, COUNT(*) AS queues FROM queue GROUP BY channel ORDER BY channel",
)

report(
    "sla_breaches_by_queue",
    "queues",
    "Queues whose snapshots miss target",
    (
        "SELECT q.name AS queue, COUNT(*) AS snapshots FROM service_snapshot s JOIN "
        "queue q ON q.id = s.queue JOIN sla_policy p ON p.queue = q.id WHERE "
        "s.offered > 0 AND s.answered * 100 < p.answer_pct * s.offered GROUP BY "
        "q.name ORDER BY snapshots DESC "
    ),
    alert=("snapshots", 3),
)
