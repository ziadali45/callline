"""Scheduling second review reports: cover, absence, and holiday views.

Break totals compare planned minutes with shift counts; absence and
leave views group by kind so cover pressure stays visible by cause.
"""

from callline.reports_engine import report

report(
    "shift_queue_load_review",
    "scheduling",
    "Scheduled shift load per queue",
    (
        "SELECT q.code AS queue, COUNT(s.id) AS shifts, SUM(s.status = 'scheduled') "
        "AS scheduled, SUM(s.status = 'completed') AS completed, "
        "SUM(s.planned_break_minutes) AS break_minutes, COUNT(DISTINCT s.agent) AS "
        "agents FROM queue q JOIN shift s ON s.queue = q.id GROUP BY q.id ORDER BY "
        "shifts DESC, q.code"
    ),
)

report(
    "swap_outcome_review",
    "scheduling",
    "Shift swaps by outcome",
    (
        "SELECT status, COUNT(*) AS swaps, COUNT(DISTINCT requester) AS requesters, "
        "COUNT(DISTINCT cover) AS covers FROM shift_swap GROUP BY status ORDER BY "
        "status"
    ),
)

report(
    "absence_cause_mix_review",
    "scheduling",
    "Absences by kind",
    (
        "SELECT kind, COUNT(*) AS absences, SUM(status = 'verified') AS verified, "
        "COUNT(DISTINCT agent) AS agents, MIN(absence_date) AS first_date, "
        "MAX(absence_date) AS last_date FROM absence GROUP BY kind ORDER BY kind"
    ),
)

report(
    "leave_kind_balance_review",
    "scheduling",
    "Leave days by kind and status",
    (
        "SELECT kind, status, COUNT(*) AS requests, SUM(days) AS days, COUNT(DISTINCT "
        "agent) AS agents FROM leave_request GROUP BY kind, status ORDER BY kind, "
        "status"
    ),
)

report(
    "overtime_multiplier_review",
    "scheduling",
    "Overtime by rate multiplier",
    (
        "SELECT rate_multiplier_pct, COUNT(*) AS requests, SUM(hours) AS hours, "
        "SUM(status = 'worked') AS worked, COUNT(DISTINCT agent) AS agents FROM "
        "overtime_request GROUP BY rate_multiplier_pct ORDER BY rate_multiplier_pct"
    ),
)

report(
    "holiday_site_review",
    "scheduling",
    "Holidays by site",
    (
        "SELECT s.code AS site, COUNT(h.id) AS holidays, SUM(h.paid) AS "
        "paid_holidays, SUM(h.status = 'observed') AS observed, MIN(h.holiday_date) "
        "AS first_holiday FROM site s JOIN holiday h ON h.site = s.id GROUP BY s.id "
        "ORDER BY s.code"
    ),
)
