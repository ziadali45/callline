"""people dependent and parent-context audit reports."""

from callline.reports_engine import report

report(
    "agent_dependents_audit",
    "people",
    "agent dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(DISTINCT t.id) AS records, COUNT(DISTINCT c0.id) AS "
        "team_member_records, COALESCE(SUM(c0.status NOT IN ('left')),0) AS team_member_open, "
        "COUNT(DISTINCT c1.id) AS agent_skill_records, COALESCE(SUM(c1.status NOT IN "
        "('revoked')),0) AS agent_skill_open, COALESCE(SUM(c1.level),0) AS "
        "agent_skill_level_total, COUNT(DISTINCT c2.id) AS roster_entry_records, "
        "COALESCE(SUM(c2.status NOT IN ('cancelled')),0) AS roster_entry_open, COUNT(DISTINCT "
        "c3.id) AS shift_records, COALESCE(SUM(c3.status NOT IN ('cancelled')),0) AS "
        "shift_open, COALESCE(SUM(c3.planned_break_minutes),0) AS "
        "shift_planned_break_minutes_total, COUNT(DISTINCT c4.id) AS shift_swap_records, "
        "COALESCE(SUM(c4.status NOT IN ('completed','rejected')),0) AS shift_swap_open, "
        "COUNT(DISTINCT c5.id) AS shift_swap_records, COALESCE(SUM(c5.status NOT IN "
        "('completed','rejected')),0) AS shift_swap_open, COUNT(DISTINCT c6.id) AS "
        "absence_records, COALESCE(SUM(c6.status NOT IN ('closed')),0) AS absence_open, "
        "COUNT(DISTINCT c7.id) AS leave_request_records, COALESCE(SUM(c7.status NOT IN "
        "('taken')),0) AS leave_request_open, COALESCE(SUM(c7.days),0) AS "
        "leave_request_days_total, COUNT(DISTINCT c8.id) AS overtime_request_records, "
        "COALESCE(SUM(c8.status NOT IN ('worked')),0) AS overtime_request_open, "
        "COALESCE(SUM(c8.hours),0) AS overtime_request_hours_total, COUNT(DISTINCT c9.id) AS "
        "call_records, COALESCE(SUM(c9.status NOT IN ('abandoned')),0) AS call_open, "
        "COALESCE(SUM(c9.wait_seconds),0) AS call_wait_seconds_total, COUNT(DISTINCT c10.id) AS "
        "interaction_records, COALESCE(SUM(c10.status NOT IN ('closed')),0) AS "
        "interaction_open, COALESCE(SUM(c10.first_response_seconds),0) AS "
        "interaction_first_response_seconds_total, COUNT(DISTINCT c11.id) AS callback_records, "
        "COALESCE(SUM(c11.status NOT IN ('cancelled')),0) AS callback_open, "
        "COALESCE(SUM(c11.attempts),0) AS callback_attempts_total, COUNT(DISTINCT c12.id) AS "
        "ticket_records, COALESCE(SUM(c12.status NOT IN ('closed')),0) AS ticket_open, "
        "COUNT(DISTINCT c13.id) AS escalation_records, COALESCE(SUM(c13.status NOT IN "
        "('resolved')),0) AS escalation_open, COALESCE(SUM(c13.level),0) AS "
        "escalation_level_total, COUNT(DISTINCT c14.id) AS survey_response_records, "
        "COALESCE(SUM(c14.status NOT IN ('actioned')),0) AS survey_response_open, "
        "COALESCE(SUM(c14.score),0) AS survey_response_score_total, COUNT(DISTINCT c15.id) AS "
        "qa_evaluation_records, COALESCE(SUM(c15.status NOT IN ('final')),0) AS "
        "qa_evaluation_open, COALESCE(SUM(c15.score),0) AS qa_evaluation_score_total, "
        "COUNT(DISTINCT c16.id) AS qa_evaluation_records, COALESCE(SUM(c16.status NOT IN "
        "('final')),0) AS qa_evaluation_open, COALESCE(SUM(c16.score),0) AS "
        "qa_evaluation_score_total, COUNT(DISTINCT c17.id) AS coaching_session_records, "
        "COALESCE(SUM(c17.status NOT IN ('cancelled')),0) AS coaching_session_open, "
        "COUNT(DISTINCT c18.id) AS coaching_session_records, COALESCE(SUM(c18.status NOT IN "
        "('cancelled')),0) AS coaching_session_open, COUNT(DISTINCT c19.id) AS "
        "training_enrollment_records, COALESCE(SUM(c19.status NOT IN ('dropped')),0) AS "
        "training_enrollment_open, COALESCE(SUM(c19.score),0) AS "
        "training_enrollment_score_total, COUNT(DISTINCT c20.id) AS performance_review_records, "
        "COALESCE(SUM(c20.status NOT IN ('closed')),0) AS performance_review_open, "
        "COALESCE(SUM(c20.rating),0) AS performance_review_rating_total, COUNT(DISTINCT c21.id) "
        "AS performance_review_records, COALESCE(SUM(c21.status NOT IN ('closed')),0) AS "
        "performance_review_open, COALESCE(SUM(c21.rating),0) AS "
        "performance_review_rating_total, COUNT(DISTINCT c22.id) AS lead_attempt_records, "
        "COALESCE(SUM(c22.status NOT IN ('verified')),0) AS lead_attempt_open, COUNT(DISTINCT "
        "c23.id) AS extension_records, COALESCE(SUM(c23.status NOT IN ('disabled')),0) AS "
        "extension_open, COUNT(DISTINCT c24.id) AS adherence_event_records, "
        "COALESCE(SUM(c24.status NOT IN ('confirmed')),0) AS adherence_event_open, "
        "COALESCE(SUM(c24.minutes),0) AS adherence_event_minutes_total, COUNT(DISTINCT c25.id) "
        "AS break_entry_records, COALESCE(SUM(c25.status NOT IN ('flagged')),0) AS "
        "break_entry_open, COALESCE(SUM(c25.minutes),0) AS break_entry_minutes_total, "
        "COUNT(DISTINCT c26.id) AS workstation_records, COALESCE(SUM(c26.status NOT IN "
        "('retired')),0) AS workstation_open, COUNT(DISTINCT c27.id) AS headset_asset_records, "
        "COALESCE(SUM(c27.status NOT IN ('retired')),0) AS headset_asset_open, "
        "COALESCE(SUM(c27.cost),0) AS headset_asset_cost_total, COUNT(DISTINCT c28.id) AS "
        "expense_claim_records, COALESCE(SUM(c28.status NOT IN ('paid')),0) AS "
        "expense_claim_open, COALESCE(SUM(c28.amount),0) AS expense_claim_amount_total, "
        "COUNT(DISTINCT c29.id) AS timesheet_records, COALESCE(SUM(c29.status NOT IN "
        "('paid')),0) AS timesheet_open, COALESCE(SUM(c29.regular_hours),0) AS "
        "timesheet_regular_hours_total, COUNT(DISTINCT c30.id) AS bonus_award_records, "
        "COALESCE(SUM(c30.status NOT IN ('rejected')),0) AS bonus_award_open, "
        "COALESCE(SUM(c30.amount),0) AS bonus_award_amount_total, COUNT(DISTINCT c31.id) AS "
        "referral_records, COALESCE(SUM(c31.status NOT IN ('rejected')),0) AS referral_open, "
        "COALESCE(SUM(c31.bonus),0) AS referral_bonus_total FROM agent t LEFT JOIN team_member "
        "c0 ON c0.agent = t.id LEFT JOIN agent_skill c1 ON c1.agent = t.id LEFT JOIN "
        "roster_entry c2 ON c2.agent = t.id LEFT JOIN shift c3 ON c3.agent = t.id LEFT JOIN "
        "shift_swap c4 ON c4.requester = t.id LEFT JOIN shift_swap c5 ON c5.cover = t.id LEFT "
        "JOIN absence c6 ON c6.agent = t.id LEFT JOIN leave_request c7 ON c7.agent = t.id LEFT "
        "JOIN overtime_request c8 ON c8.agent = t.id LEFT JOIN call c9 ON c9.agent = t.id LEFT "
        "JOIN interaction c10 ON c10.agent = t.id LEFT JOIN callback c11 ON c11.agent = t.id "
        "LEFT JOIN ticket c12 ON c12.agent = t.id LEFT JOIN escalation c13 ON c13.raised_by = "
        "t.id LEFT JOIN survey_response c14 ON c14.agent = t.id LEFT JOIN qa_evaluation c15 ON "
        "c15.agent = t.id LEFT JOIN qa_evaluation c16 ON c16.evaluator = t.id LEFT JOIN "
        "coaching_session c17 ON c17.agent = t.id LEFT JOIN coaching_session c18 ON c18.coach = "
        "t.id LEFT JOIN training_enrollment c19 ON c19.agent = t.id LEFT JOIN "
        "performance_review c20 ON c20.agent = t.id LEFT JOIN performance_review c21 ON "
        "c21.reviewer = t.id LEFT JOIN lead_attempt c22 ON c22.agent = t.id LEFT JOIN extension "
        "c23 ON c23.agent = t.id LEFT JOIN adherence_event c24 ON c24.agent = t.id LEFT JOIN "
        "break_entry c25 ON c25.agent = t.id LEFT JOIN workstation c26 ON c26.agent = t.id LEFT "
        "JOIN headset_asset c27 ON c27.agent = t.id LEFT JOIN expense_claim c28 ON c28.agent = "
        "t.id LEFT JOIN timesheet c29 ON c29.agent = t.id LEFT JOIN bonus_award c30 ON "
        "c30.agent = t.id LEFT JOIN referral c31 ON c31.referrer = t.id GROUP BY t.status ORDER "
        "BY t.status "
    ),
)

report(
    "agent_parent_context_audit",
    "people",
    "agent records in site context",
    (
        "SELECT p.code AS site_code, p.status AS site_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM agent),1) AS share_bp FROM agent "
        "t LEFT JOIN site p ON p.id = t.site GROUP BY p.code, p.status, t.status ORDER BY "
        "records DESC, p.code, t.status "
    ),
)

report(
    "team_dependents_audit",
    "people",
    "team dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(DISTINCT t.id) AS records, COUNT(DISTINCT c0.id) AS "
        "team_member_records, COALESCE(SUM(c0.status NOT IN ('left')),0) AS team_member_open "
        "FROM team t LEFT JOIN team_member c0 ON c0.team = t.id GROUP BY t.status ORDER BY "
        "t.status "
    ),
)

report(
    "team_parent_context_audit",
    "people",
    "team records in queue context",
    (
        "SELECT p.code AS queue_code, p.status AS queue_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM team),1) AS share_bp, "
        "COALESCE(SUM(t.max_size),0) AS total_max_size, COALESCE(MAX(t.max_size),0) AS "
        "max_max_size FROM team t LEFT JOIN queue p ON p.id = t.queue GROUP BY p.code, "
        "p.status, t.status ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "team_member_parent_context_audit",
    "people",
    "team member records in team context",
    (
        "SELECT p.code AS team_code, p.status AS team_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM team_member),1) AS share_bp FROM "
        "team_member t LEFT JOIN team p ON p.id = t.team GROUP BY p.code, p.status, t.status "
        "ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "agent_skill_parent_context_audit",
    "people",
    "agent skill records in agent context",
    (
        "SELECT p.code AS agent_code, p.status AS agent_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM agent_skill),1) AS share_bp, "
        "COALESCE(SUM(t.level),0) AS total_level, COALESCE(MAX(t.level),0) AS max_level FROM "
        "agent_skill t LEFT JOIN agent p ON p.id = t.agent GROUP BY p.code, p.status, t.status "
        "ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "shift_pattern_dependents_audit",
    "people",
    "shift pattern dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(DISTINCT t.id) AS records, COUNT(DISTINCT c0.id) AS "
        "roster_entry_records, COALESCE(SUM(c0.status NOT IN ('cancelled')),0) AS "
        "roster_entry_open FROM shift_pattern t LEFT JOIN roster_entry c0 ON c0.pattern = t.id "
        "GROUP BY t.status ORDER BY t.status "
    ),
)

report(
    "roster_entry_parent_context_audit",
    "people",
    "roster entry records in agent context",
    (
        "SELECT p.code AS agent_code, p.status AS agent_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM roster_entry),1) AS share_bp "
        "FROM roster_entry t LEFT JOIN agent p ON p.id = t.agent GROUP BY p.code, p.status, "
        "t.status ORDER BY records DESC, p.code, t.status "
    ),
)
