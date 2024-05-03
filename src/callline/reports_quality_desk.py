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
