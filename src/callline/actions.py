"""Action catalogue: importing this module registers every action."""

from __future__ import annotations

from types import ModuleType

from callline import (
    actions_billing_desk,
    actions_campaign_desk,
    actions_campaigns_audit,
    actions_campaigns_dependents,
    actions_campaigns_depth,
    actions_campaigns_insight,
    actions_campaigns_review,
    actions_clients_audit,
    actions_clients_dependents,
    actions_clients_depth,
    actions_clients_desk,
    actions_clients_insight,
    actions_clients_review,
    actions_compliance_audit,
    actions_compliance_dependents,
    actions_compliance_depth,
    actions_compliance_desk,
    actions_compliance_insight,
    actions_estate_desk,
    actions_facilities_audit,
    actions_facilities_dependents,
    actions_facilities_depth,
    actions_facilities_insight,
    actions_finance_audit,
    actions_finance_dependents,
    actions_finance_depth,
    actions_finance_desk,
    actions_finance_insight,
    actions_interactions_audit,
    actions_interactions_dependents,
    actions_interactions_depth,
    actions_interactions_desk,
    actions_interactions_insight,
    actions_interactions_review,
    actions_ops,
    actions_people,
    actions_people_audit,
    actions_people_dependents,
    actions_people_depth,
    actions_people_desk,
    actions_people_insight,
    actions_people_review,
    actions_quality_audit,
    actions_quality_dependents,
    actions_quality_depth,
    actions_quality_desk,
    actions_quality_insight,
    actions_quality_review,
    actions_queues_audit,
    actions_queues_dependents,
    actions_queues_depth,
    actions_queues_desk,
    actions_queues_insight,
    actions_queues_review,
    actions_roster_desk,
    actions_scheduling_audit,
    actions_scheduling_dependents,
    actions_scheduling_depth,
    actions_scheduling_desk,
    actions_scheduling_insight,
    actions_scheduling_review,
    actions_service_desk,
    actions_telephony_audit,
    actions_telephony_dependents,
    actions_telephony_depth,
    actions_telephony_desk,
    actions_telephony_insight,
    actions_workforce_audit,
    actions_workforce_dependents,
    actions_workforce_depth,
    actions_workforce_desk,
    actions_workforce_insight,
)
from callline.actions_engine import ACTIONS, action_or_fail, run_action
from callline.specs import ActionSpec

_MODULES = tuple(
    module
    for module in list(globals().values())
    if isinstance(module, ModuleType) and module.__name__.startswith("callline.actions_")
)

__all__ = ["ACTIONS", "ActionSpec", "action_or_fail", "run_action"]
