"""Action catalogue: importing this module registers every action."""

from __future__ import annotations

from callline import (
    actions_billing_desk,
    actions_campaign_desk,
    actions_campaigns_insight,
    actions_clients_desk,
    actions_compliance_desk,
    actions_compliance_insight,
    actions_estate_desk,
    actions_facilities_insight,
    actions_finance_desk,
    actions_finance_insight,
    actions_interactions_desk,
    actions_interactions_insight,
    actions_ops,
    actions_people,
    actions_people_desk,
    actions_people_insight,
    actions_quality_desk,
    actions_quality_insight,
    actions_queues_desk,
    actions_queues_insight,
    actions_roster_desk,
    actions_scheduling_desk,
    actions_service_desk,
    actions_telephony_desk,
    actions_telephony_insight,
    actions_workforce_desk,
    actions_workforce_insight,
)
from callline.actions_engine import ACTIONS, action_or_fail, run_action
from callline.specs import ActionSpec

_MODULES = (
    actions_people,
    actions_ops,
    actions_service_desk,
    actions_roster_desk,
    actions_quality_desk,
    actions_billing_desk,
    actions_campaign_desk,
    actions_campaigns_insight,
    actions_telephony_desk,
    actions_workforce_desk,
    actions_compliance_desk,
    actions_estate_desk,
    actions_finance_desk,
    actions_queues_desk,
    actions_people_desk,
    actions_interactions_desk,
    actions_interactions_insight,
    actions_clients_desk,
    actions_scheduling_desk,
    actions_compliance_insight,
    actions_facilities_insight,
    actions_telephony_insight,
    actions_finance_insight,
    actions_people_insight,
    actions_queues_insight,
    actions_workforce_insight,
    actions_campaigns_insight,
    actions_quality_insight,
    actions_interactions_insight,
)

__all__ = ["ACTIONS", "ActionSpec", "action_or_fail", "run_action"]
