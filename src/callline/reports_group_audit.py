"""Group audit declarations derived from the registry.

One home for the five audit-family shapes every group shares, so a
group module names only itself instead of restating its entity list
once per shape.
"""

from callline.registry import group_entities
from callline.reports_audit import declare_ageing, declare_audit, declare_trend
from callline.reports_profile import declare_profile
from callline.reports_profile2 import declare_profile2


def declare_group_audit(group: str) -> None:
    """Declare audit, ageing, trend, and profile reports for one group."""
    entities = group_entities(group)
    declare_audit(*entities)
    declare_ageing(*entities)
    declare_trend(*entities)
    declare_profile(*entities)
    declare_profile2(*entities)
