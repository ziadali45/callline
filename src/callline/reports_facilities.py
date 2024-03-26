"""Report declarations: facilities."""

from callline.reports_engine import declare
from callline.specs import ReportSpec

declare(
    ReportSpec(
        name="sites_capacity",
        group="facilities",
        title="Site seat capacity",
        sql=(
            "SELECT name, city, capacity_seats FROM site WHERE status = 'active' "
            "ORDER BY capacity_seats DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="workstations_by_status",
        group="facilities",
        title="Workstations by status",
        sql=(
            "SELECT status, COUNT(*) AS workstations FROM workstation GROUP BY status "
            "ORDER BY status "
        ),
    )
)

declare(
    ReportSpec(
        name="headsets_by_status",
        group="facilities",
        title="Headsets by status",
        sql=(
            "SELECT status, COUNT(*) AS headsets, SUM(cost) AS cost_cents FROM "
            "headset_asset GROUP BY status ORDER BY status "
        ),
    )
)

declare(
    ReportSpec(
        name="licence_spend",
        group="facilities",
        title="Software licence spend by product",
        sql=(
            "SELECT product, seats, annual_cost AS annual_cost_cents, expires_on FROM "
            "software_license WHERE status IN ('active','expiring') ORDER BY "
            "annual_cost_cents DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="licences_expiring",
        group="facilities",
        title="Licences expiring by a date",
        sql=(
            "SELECT product, seats, expires_on FROM software_license WHERE status IN "
            "('active','expiring') AND expires_on <= :until ORDER BY expires_on "
        ),
    )
)

declare(
    ReportSpec(
        name="vendors_by_category",
        group="facilities",
        title="Vendors by category",
        sql=(
            "SELECT category, COUNT(*) AS vendors FROM vendor WHERE status = 'active' "
            "GROUP BY category ORDER BY vendors DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="purchase_orders_open",
        group="facilities",
        title="Open purchase orders by vendor",
        sql=(
            "SELECT v.name AS vendor, COUNT(*) AS orders, SUM(p.amount) AS "
            "amount_cents FROM purchase_order p JOIN vendor v ON v.id = p.vendor "
            "WHERE p.status IN ('approved','received') GROUP BY v.name ORDER BY "
            "amount_cents DESC "
        ),
        alert_column="amount_cents",
        alert_above=0,
    )
)

declare(
    ReportSpec(
        name="workstation_occupancy",
        group="facilities",
        title="Workstation occupancy by site",
        sql=(
            "SELECT s.name AS site, COUNT(w.id) AS workstations, SUM(CASE WHEN "
            "w.status = 'assigned' THEN 1 ELSE 0 END) AS assigned FROM site s LEFT "
            "JOIN workstation w ON w.site = s.id GROUP BY s.name ORDER BY "
            "workstations DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="headsets_by_model",
        group="facilities",
        title="Headsets by model and status",
        sql=(
            "SELECT model, status, COUNT(*) AS headsets, SUM(cost) AS cost_cents "
            "FROM headset_asset GROUP BY model, status ORDER BY headsets DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="licence_seats",
        group="facilities",
        title="Software licence seats by product",
        sql=(
            "SELECT product, SUM(seats) AS seats, SUM(annual_cost) AS cost_cents "
            "FROM software_license GROUP BY product ORDER BY cost_cents DESC "
        ),
    )
)
