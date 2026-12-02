from typing import Any, Dict, List


def generate_industrial_plan(req: Dict[str, Any]) -> Dict[str, Any]:
    w = float(req["land_width_ft"])
    l = float(req["land_length_ft"])
    land_area = round(w * l, 1)
    facility = req.get("facility_type", "Manufacturing Factory")
    industry = req.get("industry_type", "Precision Engineering")
    employees = int(req.get("employee_count", 45))
    machinery_req = float(req.get("machinery_area_sqft", land_area * 0.30))
    storage_req = float(req.get("storage_area_sqft", land_area * 0.18))
    office_req = float(req.get("office_area_sqft", land_area * 0.08))
    loading_bays = int(req.get("loading_bays", 2))
    power_kva = float(req.get("power_requirement_kva", 150.0))
    water_kld = float(req.get("water_requirement_kld", 12.0))
    vent_ach = int(req.get("ventilation_ach", 8))
    truck_bays = int(req.get("truck_parking_bays", 4))

    # Industrial statutory perimeter setbacks (conceptual baseline for fire tender access)
    fire_corridor_pct = 32.0
    buildable_area = round(land_area * (1 - fire_corridor_pct / 100.0), 1)
    loading_apron = round(max(loading_bays * 450.0, 600.0), 1)
    utility_yard = round(max(land_area * 0.06, 500.0), 1)

    requested_covered = machinery_req + storage_req + office_req
    scale = min(1.0, buildable_area / max(requested_covered, 1.0))
    machinery_alloc = round(machinery_req * scale, 1)
    storage_alloc = round(storage_req * scale, 1)
    office_alloc = round(office_req * scale, 1)
    total_covered = round(machinery_alloc + storage_alloc + office_alloc, 1)

    zones = [
        {"zone": "Production / Machinery Floor", "area_sqft": machinery_alloc, "share_pct": round(machinery_alloc / land_area * 100, 1), "spec": "PEB / Clear-span truss (min 24 ft eave height), M30 industrial Tremix flooring"},
        {"zone": "Raw & Finished Goods Storage", "area_sqft": storage_alloc, "share_pct": round(storage_alloc / land_area * 100, 1), "spec": "Pallet racking zone with 10 ft forklift aisles & dock leveler access"},
        {"zone": "Admin, QC Lab & Welfare Block", "area_sqft": office_alloc, "share_pct": round(office_alloc / land_area * 100, 1), "spec": f"Offices, restrooms, canteen & locker room sized for {employees} staff"},
        {"zone": "Loading / Unloading Dock Apron", "area_sqft": loading_apron, "share_pct": round(loading_apron / land_area * 100, 1), "spec": f"{loading_bays} truck dock bays with hydraulic dock levelers & weather seals"},
        {"zone": "Utility Yard (Transformer/DG/STP)", "area_sqft": utility_yard, "share_pct": round(utility_yard / land_area * 100, 1), "spec": f"{power_kva:.0f} kVA HT/LT yard, acoustic DG enclosure & {water_kld:.1f} KLD ETP/STP"},
        {"zone": "Fire Corridor, Driveway & Parking", "area_sqft": round(max(land_area - total_covered - loading_apron - utility_yard, 0), 1), "share_pct": round(max(land_area - total_covered - loading_apron - utility_yard, 0) / land_area * 100, 1), "spec": f"Min 6m (20 ft) perimeter fire-tender drive + {truck_bays} heavy vehicle bays"},
    ]

    # Industrial PEB + Heavy Floor cost benchmark (~INR 1650 - 2100 / sqft covered + site infra)
    rate_map = {
        "Warehouse": 1550.0,
        "Industrial Shed": 1480.0,
        "Logistics Facility": 1680.0,
        "Workshop": 1720.0,
        "Manufacturing Factory": 1950.0,
    }
    rate = rate_map.get(facility, 1850.0)
    est_cost = round(total_covered * rate + (land_area - total_covered) * 280.0 + power_kva * 4500.0, 0)

    svg_layout = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 420" width="100%" height="100%">
  <rect width="640" height="420" fill="#0f172a" rx="12"/>
  <rect x="30" y="50" width="580" height="330" fill="#1e293b" stroke="#38bdf8" stroke-width="2" stroke-dasharray="6,4" rx="6"/>
  <text x="42" y="34" font-family="Inter, Arial, sans-serif" font-size="13" font-weight="700" fill="#f8fafc">{facility} Conceptual Site Plan ({w:.0f}' x {l:.0f}' = {land_area:,.0f} sqft)</text>
  <!-- Perimeter Fire Corridor Label -->
  <text x="320" y="68" text-anchor="middle" font-size="10" fill="#94a3b8">6m Perimeter Fire Tender Corridor &amp; Internal Truck Circulation</text>
  <!-- Production Bay -->
  <rect x="65" y="82" width="275" height="190" fill="#1d4ed8" fill-opacity="0.35" stroke="#60a5fa" stroke-width="2" rx="4"/>
  <text x="202" y="168" text-anchor="middle" font-size="12" font-weight="700" fill="#eff6ff">Production / Machinery Bay</text>
  <text x="202" y="186" text-anchor="middle" font-size="10" fill="#bfdbfe">{machinery_alloc:,.0f} sqft | {power_kva:.0f} kVA Busbar</text>
  <!-- Storage Bay -->
  <rect x="348" y="82" width="150" height="190" fill="#047857" fill-opacity="0.35" stroke="#34d399" stroke-width="2" rx="4"/>
  <text x="423" y="168" text-anchor="middle" font-size="12" font-weight="700" fill="#ecfdf5">Storage &amp; Racking</text>
  <text x="423" y="186" text-anchor="middle" font-size="10" fill="#a7f3d0">{storage_alloc:,.0f} sqft</text>
  <!-- Loading Bays -->
  <rect x="506" y="82" width="76" height="190" fill="#b45309" fill-opacity="0.35" stroke="#fbbf24" stroke-width="2" rx="4"/>
  <text x="544" y="170" text-anchor="middle" font-size="10" font-weight="700" fill="#fef3c7">Loading</text>
  <text x="544" y="184" text-anchor="middle" font-size="9" fill="#fde68a">{loading_bays} Bays</text>
  <!-- Office & Utility Strip -->
  <rect x="65" y="282" width="230" height="72" fill="#4338ca" fill-opacity="0.35" stroke="#818cf8" stroke-width="2" rx="4"/>
  <text x="180" y="316" text-anchor="middle" font-size="11" font-weight="700" fill="#eef2ff">Admin, QC &amp; Staff Welfare ({office_alloc:,.0f} sqft)</text>
  <rect x="305" y="282" width="140" height="72" fill="#334155" stroke="#94a3b8" stroke-width="2" rx="4"/>
  <text x="375" y="316" text-anchor="middle" font-size="10" font-weight="700" fill="#f1f5f9">HT / DG / ETP Yard</text>
  <rect x="455" y="282" width="127" height="72" fill="#0f766e" fill-opacity="0.35" stroke="#2dd4bf" stroke-width="2" rx="4"/>
  <text x="518" y="316" text-anchor="middle" font-size="10" font-weight="700" fill="#ccfbf1">{truck_bays} Truck Bays</text>
  <text x="320" y="402" text-anchor="middle" font-size="9" fill="#94a3b8">CONCEPTUAL INDUSTRIAL LAYOUT — Subject to Factories Act, Fire NOC, Pollution Board &amp; Structural PEB Verification</text>
</svg>'''

    return {
        "facility_type": facility,
        "industry_type": industry,
        "zones": zones,
        "space_utilization": {
            "total_land_sqft": land_area,
            "covered_built_up_sqft": total_covered,
            "ground_coverage_pct": round(total_covered / land_area * 100, 1),
            "open_logistics_and_fire_pct": round((land_area - total_covered) / land_area * 100, 1),
            "scale_warning": "Requested covered area exceeded statutory 68% max coverage and was proportionally scaled." if scale < 1.0 else "Fits comfortably within 68% industrial ground coverage.",
        },
        "machinery_layout": [
            {"bay": "Bay A - Heavy Equipment", "recommendation": "Isolate high-vibration machinery on independent reinforced inertia pads; provide 5T EOT crane bracket provision."},
            {"bay": "Bay B - Assembly & QC", "recommendation": f"Maintain {vent_ach} ACH mechanical ridge ventilation + localized fume extraction hooding."},
            {"bay": "Material Flow", "recommendation": "Unidirectional U-flow or straight-through flow from raw receiving dock to finished dispatch dock."},
        ],
        "utility_checklist": [
            f"Electrical: {power_kva:.0f} kVA sanctioned load + step-down transformer + 100% DG backup + APFC panel + lightning arrestor.",
            f"Water & Effluent: {water_kld:.1f} KLD supply + rainwater recharge pits + State Pollution Control Board (SPCB) ETP/STP compliance.",
            f"Ventilation & Thermal: {vent_ach} Air Changes/Hour via turbo-ventilators, louvers & insulated PUF roof panels.",
            f"Fire Safety: {req.get('fire_safety_level')} + 50,000L dedicated fire water tank + smoke detectors + Fire Department NOC.",
        ],
        "estimated_cost_inr": est_cost,
        "preliminary_schedule": [
            {"phase": "1. Statutory Approvals (KIADB/MIDC, Factories Inspectorate, SPCB, Fire NOC)", "weeks": "1-8"},
            {"phase": "2. Geotech, Site Grading & Heavy Machine Foundations", "weeks": "9-16"},
            {"phase": "3. PEB Steel Structure Erection, Roofing & Cladding", "weeks": "17-24"},
            {"phase": "4. Tremix Flooring, HT Electrical, Fire Hydrants & Utility Commissioning", "weeks": "25-32"},
        ],
        "engineering_review_flags": [
            "MANDATORY: Licensed Structural Engineer sign-off for PEB wind/seismic loads, crane girders, and dynamic machinery foundations.",
            "MANDATORY: Licensed Electrical Engineer (CEIG approval) for HT transformer, earthing pits, and switchgear.",
            "MANDATORY: State Fire & Emergency Services NOC & Factories Act layout approval prior to construction.",
        ],
        "svg_layout": svg_layout,
    }
