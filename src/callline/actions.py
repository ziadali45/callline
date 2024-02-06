"""Action catalogue: importing this module registers every action."""

from __future__ import annotations

from callline import actions_ops, actions_people
from callline.actions_engine import ACTIONS, action_or_fail, run_action
from callline.specs import ActionSpec

_MODULES = (actions_people, actions_ops)

__all__ = ["ACTIONS", "ActionSpec", "action_or_fail", "run_action"]
