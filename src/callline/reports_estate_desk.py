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
