"""people dependent and parent-context audit reports."""

from callline.reports_engine import report

report(
    "agent_dependents_audit",
    "people",
    "agent dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, (SELECT COUNT(*) FROM team_member "
        "WHERE agent = t.id) AS team_member_records, (SELECT COUNT(*) FROM team_member WHERE "
        "agent = t.id AND status NOT IN ('left')) AS team_member_open, (SELECT COUNT(*) FROM "
        "agent_skill WHERE agent = t.id) AS agent_skill_records, (SELECT COUNT(*) FROM "
        "agent_skill WHERE agent = t.id AND status NOT IN ('revoked')) AS agent_skill_open, "
        "(SELECT COALESCE(SUM(level),0) FROM agent_skill WHERE agent = t.id) AS "
        "agent_skill_level_total, (SELECT COUNT(*) FROM roster_entry WHERE agent = t.id) AS "
        "roster_entry_records, (SELECT COUNT(*) FROM roster_entry WHERE agent = t.id AND status "
        "NOT IN ('cancelled')) AS roster_entry_open, (SELECT COUNT(*) FROM shift WHERE agent = "
        "t.id) AS shift_records, (SELECT COUNT(*) FROM shift WHERE agent = t.id AND status NOT "
        "IN ('cancelled')) AS shift_open, (SELECT COALESCE(SUM(planned_break_minutes),0) FROM "
        "shift WHERE agent = t.id) AS shift_planned_break_minutes_total, (SELECT COUNT(*) FROM "
        "shift_swap WHERE requester = t.id) AS shift_swap_records, (SELECT COUNT(*) FROM "
        "shift_swap WHERE requester = t.id AND status NOT IN ('completed','rejected')) AS "
        "shift_swap_open, (SELECT COUNT(*) FROM shift_swap WHERE cover = t.id) AS "
        "shift_swap_records, (SELECT COUNT(*) FROM shift_swap WHERE cover = t.id AND status NOT "
        "IN ('completed','rejected')) AS shift_swap_open, (SELECT COUNT(*) FROM absence WHERE "
        "agent = t.id) AS absence_records, (SELECT COUNT(*) FROM absence WHERE agent = t.id AND "
        "status NOT IN ('closed')) AS absence_open, (SELECT COUNT(*) FROM leave_request WHERE "
        "agent = t.id) AS leave_request_records, (SELECT COUNT(*) FROM leave_request WHERE "
        "agent = t.id AND status NOT IN ('taken')) AS leave_request_open, (SELECT "
        "COALESCE(SUM(days),0) FROM leave_request WHERE agent = t.id) AS "
        "leave_request_days_total, (SELECT COUNT(*) FROM overtime_request WHERE agent = t.id) "
        "AS overtime_request_records, (SELECT COUNT(*) FROM overtime_request WHERE agent = t.id "
        "AND status NOT IN ('worked')) AS overtime_request_open, (SELECT COALESCE(SUM(hours),0) "
        "FROM overtime_request WHERE agent = t.id) AS overtime_request_hours_total, (SELECT "
        "COUNT(*) FROM call WHERE agent = t.id) AS call_records, (SELECT COUNT(*) FROM call "
        "WHERE agent = t.id AND status NOT IN ('abandoned')) AS call_open, (SELECT "
        "COALESCE(SUM(wait_seconds),0) FROM call WHERE agent = t.id) AS "
        "call_wait_seconds_total, (SELECT COUNT(*) FROM interaction WHERE agent = t.id) AS "
        "interaction_records, (SELECT COUNT(*) FROM interaction WHERE agent = t.id AND status "
        "NOT IN ('closed')) AS interaction_open, (SELECT "
        "COALESCE(SUM(first_response_seconds),0) FROM interaction WHERE agent = t.id) AS "
        "interaction_first_response_seconds_total, (SELECT COUNT(*) FROM callback WHERE agent = "
        "t.id) AS callback_records, (SELECT COUNT(*) FROM callback WHERE agent = t.id AND "
        "status NOT IN ('cancelled')) AS callback_open, (SELECT COALESCE(SUM(attempts),0) FROM "
        "callback WHERE agent = t.id) AS callback_attempts_total, (SELECT COUNT(*) FROM ticket "
        "WHERE agent = t.id) AS ticket_records, (SELECT COUNT(*) FROM ticket WHERE agent = t.id "
        "AND status NOT IN ('closed')) AS ticket_open, (SELECT COUNT(*) FROM escalation WHERE "
        "raised_by = t.id) AS escalation_records, (SELECT COUNT(*) FROM escalation WHERE "
        "raised_by = t.id AND status NOT IN ('resolved')) AS escalation_open, (SELECT "
        "COALESCE(SUM(level),0) FROM escalation WHERE raised_by = t.id) AS "
        "escalation_level_total, (SELECT COUNT(*) FROM survey_response WHERE agent = t.id) AS "
        "survey_response_records, (SELECT COUNT(*) FROM survey_response WHERE agent = t.id AND "
        "status NOT IN ('actioned')) AS survey_response_open, (SELECT COALESCE(SUM(score),0) "
        "FROM survey_response WHERE agent = t.id) AS survey_response_score_total, (SELECT "
        "COUNT(*) FROM qa_evaluation WHERE agent = t.id) AS qa_evaluation_records, (SELECT "
        "COUNT(*) FROM qa_evaluation WHERE agent = t.id AND status NOT IN ('final')) AS "
        "qa_evaluation_open, (SELECT COALESCE(SUM(score),0) FROM qa_evaluation WHERE agent = "
        "t.id) AS qa_evaluation_score_total, (SELECT COUNT(*) FROM qa_evaluation WHERE "
        "evaluator = t.id) AS qa_evaluation_records, (SELECT COUNT(*) FROM qa_evaluation WHERE "
        "evaluator = t.id AND status NOT IN ('final')) AS qa_evaluation_open, (SELECT "
        "COALESCE(SUM(score),0) FROM qa_evaluation WHERE evaluator = t.id) AS "
        "qa_evaluation_score_total, (SELECT COUNT(*) FROM coaching_session WHERE agent = t.id) "
        "AS coaching_session_records, (SELECT COUNT(*) FROM coaching_session WHERE agent = t.id "
        "AND status NOT IN ('cancelled')) AS coaching_session_open, (SELECT COUNT(*) FROM "
        "coaching_session WHERE coach = t.id) AS coaching_session_records, (SELECT COUNT(*) "
        "FROM coaching_session WHERE coach = t.id AND status NOT IN ('cancelled')) AS "
        "coaching_session_open, (SELECT COUNT(*) FROM training_enrollment WHERE agent = t.id) "
        "AS training_enrollment_records, (SELECT COUNT(*) FROM training_enrollment WHERE agent "
        "= t.id AND status NOT IN ('dropped')) AS training_enrollment_open, (SELECT "
        "COALESCE(SUM(score),0) FROM training_enrollment WHERE agent = t.id) AS "
        "training_enrollment_score_total, (SELECT COUNT(*) FROM performance_review WHERE agent "
        "= t.id) AS performance_review_records, (SELECT COUNT(*) FROM performance_review WHERE "
        "agent = t.id AND status NOT IN ('closed')) AS performance_review_open, (SELECT "
        "COALESCE(SUM(rating),0) FROM performance_review WHERE agent = t.id) AS "
        "performance_review_rating_total, (SELECT COUNT(*) FROM performance_review WHERE "
        "reviewer = t.id) AS performance_review_records, (SELECT COUNT(*) FROM "
        "performance_review WHERE reviewer = t.id AND status NOT IN ('closed')) AS "
        "performance_review_open, (SELECT COALESCE(SUM(rating),0) FROM performance_review WHERE "
        "reviewer = t.id) AS performance_review_rating_total, (SELECT COUNT(*) FROM "
        "lead_attempt WHERE agent = t.id) AS lead_attempt_records, (SELECT COUNT(*) FROM "
        "lead_attempt WHERE agent = t.id AND status NOT IN ('verified')) AS lead_attempt_open, "
        "(SELECT COUNT(*) FROM extension WHERE agent = t.id) AS extension_records, (SELECT "
        "COUNT(*) FROM extension WHERE agent = t.id AND status NOT IN ('disabled')) AS "
        "extension_open, (SELECT COUNT(*) FROM adherence_event WHERE agent = t.id) AS "
        "adherence_event_records, (SELECT COUNT(*) FROM adherence_event WHERE agent = t.id AND "
        "status NOT IN ('confirmed')) AS adherence_event_open, (SELECT COALESCE(SUM(minutes),0) "
        "FROM adherence_event WHERE agent = t.id) AS adherence_event_minutes_total, (SELECT "
        "COUNT(*) FROM break_entry WHERE agent = t.id) AS break_entry_records, (SELECT COUNT(*) "
        "FROM break_entry WHERE agent = t.id AND status NOT IN ('flagged')) AS "
        "break_entry_open, (SELECT COALESCE(SUM(minutes),0) FROM break_entry WHERE agent = "
        "t.id) AS break_entry_minutes_total, (SELECT COUNT(*) FROM workstation WHERE agent = "
        "t.id) AS workstation_records, (SELECT COUNT(*) FROM workstation WHERE agent = t.id AND "
        "status NOT IN ('retired')) AS workstation_open, (SELECT COUNT(*) FROM headset_asset "
        "WHERE agent = t.id) AS headset_asset_records, (SELECT COUNT(*) FROM headset_asset "
        "WHERE agent = t.id AND status NOT IN ('retired')) AS headset_asset_open, (SELECT "
        "COALESCE(SUM(cost),0) FROM headset_asset WHERE agent = t.id) AS "
        "headset_asset_cost_total, (SELECT COUNT(*) FROM expense_claim WHERE agent = t.id) AS "
        "expense_claim_records, (SELECT COUNT(*) FROM expense_claim WHERE agent = t.id AND "
        "status NOT IN ('paid')) AS expense_claim_open, (SELECT COALESCE(SUM(amount),0) FROM "
        "expense_claim WHERE agent = t.id) AS expense_claim_amount_total, (SELECT COUNT(*) FROM "
        "timesheet WHERE agent = t.id) AS timesheet_records, (SELECT COUNT(*) FROM timesheet "
        "WHERE agent = t.id AND status NOT IN ('paid')) AS timesheet_open, (SELECT "
        "COALESCE(SUM(regular_hours),0) FROM timesheet WHERE agent = t.id) AS "
        "timesheet_regular_hours_total, (SELECT COUNT(*) FROM bonus_award WHERE agent = t.id) "
        "AS bonus_award_records, (SELECT COUNT(*) FROM bonus_award WHERE agent = t.id AND "
        "status NOT IN ('rejected')) AS bonus_award_open, (SELECT COALESCE(SUM(amount),0) FROM "
        "bonus_award WHERE agent = t.id) AS bonus_award_amount_total, (SELECT COUNT(*) FROM "
        "referral WHERE referrer = t.id) AS referral_records, (SELECT COUNT(*) FROM referral "
        "WHERE referrer = t.id AND status NOT IN ('rejected')) AS referral_open, (SELECT "
        "COALESCE(SUM(bonus),0) FROM referral WHERE referrer = t.id) AS referral_bonus_total "
        "FROM agent t GROUP BY t.status ORDER BY t.status "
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
        "SELECT t.status AS status, COUNT(*) AS records, (SELECT COUNT(*) FROM team_member "
        "WHERE team = t.id) AS team_member_records, (SELECT COUNT(*) FROM team_member WHERE "
        "team = t.id AND status NOT IN ('left')) AS team_member_open FROM team t GROUP BY "
        "t.status ORDER BY t.status "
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
        "SELECT t.status AS status, COUNT(*) AS records, (SELECT COUNT(*) FROM roster_entry "
        "WHERE pattern = t.id) AS roster_entry_records, (SELECT COUNT(*) FROM roster_entry "
        "WHERE pattern = t.id AND status NOT IN ('cancelled')) AS roster_entry_open FROM "
        "shift_pattern t GROUP BY t.status ORDER BY t.status "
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
