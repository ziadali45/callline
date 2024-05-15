"""Second-order quality reports: calibration, coverage, and drift.

Rates are integer per-mille and averages are scaled by ten, computed
with integer multiplication before division so every figure is exact
and reproducible; thresholds compare cross-multiplied sums rather
than rounded averages.
"""

from callline.reports_engine import report

report(
    "qa_score_bands",
    "quality",
    "QA evaluations by score band",
    (
        "WITH bands(band, band_start, band_end) AS (VALUES ('below_60', 0, 59), "
        "('60_to_79', 60, 79), ('80_to_89', 80, 89), ('90_to_100', 90, 100)) "
        "SELECT b.band AS band, b.band_start AS band_start, COUNT(e.id) AS evaluations, "
        "COUNT(e.id) * 1000 / MAX((SELECT COUNT(*) FROM qa_evaluation "
        "WHERE status IN (\'calibrated\',\'final\')), 1) AS share_per_mille "
        "FROM bands b LEFT JOIN qa_evaluation e ON e.status IN "
        "(\'calibrated\',\'final\') AND e.score BETWEEN b.band_start AND b.band_end "
        "GROUP BY b.band, b.band_start ORDER BY b.band_start"
    ),
)

report(
    "qa_agent_spread",
    "quality",
    "QA score spread by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS evaluations, "
        "SUM(e.score) * 10 / COUNT(*) AS avg_score_x10, MIN(e.score) AS min_score, "
        "MAX(e.score) AS max_score, MAX(e.score) - MIN(e.score) AS spread, "
        "SUM(CASE WHEN e.score < 60 THEN 1 ELSE 0 END) AS below_60 "
        "FROM qa_evaluation e JOIN agent a ON a.id = e.agent "
        "WHERE e.status IN (\'calibrated\',\'final\') GROUP BY a.id, a.name HAVING COUNT(*) >= 2 "
        "ORDER BY spread DESC, a.name"
    ),
    alert=("spread", 30),
)

report(
    "evaluator_calibration_spread",
    "quality",
    "Evaluator calibration spread",
    (
        "SELECT a.name AS evaluator, COUNT(*) AS evaluations, "
        "COUNT(DISTINCT e.agent) AS agents, SUM(e.score) * 10 / COUNT(*) AS avg_score_x10, "
        "MIN(e.score) AS min_score, MAX(e.score) AS max_score, "
        "MAX(e.score) - MIN(e.score) AS spread, "
        "SUM(CASE WHEN e.score < 60 THEN 1 ELSE 0 END) AS low_scores, "
        "SUM(CASE WHEN e.score >= 90 THEN 1 ELSE 0 END) AS high_scores "
        "FROM qa_evaluation e JOIN agent a ON a.id = e.evaluator "
        "WHERE e.status IN (\'calibrated\',\'final\') GROUP BY a.id, a.name HAVING COUNT(*) >= 2 "
        "ORDER BY spread DESC, a.name"
    ),
    alert=("spread", 30),
)

report(
    "evaluator_vs_centre",
    "quality",
    "Evaluator average against centre average",
    (
        "SELECT a.name AS evaluator, COUNT(*) AS evaluations, "
        "SUM(e.score) * 10 / COUNT(*) AS avg_score_x10, "
        "(SELECT SUM(score) * 10 / COUNT(*) FROM qa_evaluation "
        "WHERE status IN (\'calibrated\',\'final\')) AS centre_avg_x10, "
        "SUM(e.score) * 10 / COUNT(*) - (SELECT SUM(score) * 10 / COUNT(*) "
        "FROM qa_evaluation WHERE status IN (\'calibrated\',\'final\')) AS gap_x10 "
        "FROM qa_evaluation e JOIN agent a ON a.id = e.evaluator "
        "WHERE e.status IN (\'calibrated\',\'final\') GROUP BY a.id, a.name HAVING COUNT(*) >= 2 "
        "ORDER BY gap_x10 DESC, a.name"
    ),
    alert=("gap_x10", 100),
)

report(
    "critical_failure_exposure_by_agent",
    "quality",
    "Critical-failure exposure by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS final_evaluations, "
        "SUM(CASE WHEN e.score < 60 THEN 1 ELSE 0 END) AS critical_failures, "
        "SUM(CASE WHEN e.score < 60 THEN 1 ELSE 0 END) * 1000 / COUNT(*) "
        "AS failure_share_per_mille, "
        "(SELECT COUNT(*) FROM qa_criterion WHERE status = 'active' AND critical = 1) "
        "AS active_critical_criteria, "
        "(SELECT COALESCE(SUM(weight), 0) FROM qa_criterion "
        "WHERE status = 'active' AND critical = 1) AS critical_weight "
        "FROM qa_evaluation e JOIN agent a ON a.id = e.agent "
        "WHERE e.status = 'final' GROUP BY a.id, a.name "
        "ORDER BY failure_share_per_mille DESC, a.name"
    ),
    alert=("critical_failures", 0),
)

report(
    "critical_weight_concentration",
    "quality",
    "Critical QA weight concentration by category",
    (
        "SELECT category, COUNT(*) AS criteria, SUM(critical) AS critical_criteria, "
        "SUM(weight) AS total_weight, "
        "SUM(CASE WHEN critical = 1 THEN weight ELSE 0 END) AS critical_weight, "
        "SUM(CASE WHEN critical = 1 THEN weight ELSE 0 END) * 1000 "
        "/ MAX(SUM(weight), 1) AS critical_share_per_mille "
        "FROM qa_criterion WHERE status = 'active' GROUP BY category "
        "ORDER BY critical_share_per_mille DESC, category"
    ),
    alert=("critical_share_per_mille", 500),
)

report(
    "qa_dispute_rate_by_evaluator",
    "quality",
    "QA dispute rate by evaluator",
    (
        "SELECT a.name AS evaluator, COUNT(*) AS evaluations, "
        "SUM(CASE WHEN e.status = 'disputed' THEN 1 ELSE 0 END) AS disputed, "
        "SUM(CASE WHEN e.status = 'disputed' THEN 1 ELSE 0 END) * 1000 / COUNT(*) "
        "AS dispute_rate_per_mille, "
        "SUM(CASE WHEN e.status = 'disputed' THEN e.score ELSE 0 END) * 10 "
        "/ MAX(SUM(CASE WHEN e.status = 'disputed' THEN 1 ELSE 0 END), 1) "
        "AS disputed_avg_x10 "
        "FROM qa_evaluation e JOIN agent a ON a.id = e.evaluator "
        "WHERE e.status != 'draft' GROUP BY a.id, a.name HAVING COUNT(*) >= 2 "
        "ORDER BY dispute_rate_per_mille DESC, a.name"
    ),
    alert=("dispute_rate_per_mille", 250),
)

report(
    "coaching_follow_through_by_agent",
    "quality",
    "Coaching follow-through by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS sessions, "
        "SUM(CASE WHEN c.status = 'completed' THEN 1 ELSE 0 END) AS completed, "
        "SUM(CASE WHEN c.status = 'missed' THEN 1 ELSE 0 END) AS missed, "
        "SUM(CASE WHEN c.status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled, "
        "SUM(CASE WHEN c.status = 'scheduled' THEN 1 ELSE 0 END) AS scheduled, "
        "SUM(CASE WHEN c.status != 'scheduled' THEN 1 ELSE 0 END) AS closed, "
        "SUM(CASE WHEN c.status = 'completed' THEN 1 ELSE 0 END) * 1000 "
        "/ SUM(CASE WHEN c.status != 'scheduled' THEN 1 ELSE 0 END) "
        "AS completion_per_mille "
        "FROM coaching_session c JOIN agent a ON a.id = c.agent "
        "GROUP BY a.id, a.name "
        "HAVING SUM(CASE WHEN c.status != 'scheduled' THEN 1 ELSE 0 END) > 0 "
        "ORDER BY completion_per_mille, a.name"
    ),
    alert=("missed", 0),
)

report(
    "coaching_topic_follow_through",
    "quality",
    "Coaching follow-through by topic",
    (
        "SELECT c.topic AS topic, COUNT(*) AS sessions, "
        "COUNT(DISTINCT c.agent) AS agents, COUNT(DISTINCT c.coach) AS coaches, "
        "SUM(CASE WHEN c.status = 'completed' THEN 1 ELSE 0 END) AS completed, "
        "SUM(CASE WHEN c.status = 'missed' THEN 1 ELSE 0 END) AS missed, "
        "SUM(CASE WHEN c.status = 'completed' THEN 1 ELSE 0 END) * 1000 "
        "/ SUM(CASE WHEN c.status != 'scheduled' THEN 1 ELSE 0 END) "
        "AS completion_per_mille "
        "FROM coaching_session c GROUP BY c.topic "
        "HAVING SUM(CASE WHEN c.status != 'scheduled' THEN 1 ELSE 0 END) > 0 "
        "ORDER BY completion_per_mille, c.topic"
    ),
    alert=("missed", 0),
)

report(
    "low_score_coaching_coverage",
    "quality",
    "Coaching coverage for low QA scores",
    (
        "SELECT a.name AS agent, q.evaluations AS evaluations, "
        "q.score_sum * 10 / q.evaluations AS avg_score_x10, "
        "q.low_evaluations AS low_evaluations, "
        "COALESCE(c.sessions, 0) AS coaching_sessions, "
        "COALESCE(c.completed, 0) AS completed_coaching, "
        "CASE WHEN COALESCE(c.sessions, 0) = 0 THEN 1 ELSE 0 END AS uncovered "
        "FROM (SELECT agent, COUNT(*) AS evaluations, SUM(score) AS score_sum, "
        "SUM(CASE WHEN score < 60 THEN 1 ELSE 0 END) AS low_evaluations "
        "FROM qa_evaluation WHERE status = 'final' GROUP BY agent "
        "HAVING SUM(score) < 70 * COUNT(*)) q "
        "JOIN agent a ON a.id = q.agent "
        "LEFT JOIN (SELECT agent, COUNT(*) AS sessions, "
        "SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS completed "
        "FROM coaching_session GROUP BY agent) c ON c.agent = q.agent "
        "ORDER BY avg_score_x10, a.name"
    ),
    alert=("uncovered", 0),
)

report(
    "missed_coaching_by_coach",
    "quality",
    "Missed coaching by coach",
    (
        "SELECT a.name AS coach, COUNT(*) AS sessions, "
        "SUM(CASE WHEN c.status = 'missed' THEN 1 ELSE 0 END) AS missed, "
        "SUM(CASE WHEN c.status = 'completed' THEN 1 ELSE 0 END) AS completed, "
        "SUM(CASE WHEN c.status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled, "
        "SUM(CASE WHEN c.status = 'missed' THEN 1 ELSE 0 END) * 1000 / COUNT(*) "
        "AS miss_rate_per_mille "
        "FROM coaching_session c JOIN agent a ON a.id = c.coach "
        "GROUP BY a.id, a.name "
        "HAVING SUM(CASE WHEN c.status = 'missed' THEN 1 ELSE 0 END) > 0 "
        "ORDER BY miss_rate_per_mille DESC, a.name"
    ),
    alert=("missed", 1),
)

report(
    "training_completion_by_skill",
    "quality",
    "Training completion by skill",
    (
        "SELECT s.name AS skill, COUNT(DISTINCT c.id) AS courses, "
        "COUNT(e.id) AS enrollments, "
        "SUM(CASE WHEN e.status = 'passed' THEN 1 ELSE 0 END) AS passed, "
        "SUM(CASE WHEN e.status = 'failed' THEN 1 ELSE 0 END) AS failed, "
        "SUM(CASE WHEN e.status = 'dropped' THEN 1 ELSE 0 END) AS dropped, "
        "SUM(CASE WHEN e.status IN ('enrolled','attending') THEN 1 ELSE 0 END) "
        "AS in_progress, "
        "SUM(CASE WHEN e.status = 'passed' THEN 1 ELSE 0 END) * 1000 "
        "/ MAX(SUM(CASE WHEN e.status IN ('passed','failed') THEN 1 ELSE 0 END), 1) "
        "AS completion_per_mille, "
        "COALESCE(SUM(e.score), 0) * 10 / MAX(COUNT(e.score), 1) AS avg_score_x10 "
        "FROM training_course c JOIN skill s ON s.id = c.skill "
        "LEFT JOIN training_enrollment e ON e.course = c.id "
        "GROUP BY s.id, s.name ORDER BY completion_per_mille DESC, s.name"
    ),
    alert=("failed", 1),
)

report(
    "training_scores_by_course",
    "quality",
    "Training score spread by course",
    (
        "SELECT c.name AS course, COUNT(e.score) AS scored_enrollments, "
        "SUM(e.score) * 10 / COUNT(e.score) AS avg_score_x10, "
        "MIN(e.score) AS min_score, MAX(e.score) AS max_score, "
        "SUM(CASE WHEN e.score < 60 THEN 1 ELSE 0 END) AS below_60, "
        "SUM(CASE WHEN e.score >= 80 THEN 1 ELSE 0 END) AS at_least_80, "
        "SUM(CASE WHEN e.status = 'passed' THEN 1 ELSE 0 END) AS passed, "
        "SUM(CASE WHEN e.status = 'failed' THEN 1 ELSE 0 END) AS failed "
        "FROM training_enrollment e JOIN training_course c ON c.id = e.course "
        "WHERE e.score IS NOT NULL GROUP BY c.id, c.name "
        "ORDER BY avg_score_x10, c.name"
    ),
    alert=("below_60", 0),
)

report(
    "certification_expiry_risk",
    "quality",
    "Certification expiry risk by skill",
    (
        "SELECT s.name AS skill, COUNT(*) AS active_holders, "
        "SUM(CASE WHEN k.expires_on BETWEEN :from_date AND :until_date "
        "THEN 1 ELSE 0 END) AS expiring, "
        "SUM(CASE WHEN k.expires_on < :from_date THEN 1 ELSE 0 END) "
        "AS already_expired, "
        "SUM(CASE WHEN k.expires_on IS NULL THEN 1 ELSE 0 END) AS no_expiry, "
        "MIN(k.expires_on) AS earliest_expiry, "
        "SUM(k.level) * 10 / COUNT(*) AS avg_level_x10 "
        "FROM agent_skill k JOIN skill s ON s.id = k.skill "
        "WHERE k.status = 'active' GROUP BY s.id, s.name "
        "HAVING SUM(CASE WHEN k.expires_on <= :until_date THEN 1 ELSE 0 END) > 0 "
        "ORDER BY earliest_expiry, s.name"
    ),
    alert=("expiring", 0),
)

report(
    "certification_coverage_by_skill",
    "quality",
    "Certification coverage for required skills",
    (
        "SELECT s.name AS skill, COUNT(k.id) AS holders, "
        "SUM(CASE WHEN k.certified_on IS NOT NULL THEN 1 ELSE 0 END) AS certified, "
        "SUM(CASE WHEN k.id IS NOT NULL AND k.certified_on IS NULL THEN 1 ELSE 0 END) "
        "AS missing_certification, "
        "COALESCE(SUM(k.level), 0) * 10 / MAX(COUNT(k.id), 1) AS avg_level_x10, "
        "COALESCE(MAX(k.level), 0) AS highest_level "
        "FROM skill s LEFT JOIN agent_skill k ON k.skill = s.id AND k.status = 'active' "
        "WHERE s.certification_required = 1 AND s.status = 'active' "
        "GROUP BY s.id, s.name ORDER BY s.name"
    ),
    alert=("missing_certification", 0),
)

report(
    "review_rating_drift_by_agent",
    "quality",
    "Performance review rating drift by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS reviews, "
        "(SELECT rating FROM performance_review WHERE agent = a.id "
        "AND status != 'draft' ORDER BY period_start, id LIMIT 1) AS earliest_rating, "
        "(SELECT rating FROM performance_review WHERE agent = a.id "
        "AND status != 'draft' ORDER BY period_start DESC, id DESC LIMIT 1) "
        "AS latest_rating, "
        "(SELECT rating FROM performance_review WHERE agent = a.id "
        "AND status != 'draft' ORDER BY period_start DESC, id DESC LIMIT 1) "
        "- (SELECT rating FROM performance_review WHERE agent = a.id "
        "AND status != 'draft' ORDER BY period_start, id LIMIT 1) AS drift, "
        "SUM(r.rating) * 10 / COUNT(*) AS avg_rating_x10 "
        "FROM performance_review r JOIN agent a ON a.id = r.agent "
        "WHERE r.status != 'draft' GROUP BY a.id, a.name HAVING COUNT(*) >= 2 "
        "ORDER BY drift, a.name"
    ),
)

report(
    "review_ratings_by_reviewer",
    "quality",
    "Performance review ratings by reviewer",
    (
        "SELECT a.name AS reviewer, COUNT(*) AS reviews, "
        "COUNT(DISTINCT r.agent) AS agents, "
        "SUM(r.rating) * 10 / COUNT(*) AS avg_rating_x10, "
        "MIN(r.rating) AS min_rating, MAX(r.rating) AS max_rating, "
        "SUM(CASE WHEN r.rating = 5 THEN 1 ELSE 0 END) AS top_ratings, "
        "SUM(CASE WHEN r.rating <= 2 THEN 1 ELSE 0 END) AS low_ratings, "
        "SUM(CASE WHEN r.rating = 5 THEN 1 ELSE 0 END) * 1000 / COUNT(*) "
        "AS top_share_per_mille "
        "FROM performance_review r JOIN agent a ON a.id = r.reviewer "
        "WHERE r.status != 'draft' GROUP BY a.id, a.name "
        "ORDER BY avg_rating_x10 DESC, a.name"
    ),
    alert=("low_ratings", 1),
)

report(
    "survey_vs_qa_gap_by_agent",
    "quality",
    "Survey score against QA score by agent",
    (
        "SELECT a.name AS agent, q.evaluations AS qa_evaluations, "
        "q.score_sum * 10 / q.evaluations AS qa_avg_x10, "
        "v.responses AS surveys, v.score_sum * 200 / v.responses AS survey_pct_x10, "
        "v.score_sum * 200 / v.responses - q.score_sum * 10 / q.evaluations AS gap_x10 "
        "FROM (SELECT agent, COUNT(*) AS evaluations, SUM(score) AS score_sum "
        "FROM qa_evaluation WHERE status = 'final' GROUP BY agent) q "
        "JOIN (SELECT agent, COUNT(*) AS responses, SUM(score) AS score_sum "
        "FROM survey_response GROUP BY agent) v ON v.agent = q.agent "
        "JOIN agent a ON a.id = q.agent ORDER BY gap_x10 DESC, a.name"
    ),
    alert=("gap_x10", 100),
)

report(
    "qa_call_coverage_by_agent",
    "quality",
    "QA coverage of completed calls by agent",
    (
        "SELECT a.name AS agent, COUNT(DISTINCT c.id) AS completed_calls, "
        "COUNT(DISTINCT e.call) AS evaluated_calls, "
        "COUNT(DISTINCT e.call) * 1000 / COUNT(DISTINCT c.id) AS coverage_per_mille, "
        "COUNT(DISTINCT c.id) - COUNT(DISTINCT e.call) AS unevaluated_calls "
        "FROM call c JOIN agent a ON a.id = c.agent "
        "LEFT JOIN qa_evaluation e ON e.call = c.id "
        "AND e.status IN ('calibrated','final') "
        "WHERE c.status = 'completed' GROUP BY a.id, a.name "
        "ORDER BY coverage_per_mille, a.name"
    ),
    alert=("unevaluated_calls", 2),
)
