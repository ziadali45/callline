import pytest

from callline import analytics
from callline.errors import CalllineError


def test_service_level_and_abandon():
    assert analytics.service_level(80, 100) == 80
    assert analytics.service_level(1, 3) == 33
    assert analytics.service_level(0, 0) == 0
    assert analytics.abandon_rate(5, 200) == 3  # 2.5 half-up
    with pytest.raises(CalllineError):
        analytics.service_level(101, 100)


def test_occupancy_and_shrinkage():
    assert analytics.occupancy(2700, 3600) == 75
    assert analytics.shrinkage(70, 30) == 100
    assert analytics.shrinkage(0, 50) == 0
    with pytest.raises(CalllineError):
        analytics.shrinkage(10, 100)


def test_erlang_known_values():
    assert analytics.traffic_erlangs(100, 180) == 10.0
    assert analytics.erlang_b(0, 5) == 0.0
    # Classic table: 10 erlangs, 15 agents -> wait probability ~0.10
    assert 0.05 < analytics.erlang_c(10, 15) < 0.20
    with pytest.raises(CalllineError):
        analytics.erlang_c(10, 10)


def test_agents_for_service_level_monotonic():
    few = analytics.agents_for_service_level(100, 180, 80, 20)
    many = analytics.agents_for_service_level(200, 180, 80, 20)
    assert many > few
    level = analytics.service_level_erlang(100, 180, few, 20)
    assert level >= 80
    below = analytics.service_level_erlang(100, 180, few - 1, 20)
    assert below < 80


def test_forecast_accuracy_and_ageing():
    assert analytics.forecast_accuracy(100, 100) == 100
    assert analytics.forecast_accuracy(100, 110) == 90
    assert analytics.forecast_accuracy(0, 5) == 0
    assert analytics.ageing_bucket(0) == "current"
    assert analytics.ageing_bucket(30) == "1-30"
    assert analytics.ageing_bucket(91) == "90+"


def test_weighted_qa_and_cost():
    assert analytics.weighted_qa_score([(80, 1), (100, 1)]) == 90
    assert analytics.weighted_qa_score([(80, 3), (100, 1)]) == 85
    assert analytics.cost_per_contact(10000, 3) == 3333
    with pytest.raises(CalllineError):
        analytics.weighted_qa_score([])
