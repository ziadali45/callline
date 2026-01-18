"""Second review depth tests for the quality group: exact figures."""

from __future__ import annotations

from harness import assert_desk_registered, cli_empty_reports, expect_rows, report_result
from test_quality_review_ops import seed_quality_review

REPORTS = [
    "qa_criterion_category_review",
    "qa_evaluator_volume_review",
    "coaching_topic_review",
    "course_category_capacity_review",
    "enrollment_score_band_review",
    "performance_rating_mix_review",
]


def test_quality_review2_registered(store):
    assert_desk_registered(REPORTS, [], "quality")


def test_quality_review2_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("qa_criterion_category_review", ()),
            ("qa_evaluator_volume_review", ()),
            ("coaching_topic_review", ()),
            ("course_category_capacity_review", ()),
            ("enrollment_score_band_review", ()),
            ("performance_rating_mix_review", ()),
        ],
    )


def test_qa_criterion_category_review_exact(store, seeder):
    seed_quality_review(seeder, store)
    expect_rows(
        report_result(store, "qa_criterion_category_review"),
        "category criteria active total_weight critical_criteria largest_weight",
        ("closing", 1, 0, 20, 1, 20),
        ("opening", 2, 2, 40, 1, 30),
    )


def test_qa_evaluator_volume_review_exact(store, seeder):
    seed_quality_review(seeder, store)
    expect_rows(
        report_result(store, "qa_evaluator_volume_review"),
        "evaluator evaluations score_total avg_score finalised",
        ("AGT-0003", 3, 220, 73, 1),
        ("AGT-0001", 1, 80, 80, 0),
    )


def test_coaching_topic_review_exact(store, seeder):
    seed_quality_review(seeder, store)
    expect_rows(
        report_result(store, "coaching_topic_review"),
        "topic sessions completed scheduled agents coaches",
        ("accuracy", 1, 1, 0, 1, 1),
        ("empathy", 1, 1, 0, 1, 1),
        ("pace", 1, 0, 1, 1, 1),
    )


def test_course_category_capacity_review_exact(store, seeder):
    seed_quality_review(seeder, store)
    expect_rows(
        report_result(store, "course_category_capacity_review"),
        "category courses seats duration_hours running",
        ("product", 2, 15, 24, 1),
    )


def test_enrollment_score_band_review_exact(store, seeder):
    seed_quality_review(seeder, store)
    expect_rows(
        report_result(store, "enrollment_score_band_review"),
        "band enrollments passed agents",
        ("50-69", 1, 0, 1),
        ("90+", 1, 1, 1),
        ("below_50", 1, 0, 1),
    )


def test_performance_rating_mix_review_exact(store, seeder):
    seed_quality_review(seeder, store)
    expect_rows(
        report_result(store, "performance_rating_mix_review"),
        "rating reviews closed agents reviewers",
        (2, 1, 0, 1, 1),
        (4, 1, 0, 1, 1),
        (5, 1, 1, 1, 1),
    )
