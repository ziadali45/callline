"""Report declarations: facilities depth views.

Second-order facilities views: site capacity load, workstation
floor mix, headset model load, licence vendor exposure, vendor
category terms, purchase-order vendor load, site asset depth, and
agent equipment depth. Money is integer cents.
"""

from callline.reports_engine import report

report(
    "site_capacity_load",
    "facilities",
    "Site capacity load",
    (
        "SELECT s.name AS site, s.city AS city, s.capacity_seats AS capacity_seats, "
        "(SELECT COUNT(*) FROM workstation w WHERE w.site = s.id) AS workstations, "
        "(SELECT COUNT(*) FROM workstation w WHERE w.site = s.id AND w.status = 'assigned') "
        "AS assigned, s.status AS status FROM site s ORDER BY s.name"
    ),
)
report(
    "workstation_floor_mix",
    "facilities",
    "Workstations by floor",
    (
        "SELECT floor, COUNT(*) AS workstations, SUM(status = 'assigned') AS assigned, "
        "SUM(status = 'maintenance') AS maintenance, SUM(status = 'available') AS available, "
        "COUNT(DISTINCT site) AS sites FROM workstation GROUP BY floor ORDER BY floor"
    ),
    alert=("maintenance", 2),
)
report(
    "headset_model_load",
    "facilities",
    "Headsets by model",
    (
        "SELECT model, COUNT(*) AS headsets, SUM(status = 'issued') AS issued, "
        "SUM(status = 'repair') AS repair, SUM(cost) AS cost_cents, "
        "MAX(cost) AS max_cost_cents FROM headset_asset GROUP BY model ORDER BY model"
    ),
    alert=("repair", 2),
)
report(
    "licence_vendor_exposure",
    "facilities",
    "Licences by vendor",
    (
        "SELECT v.name AS vendor, COUNT(*) AS licences, SUM(l.seats) AS seats,  "
        "SUM(l.annual_cost) AS annual_cost_cents, SUM(l.status = 'expiring') AS expiring,  "
        "MIN(l.expires_on) AS earliest_expiry FROM software_license l  "
        "JOIN vendor v ON v.id = l.vendor GROUP BY v.name ORDER BY v.name"
    ),
    alert=("expiring", 1),
)
report(
    "vendor_category_terms",
    "facilities",
    "Vendors by category",
    (
        "SELECT category, COUNT(*) AS vendors, SUM(status = 'active') AS active, "
        "SUM(payment_terms_days) * 100 / COUNT(*) AS avg_terms_x100, "
        "MAX(payment_terms_days) AS max_terms FROM vendor GROUP BY category ORDER BY category"
    ),
)
report(
    "purchase_order_vendor_load",
    "facilities",
    "Purchase orders by vendor",
    (
        "SELECT v.name AS vendor, COUNT(*) AS orders, SUM(p.amount) AS amount_cents, "
        "SUM(p.status = 'received') AS received, SUM(p.status = 'invoiced') AS invoiced, "
        "MAX(p.amount) AS max_amount_cents FROM purchase_order p "
        "JOIN vendor v ON v.id = p.vendor GROUP BY v.name ORDER BY v.name"
    ),
)
report(
    "site_asset_depth",
    "facilities",
    "Asset depth by site",
    (
        "SELECT s.name AS site, "
        "(SELECT COUNT(*) FROM workstation w WHERE w.site = s.id) AS workstations, "
        "(SELECT COUNT(*) FROM extension e WHERE e.site = s.id) AS extensions, "
        "(SELECT COUNT(*) FROM trunk t WHERE t.site = s.id) AS trunks, "
        "(SELECT COUNT(*) FROM agent a WHERE a.site = s.id) AS agents "
        "FROM site s ORDER BY s.name"
    ),
)
report(
    "agent_equipment_depth",
    "facilities",
    "Equipment depth by agent",
    (
        "SELECT a.name AS agent, "
        "(SELECT COUNT(*) FROM workstation w WHERE w.agent = a.id) AS workstations, "
        "(SELECT COUNT(*) FROM headset_asset h WHERE h.agent = a.id) AS headsets, "
        "(SELECT COUNT(*) FROM extension e WHERE e.agent = a.id) AS extensions "
        "FROM agent a WHERE EXISTS (SELECT 1 FROM workstation w WHERE w.agent = a.id) "
        "OR EXISTS (SELECT 1 FROM headset_asset h WHERE h.agent = a.id) ORDER BY a.name"
    ),
)
