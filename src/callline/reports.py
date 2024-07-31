"""Report catalogue: importing this module declares every report."""

from __future__ import annotations

from callline import (
    reports_billing_ageing,
    reports_billing_desk,
    reports_campaign_desk,
    reports_campaign_yield,
    reports_campaigns,
    reports_clients,
    reports_compliance,
    reports_compliance_desk,
    reports_facilities,
    reports_finance,
    reports_interactions,
    reports_people,
    reports_quality,
    reports_quality_desk,
    reports_quality_training,
    reports_queues,
    reports_roster_desk,
    reports_roster_leave,
    reports_scheduling,
    reports_service_desk,
    reports_service_load,
    reports_telephony,
    reports_telephony_desk,
    reports_telephony_retention,
    reports_workforce,
    reports_workforce_desk,
    reports_workforce_service,
)
from callline.reports_engine import REPORTS, report_or_fail, run_report
from callline.specs import ReportSpec

_MODULES = (
    reports_clients,
    reports_queues,
    reports_people,
    reports_scheduling,
    reports_interactions,
    reports_quality,
    reports_campaigns,
    reports_telephony,
    reports_telephony_retention,
    reports_telephony_desk,
    reports_workforce,
    reports_compliance,
    reports_facilities,
    reports_finance,
    reports_service_desk,
    reports_service_load,
    reports_roster_desk,
    reports_roster_leave,
    reports_quality_desk,
    reports_quality_training,
    reports_campaign_desk,
    reports_billing_ageing,
    reports_billing_desk,
    reports_campaign_yield,
    reports_workforce_desk,
    reports_workforce_service,
    reports_compliance_desk,
    reports_billing_desk,
    reports_billing_ageing,
)

__all__ = ["REPORTS", "ReportSpec", "report_or_fail", "run_report"]
