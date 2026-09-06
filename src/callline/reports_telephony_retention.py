"""Report declarations: recording consent, retention, and legal hold.

Depth over recordings the base telephony reports do not give: consent
coverage per queue and status, the retention expiry pipeline in day
bands, legal-hold load, duration and age bands, retention windows,
policy coverage, and how many calls carry a recording at all. Day
differences are ``(unixepoch(a) - unixepoch(b)) / 86400`` against the
bound ``:as_of`` parameter, never the wall clock; ratios are integer
basis points by cross-multiplication so figures stay exact.
"""

from callline.reports_engine import report

report(
    "recording_consent_coverage_by_queue",
    "telephony",
    "Recording consent coverage by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS recordings, "
        "SUM(CASE WHEN r.consent = 1 THEN 1 ELSE 0 END) AS consented, "
        "SUM(CASE WHEN r.consent = 0 THEN 1 ELSE 0 END) AS not_consented, "
        "SUM(CASE WHEN r.consent = 1 THEN 1 ELSE 0 END) * 10000 / COUNT(*) AS consent_bp, "
        "SUM(r.duration_seconds) AS seconds, "
        "SUM(CASE WHEN r.consent = 0 THEN r.duration_seconds ELSE 0 END) "
        "AS unconsented_seconds "
        "FROM recording r JOIN call c ON c.id = r.call JOIN queue q ON q.id = c.queue "
        "WHERE r.status != 'deleted' GROUP BY q.name "
        "ORDER BY consent_bp, q.name"
    ),
    alert=("not_consented", 0),
)

report(
    "recording_consent_by_status",
    "telephony",
    "Recording consent by status",
    (
        "SELECT status, COUNT(*) AS recordings, "
        "SUM(CASE WHEN consent = 1 THEN 1 ELSE 0 END) AS consented, "
        "SUM(CASE WHEN consent = 0 THEN 1 ELSE 0 END) AS not_consented, "
        "SUM(CASE WHEN consent = 1 THEN 1 ELSE 0 END) * 10000 / COUNT(*) AS consent_bp, "
        "COUNT(*) * 10000 / (SELECT COUNT(*) FROM recording) AS share_bp, "
        "SUM(duration_seconds) AS seconds "
        "FROM recording GROUP BY status ORDER BY status"
    ),
    alert=("not_consented", 0),
)

report(
    "retention_expiry_pipeline_by_queue",
    "telephony",
    "Retention expiry pipeline by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS recordings, "
        "SUM(CASE WHEN r.status IN ('stored', 'reviewed') "
        "AND (unixepoch(r.retention_until) - unixepoch(:as_of)) / 86400 < 0 "
        "THEN 1 ELSE 0 END) AS overdue, "
        "SUM(CASE WHEN r.status IN ('stored', 'reviewed') "
        "AND (unixepoch(r.retention_until) - unixepoch(:as_of)) / 86400 BETWEEN 0 AND 30 "
        "THEN 1 ELSE 0 END) AS due_within_30d, "
        "SUM(CASE WHEN r.status IN ('stored', 'reviewed') "
        "AND (unixepoch(r.retention_until) - unixepoch(:as_of)) / 86400 BETWEEN 31 AND 90 "
        "THEN 1 ELSE 0 END) AS due_31_to_90d, "
        "SUM(CASE WHEN r.status IN ('stored', 'reviewed') "
        "AND (unixepoch(r.retention_until) - unixepoch(:as_of)) / 86400 > 90 "
        "THEN 1 ELSE 0 END) AS due_later, "
        "SUM(CASE WHEN r.status = 'legal_hold' THEN 1 ELSE 0 END) AS legal_hold "
        "FROM recording r JOIN call c ON c.id = r.call JOIN queue q ON q.id = c.queue "
        "WHERE r.status != 'deleted' GROUP BY q.name "
        "ORDER BY overdue DESC, due_within_30d DESC, q.name"
    ),
    alert=("overdue", 0),
)

report(
    "retention_policy_coverage",
    "telephony",
    "Retention policy coverage by category",
    (
        "SELECT category, COUNT(*) AS policies, "
        "SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END) AS active, "
        "SUM(CASE WHEN status = 'draft' THEN 1 ELSE 0 END) AS draft, "
        "SUM(CASE WHEN status = 'superseded' THEN 1 ELSE 0 END) AS superseded, "
        "MIN(retain_days) AS min_retain_days, MAX(retain_days) AS max_retain_days, "
        "SUM(retain_days) / COUNT(*) AS avg_retain_days, "
        "COUNT(DISTINCT legal_basis) AS legal_bases, "
        "SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END) * 10000 / COUNT(*) AS active_bp "
        "FROM retention_policy GROUP BY category ORDER BY active_bp, category"
    ),
    alert=("draft", 0),
)

report(
    "legal_hold_load_by_queue",
    "telephony",
    "Legal hold load by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS recordings, "
        "SUM(CASE WHEN r.status = 'legal_hold' THEN 1 ELSE 0 END) AS legal_hold, "
        "SUM(CASE WHEN r.status = 'legal_hold' THEN r.duration_seconds ELSE 0 END) "
        "AS hold_seconds, "
        "SUM(CASE WHEN r.status = 'legal_hold' THEN 1 ELSE 0 END) * 10000 / COUNT(*) "
        "AS hold_bp, "
        "COALESCE(MAX(CASE WHEN r.status = 'legal_hold' "
        "THEN (unixepoch(:as_of) - unixepoch(r.recorded_at)) / 86400 END), 0) "
        "AS oldest_hold_days "
        "FROM recording r JOIN call c ON c.id = r.call JOIN queue q ON q.id = c.queue "
        "WHERE r.status != 'deleted' GROUP BY q.name "
        "ORDER BY legal_hold DESC, q.name"
    ),
    alert=("hold_bp", 5000),
)

report(
    "recording_duration_bands_by_queue",
    "telephony",
    "Recording duration bands by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS recordings, "
        "SUM(CASE WHEN r.duration_seconds < 60 THEN 1 ELSE 0 END) AS under_1m, "
        "SUM(CASE WHEN r.duration_seconds BETWEEN 60 AND 299 THEN 1 ELSE 0 END) "
        "AS from_1_to_5m, "
        "SUM(CASE WHEN r.duration_seconds BETWEEN 300 AND 899 THEN 1 ELSE 0 END) "
        "AS from_5_to_15m, "
        "SUM(CASE WHEN r.duration_seconds >= 900 THEN 1 ELSE 0 END) AS over_15m, "
        "SUM(r.duration_seconds) AS seconds, "
        "SUM(r.duration_seconds) / COUNT(*) AS avg_seconds, "
        "SUM(CASE WHEN r.duration_seconds >= 900 THEN 1 ELSE 0 END) * 10000 / COUNT(*) "
        "AS long_bp "
        "FROM recording r JOIN call c ON c.id = r.call JOIN queue q ON q.id = c.queue "
        "WHERE r.status != 'deleted' GROUP BY q.name "
        "ORDER BY long_bp DESC, q.name"
    ),
    alert=("long_bp", 5000),
)

report(
    "recording_age_bands_by_status",
    "telephony",
    "Recording age bands by status",
    (
        "SELECT status, COUNT(*) AS recordings, "
        "SUM(CASE WHEN (unixepoch(:as_of) - unixepoch(recorded_at)) / 86400 < 30 "
        "THEN 1 ELSE 0 END) AS under_30d, "
        "SUM(CASE WHEN (unixepoch(:as_of) - unixepoch(recorded_at)) / 86400 "
        "BETWEEN 30 AND 90 THEN 1 ELSE 0 END) AS from_30_to_90d, "
        "SUM(CASE WHEN (unixepoch(:as_of) - unixepoch(recorded_at)) / 86400 "
        "BETWEEN 91 AND 365 THEN 1 ELSE 0 END) AS from_91_to_365d, "
        "SUM(CASE WHEN (unixepoch(:as_of) - unixepoch(recorded_at)) / 86400 > 365 "
        "THEN 1 ELSE 0 END) AS over_365d, "
        "MAX((unixepoch(:as_of) - unixepoch(recorded_at)) / 86400) AS oldest_age_days "
        "FROM recording WHERE status != 'deleted' GROUP BY status ORDER BY status"
    ),
    alert=("over_365d", 0),
)

report(
    "retention_window_by_queue",
    "telephony",
    "Retention window by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS recordings, "
        "MIN((unixepoch(r.retention_until) - unixepoch(:as_of)) / 86400) "
        "AS min_days_remaining, "
        "MAX((unixepoch(r.retention_until) - unixepoch(:as_of)) / 86400) "
        "AS max_days_remaining, "
        "SUM((unixepoch(r.retention_until) - unixepoch(r.recorded_at)) / 86400) / COUNT(*) "
        "AS avg_window_days, "
        "SUM(CASE WHEN r.status IN ('stored', 'reviewed') "
        "AND (unixepoch(r.retention_until) - unixepoch(:as_of)) / 86400 < 0 "
        "THEN 1 ELSE 0 END) AS overdue, "
        "SUM(CASE WHEN r.status = 'legal_hold' THEN 1 ELSE 0 END) AS legal_hold "
        "FROM recording r JOIN call c ON c.id = r.call JOIN queue q ON q.id = c.queue "
        "WHERE r.status != 'deleted' GROUP BY q.name "
        "ORDER BY min_days_remaining, q.name"
    ),
    alert=("overdue", 0),
)

report(
    "call_recording_coverage_by_queue",
    "telephony",
    "Call recording coverage by queue",
    (
        "SELECT q.name AS queue, COUNT(DISTINCT c.id) AS calls, "
        "COUNT(DISTINCT CASE WHEN r.id IS NOT NULL AND r.status != 'deleted' "
        "THEN c.id END) AS recorded_calls, "
        "COUNT(CASE WHEN r.status != 'deleted' THEN r.id END) AS recordings, "
        "COUNT(DISTINCT c.id) - COUNT(DISTINCT CASE WHEN r.id IS NOT NULL "
        "AND r.status != 'deleted' THEN c.id END) AS unrecorded_calls, "
        "COUNT(DISTINCT CASE WHEN r.id IS NOT NULL AND r.status != 'deleted' "
        "THEN c.id END) * 10000 / COUNT(DISTINCT c.id) AS coverage_bp "
        "FROM call c JOIN queue q ON q.id = c.queue "
        "LEFT JOIN recording r ON r.call = c.id "
        "GROUP BY q.name ORDER BY coverage_bp, q.name"
    ),
    alert=("unrecorded_calls", 0),
)
