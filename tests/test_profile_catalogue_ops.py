"""Catalogue guards for the derived profile report families."""

from __future__ import annotations

import pytest

from callline.actions_engine import ACTIONS
from callline.registry import ENTITIES
from callline.reports_engine import REPORTS
from harness import group_entities, profile2_reports, profile_reports

GROUPS = [
    "people",
    "queues",
    "clients",
    "scheduling",
    "interactions",
    "quality",
    "campaigns",
    "telephony",
    "workforce",
    "compliance",
    "facilities",
    "finance",
]
PROFILE_SUFFIXES = (
    "_completeness_profile",
    "_freshness_profile",
    "_weekday_profile",
    "_code_span_profile",
    "_notes_profile",
    "_ref_coverage_profile",
)
PROFILE2_SUFFIXES = (
    "_lifecycle_profile2",
    "_text_span_profile2",
    "_flag_mix_profile2",
    "_date_span_profile2",
    "_numeric_bands_profile2",
    "_status_age_profile2",
)


def test_catalogue_counts_exact():
    assert len(ENTITIES) == 72
    assert len(REPORTS) == 2692
    assert len(ACTIONS) == 496
    leaves = len(ENTITIES) * 6 + len(REPORTS) + len(ACTIONS) + 10
    assert leaves == 3630


@pytest.mark.parametrize("group", GROUPS)
def test_profile_families_cover_group(group):
    entities = group_entities(group)
    assert len(entities) == 6
    names = profile_reports(group)
    for entity in entities:
        for suffix in PROFILE_SUFFIXES:
            spec = ENTITIES[entity]
            if suffix == "_ref_coverage_profile" and not spec.ref_fields():
                assert f"{entity}{suffix}" not in names
            else:
                assert f"{entity}{suffix}" in names
    assert all(REPORTS[name].group == group for name in names)


@pytest.mark.parametrize("group", GROUPS)
def test_profile2_families_cover_group(group):
    entities = group_entities(group)
    names = profile2_reports(group)
    for entity in entities:
        spec = ENTITIES[entity]
        for suffix in PROFILE2_SUFFIXES:
            if (
                suffix == "_date_span_profile2"
                and not any(field.kind in ("date", "stamp") for field in spec.fields)
            ) or (
                suffix == "_numeric_bands_profile2"
                and not any(field.kind in ("int", "money") for field in spec.fields)
            ):
                assert f"{entity}{suffix}" not in names
            else:
                assert f"{entity}{suffix}" in names
    assert all(REPORTS[name].group == group for name in names)


def test_profile_report_titles_are_plain():
    for name, spec in REPORTS.items():
        if name.endswith(PROFILE_SUFFIXES + PROFILE2_SUFFIXES):
            assert spec.title
            assert "_" not in spec.title


def test_profile_freshness_alert_columns():
    for name, spec in REPORTS.items():
        if name.endswith("_freshness_profile"):
            assert spec.alert_column == "stale"
            assert spec.alert_above == 0
        if name.endswith("_date_span_profile2"):
            assert spec.alert_column == "before_as_of"
            assert spec.alert_above == 0


def test_dependents_aliases_never_collide():
    for name, spec in REPORTS.items():
        if name.endswith("_dependents_audit"):
            aliases = [
                part.rsplit(" AS ", 1)[1].strip() for part in spec.sql.split(", (SELECT")[1:]
            ]
            assert len(aliases) == len(set(aliases)), name
