"""Estate-desk reports: sites, workstations, headsets, and seating.

Ages are whole days from ``unixepoch`` differences divided by 86400 and
ratios are integer basis points (multiplication before division), so
every figure is exact; ``:as_of`` is caller-supplied. A workstation is
usable while available or assigned; maintenance and retired seats are
counted apart so capacity fill never flatters a site.
"""

from callline.reports_engine import report

report(
    "site_capacity_utilisation",
    "facilities",
    "Workstation fill against seat capacity by site",
    (
        "SELECT s.name AS site, s.city AS city, s.status AS status, s.capacity_seats AS "
        "capacity, COUNT(w.id) AS workstations, COALESCE(SUM(w.status = 'assigned'), 0) AS "
        "assigned, COALESCE(SUM(w.status = 'available'), 0) AS available, "
        "COALESCE(SUM(w.status = 'maintenance'), 0) AS maintenance, "
        "COALESCE(SUM(w.status = 'retired'), 0) AS retired, COUNT(w.id) * 10000 / "
        "MAX(s.capacity_seats, 1) AS fill_bp, COALESCE(SUM(w.status = 'assigned'), 0) * "
        "10000 / MAX(s.capacity_seats, 1) AS assigned_bp, MAX(COUNT(w.id) - "
        "s.capacity_seats, 0) AS over_capacity FROM site s LEFT JOIN workstation w ON "
        "w.site = s.id GROUP BY s.id, s.name, s.city, s.status, s.capacity_seats ORDER BY "
        "fill_bp DESC, site"
    ),
    alert=("over_capacity", 0),
)

report(
    "site_age_by_country",
    "facilities",
    "Site age and capacity profile by country",
    (
        "SELECT country, COUNT(*) AS sites, SUM(status = 'active') AS active_sites, "
        "SUM(status = 'planned') AS planned_sites, SUM(status = 'closed') AS closed_sites, "
        "SUM(capacity_seats) AS capacity_seats, SUM(capacity_seats) * 10 / COUNT(*) AS "
        "avg_capacity_x10, MIN(opened_on) AS earliest_opened, MAX((unixepoch(:as_of) - "
        "unixepoch(opened_on)) / 86400) AS oldest_site_days, SUM((unixepoch(:as_of) - "
        "unixepoch(opened_on)) / 86400) * 10 / COUNT(*) AS avg_age_days_x10, "
        "SUM(status = 'planned' AND (unixepoch(:as_of) - unixepoch(opened_on)) / 86400 > 90) "
        "AS stale_planned FROM site GROUP BY country ORDER BY capacity_seats DESC, country"
    ),
    alert=("stale_planned", 0),
)

report(
    "workstation_floor_load",
    "facilities",
    "Workstation load by site and floor",
    (
        "SELECT s.name AS site, COALESCE(w.floor, 'unfloored') AS floor, COUNT(*) AS "
        "workstations, SUM(w.status = 'assigned') AS assigned, SUM(w.status = 'available') "
        "AS available, SUM(w.status = 'maintenance') AS maintenance, SUM(w.status = "
        "'retired') AS retired, SUM(w.status = 'assigned') * 10000 / COUNT(*) AS "
        "assigned_bp, SUM(w.status = 'maintenance') * 10000 / COUNT(*) AS maintenance_bp "
        "FROM workstation w JOIN site s ON s.id = w.site GROUP BY s.id, s.name, "
        "COALESCE(w.floor, 'unfloored') ORDER BY site, floor"
    ),
    alert=("maintenance", 0),
)

report(
    "workstation_agent_coverage",
    "facilities",
    "Assigned workstation agent coverage by site",
    (
        "SELECT s.name AS site, COUNT(w.id) AS workstations, COALESCE(SUM(w.status = "
        "'assigned' AND w.agent IS NOT NULL), 0) AS assigned_with_agent, "
        "COALESCE(SUM(w.status = 'assigned' AND w.agent IS NULL), 0) AS "
        "assigned_without_agent, COALESCE(SUM(w.status = 'available' AND w.agent IS NOT "
        "NULL), 0) AS available_with_agent, COALESCE(SUM(w.status = 'maintenance' AND "
        "w.agent IS NOT NULL), 0) AS maintenance_with_agent, COALESCE(SUM(w.status = "
        "'retired' AND w.agent IS NOT NULL), 0) AS retired_with_agent, "
        "COALESCE(SUM(w.status = 'assigned' AND w.agent IS NOT NULL), 0) * 10000 / "
        "MAX(COALESCE(SUM(w.status = 'assigned'), 0), 1) AS coverage_bp FROM site s LEFT "
        "JOIN workstation w ON w.site = s.id GROUP BY s.id, s.name ORDER BY "
        "assigned_without_agent DESC, site"
    ),
    alert=("assigned_without_agent", 0),
)

report(
    "workstation_maintenance_burden",
    "facilities",
    "Maintenance and retirement burden by site",
    (
        "SELECT s.name AS site, s.status AS site_status, COUNT(*) AS workstations, "
        "SUM(w.status IN ('available', 'assigned')) AS usable, SUM(w.status = 'maintenance') "
        "AS maintenance, SUM(w.status = 'retired') AS retired, SUM(w.status = 'maintenance') "
        "* 10000 / COUNT(*) AS maintenance_bp, SUM(w.status = 'retired') * 10000 / COUNT(*) "
        "AS retired_bp, SUM(w.status IN ('available', 'assigned')) * 10000 / COUNT(*) AS "
        "usable_bp FROM workstation w JOIN site s ON s.id = w.site GROUP BY s.id, s.name, "
        "s.status ORDER BY maintenance_bp DESC, site"
    ),
    alert=("maintenance_bp", 2500),
)

report(
    "headset_stock_position",
    "facilities",
    "Headset stock position by model",
    (
        "SELECT model, COUNT(*) AS headsets, SUM(status = 'in_stock') AS in_stock, "
        "SUM(status = 'issued') AS issued, SUM(status = 'repair') AS repair, "
        "SUM(status = 'retired') AS retired, SUM(CASE WHEN status = 'in_stock' THEN cost "
        "ELSE 0 END) AS stock_value_cents, SUM(CASE WHEN status = 'issued' THEN cost ELSE 0 "
        "END) AS issued_value_cents, SUM(cost) AS total_cost_cents, SUM(status = 'issued') * "
        "10000 / COUNT(*) AS issued_bp, SUM(status = 'repair') * 10000 / COUNT(*) AS "
        "repair_bp FROM headset_asset GROUP BY model ORDER BY repair_bp DESC, model"
    ),
    alert=("repair_bp", 2000),
)

report(
    "headset_age_bands",
    "facilities",
    "Headsets by age band since purchase",
    (
        "WITH bands(band, lo, hi) AS (VALUES ('0-364', -100000, 364), ('365-729', 365, 729), "
        "('730-1094', 730, 1094), ('1095+', 1095, 100000)) SELECT b.band AS band, COUNT(h.id) "
        "AS headsets, COALESCE(SUM(h.status = 'issued'), 0) AS issued, "
        "COALESCE(SUM(h.status = 'repair'), 0) AS repair, COALESCE(SUM(h.status = "
        "'retired'), 0) AS retired, COALESCE(SUM(h.cost), 0) AS cost_cents, COUNT(h.id) * "
        "10000 / MAX((SELECT COUNT(*) FROM headset_asset), 1) AS share_bp FROM bands b LEFT "
        "JOIN headset_asset h ON (unixepoch(:as_of) - unixepoch(h.purchased_on)) / 86400 "
        "BETWEEN b.lo AND b.hi GROUP BY b.band, b.lo ORDER BY b.lo"
    ),
    alert=("repair", 0),
)

report(
    "headset_agent_holdings",
    "facilities",
    "Headsets held per agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS holdings, SUM(h.status = 'issued') AS issued, "
        "SUM(h.status = 'in_stock') AS in_stock, SUM(h.status = 'repair') AS repair, "
        "SUM(h.status = 'retired') AS retired, SUM(h.cost) AS total_cost_cents, "
        "MAX((unixepoch(:as_of) - unixepoch(h.purchased_on)) / 86400) AS oldest_age_days "
        "FROM headset_asset h JOIN agent a ON a.id = h.agent GROUP BY a.id, a.name ORDER BY "
        "holdings DESC, agent"
    ),
    alert=("holdings", 2),
)

report(
    "headset_replacement_candidates",
    "facilities",
    "Headsets aged three years or more still in service",
    (
        "SELECT h.serial AS serial, h.model AS model, h.status AS status, "
        "(unixepoch(:as_of) - unixepoch(h.purchased_on)) / 86400 AS age_days, h.cost AS "
        "cost_cents, COALESCE(a.name, 'unassigned') AS holder FROM headset_asset h LEFT "
        "JOIN agent a ON a.id = h.agent WHERE h.status != 'retired' AND (unixepoch(:as_of) - "
        "unixepoch(h.purchased_on)) / 86400 >= 1095 ORDER BY age_days DESC, serial"
    ),
    alert=("age_days", 1460),
)

report(
    "agent_seating_coverage_by_site",
    "facilities",
    "Seated agents against assigned workstations by site",
    (
        "SELECT s.name AS site, s.status AS site_status, COUNT(DISTINCT a.id) AS agents, "
        "COUNT(DISTINCT CASE WHEN w.id IS NOT NULL THEN a.id END) AS seated_agents, "
        "COUNT(DISTINCT a.id) - COUNT(DISTINCT CASE WHEN w.id IS NOT NULL THEN a.id END) AS "
        "unseated_agents, COUNT(DISTINCT CASE WHEN w.id IS NOT NULL THEN a.id END) * 10000 / "
        "MAX(COUNT(DISTINCT a.id), 1) AS seated_bp, COUNT(DISTINCT w.id) AS "
        "assigned_workstations FROM site s LEFT JOIN agent a ON a.site = s.id AND a.status "
        "IN ('active', 'on_leave') LEFT JOIN workstation w ON w.agent = a.id AND w.status = "
        "'assigned' GROUP BY s.id, s.name, s.status ORDER BY unseated_agents DESC, site"
    ),
    alert=("unseated_agents", 0),
)
