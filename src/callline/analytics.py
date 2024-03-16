"""Workforce and service analytics: pure, deterministic calculations.

Staffing uses the Erlang C model (M/M/c queue) with the standard
recursive Erlang B computation for numerical stability. Percentages are
returned as whole numbers rounded half-up; money stays in integer cents.
Invalid inputs raise typed validation errors, never silent clamps.
"""

from __future__ import annotations

import math
from decimal import ROUND_HALF_UP, Decimal

from callline.errors import validation


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise validation("bad_analytics_input", message)


def _pct(numerator: int, denominator: int) -> int:
    if denominator <= 0:
        return 0
    value = (Decimal(numerator) * 100 / Decimal(denominator)).quantize(
        Decimal("1"), rounding=ROUND_HALF_UP
    )
    return int(value)


def service_level(within_sla: int, offered: int) -> int:
    """Percentage of offered contacts answered within target."""
    _require(offered >= 0 and within_sla >= 0, "counts must be non-negative")
    _require(within_sla <= offered, "within_sla cannot exceed offered")
    return _pct(within_sla, offered)


def abandon_rate(abandoned: int, offered: int) -> int:
    _require(offered >= 0 and abandoned >= 0, "counts must be non-negative")
    _require(abandoned <= offered, "abandoned cannot exceed offered")
    return _pct(abandoned, offered)


def occupancy(talk_seconds: int, staffed_seconds: int) -> int:
    _require(talk_seconds >= 0 and staffed_seconds >= 0, "seconds must be non-negative")
    _require(talk_seconds <= staffed_seconds, "talk cannot exceed staffed time")
    return _pct(talk_seconds, staffed_seconds)


def shrinkage(planned_agents: int, shrinkage_pct: int) -> int:
    """Agents to roster so shrinkage still leaves the planned number."""
    _require(planned_agents >= 0, "planned_agents must be non-negative")
    _require(0 <= shrinkage_pct < 100, "shrinkage_pct must be 0..99")
    if planned_agents == 0:
        return 0
    needed = Decimal(planned_agents) * 100 / Decimal(100 - shrinkage_pct)
    return int(needed.to_integral_value(rounding="ROUND_CEILING"))


def traffic_erlangs(contacts: int, aht_seconds: int, interval_seconds: int = 1800) -> float:
    """Offered load in erlangs for one interval."""
    _require(contacts >= 0 and aht_seconds >= 0, "contacts and aht must be non-negative")
    _require(interval_seconds > 0, "interval must be positive")
    return contacts * aht_seconds / interval_seconds


def erlang_b(erlangs: float, agents: int) -> float:
    """Blocking probability via the stable recursive formula."""
    _require(erlangs >= 0, "erlangs must be non-negative")
    _require(agents >= 0, "agents must be non-negative")
    blocking = 1.0
    for server in range(1, agents + 1):
        blocking = (erlangs * blocking) / (server + erlangs * blocking)
    return blocking


def erlang_c(erlangs: float, agents: int) -> float:
    """Probability a contact waits, M/M/c."""
    _require(agents > 0, "agents must be positive")
    _require(erlangs < agents, "system unstable: erlangs must be below agents")
    blocking = erlang_b(erlangs, agents)
    return blocking / (1 - (erlangs / agents) * (1 - blocking))


def service_level_erlang(
    contacts: int,
    aht_seconds: int,
    agents: int,
    target_seconds: int,
    interval_seconds: int = 1800,
) -> int:
    """Predicted % answered within target_seconds (Erlang C)."""
    _require(target_seconds >= 0, "target must be non-negative")
    erlangs = traffic_erlangs(contacts, aht_seconds, interval_seconds)
    if erlangs == 0:
        return 100
    wait_probability = erlang_c(erlangs, agents)
    exponent = -(agents - erlangs) * target_seconds / aht_seconds if aht_seconds else 0.0
    within = 1 - wait_probability * math.exp(exponent)
    return int((Decimal(str(within)) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def agents_for_service_level(
    contacts: int,
    aht_seconds: int,
    target_pct: int,
    target_seconds: int,
    interval_seconds: int = 1800,
    max_agents: int = 500,
) -> int:
    """Smallest agent count meeting the service-level target."""
    _require(0 < target_pct <= 100, "target_pct must be 1..100")
    erlangs = traffic_erlangs(contacts, aht_seconds, interval_seconds)
    agents = math.floor(erlangs) + 1
    while agents <= max_agents:
        if (
            service_level_erlang(contacts, aht_seconds, agents, target_seconds, interval_seconds)
            >= target_pct
        ):
            return agents
        agents += 1
    raise validation(
        "staffing_unreachable",
        f"no staffing up to {max_agents} meets {target_pct}% in {target_seconds}s",
    )


def forecast_accuracy(expected: int, actual: int) -> int:
    """100 minus absolute percentage error, floored at zero."""
    _require(expected >= 0 and actual >= 0, "counts must be non-negative")
    if expected == 0:
        return 100 if actual == 0 else 0
    error = abs(actual - expected)
    return max(0, 100 - _pct(error, expected))


def ageing_bucket(days_overdue: int) -> str:
    _require(days_overdue >= 0, "days_overdue must be non-negative")
    if days_overdue == 0:
        return "current"
    if days_overdue <= 30:
        return "1-30"
    if days_overdue <= 60:
        return "31-60"
    if days_overdue <= 90:
        return "61-90"
    return "90+"


def weighted_qa_score(scores: list[tuple[int, int]]) -> int:
    """Weighted mean of (score, weight) pairs, half-up."""
    _require(bool(scores), "at least one criterion score is required")
    total_weight = 0
    weighted = 0
    for score, weight in scores:
        _require(0 <= score <= 100, "score must be 0..100")
        _require(weight > 0, "weight must be positive")
        weighted += score * weight
        total_weight += weight
    value = (Decimal(weighted) / Decimal(total_weight)).quantize(
        Decimal("1"), rounding=ROUND_HALF_UP
    )
    return int(value)


def cost_per_contact(total_cost_cents: int, contacts: int) -> int:
    _require(total_cost_cents >= 0, "cost must be non-negative")
    _require(contacts > 0, "contacts must be positive")
    value = (Decimal(total_cost_cents) / Decimal(contacts)).quantize(
        Decimal("1"), rounding=ROUND_HALF_UP
    )
    return int(value)
