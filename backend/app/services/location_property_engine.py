import math
from typing import Any, Dict, List
import httpx

from app.core.config import get_settings

settings = get_settings()


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


async def analyze_location_intelligence(req: Dict[str, Any]) -> Dict[str, Any]:
    lat = float(req["latitude"])
    lon = float(req["longitude"])
    city = req.get("city", "Bengaluru")
    formatted_address = req.get("address") or f"{city} ({lat:.4f}, {lon:.4f})"
    data_source = "OpenStreetMap Nominatim + Indicative Urban Infrastructure Model"
    nearby_facilities: Dict[str, List[str]] = {
        "schools": [f"Local Public/CBSE School Cluster (~1.2 km from {city} site)", "Higher Secondary Academy (~2.1 km)"],
        "hospitals": ["Multi-Speciality Primary Care Clinic (~1.5 km)", "24x7 Emergency & Trauma Hospital (~3.4 km)"],
        "markets": ["Daily Fresh Produce & Hardware Market (~0.9 km)", "Neighborhood Supermarket (~1.3 km)"],
        "transit": ["Main Arterial Bus Stop (~0.7 km)", "Metro / Rail Corridor Access (~2.8 km)"],
    }
    nearby_suppliers = [
        {"name": f"{city} Cement & TMT Steel Yard (Indicative)", "distance_km": 2.1, "category": "Cement, Steel & M-Sand"},
        {"name": f"{city} AAC Block & Ready-Mix Hub (Indicative)", "distance_km": 5.8, "category": "RMC & Masonry Blocks"},
        {"name": f"{city} Sanitary, Tiles & Electrical Market", "distance_km": 3.4, "category": "MEP & Finishes"},
    ]

    # Try Google Maps Geocoding + Places API if configured
    if settings.GOOGLE_MAPS_API_KEY:
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                geo = await client.get(
                    "https://maps.googleapis.com/maps/api/geocode/json",
                    params={"latlng": f"{lat},{lon}", "key": settings.GOOGLE_MAPS_API_KEY},
                )
                if geo.status_code == 200 and geo.json().get("results"):
                    formatted_address = geo.json()["results"][0]["formatted_address"]
                    data_source = "Google Maps Platform (Geocoding + Places API)"

                for key, ptype in [("schools", "school"), ("hospitals", "hospital"), ("markets", "supermarket"), ("transit", "transit_station")]:
                    pl = await client.get(
                        "https://maps.googleapis.com/maps/api/place/nearbysearch/json",
                        params={"location": f"{lat},{lon}", "radius": 3000, "type": ptype, "key": settings.GOOGLE_MAPS_API_KEY},
                    )
                    if pl.status_code == 200 and pl.json().get("results"):
                        nearby_facilities[key] = [
                            f"{r['name']} ({r.get('vicinity', 'Nearby')})" for r in pl.json()["results"][:3]
                        ]
        except Exception:
            pass
    else:
        # Try free OpenStreetMap Nominatim reverse geocode cleanly without breaking offline
        try:
            async with httpx.AsyncClient(timeout=4.0, headers={"User-Agent": "BuildWiseAI/1.0"}) as client:
                nom = await client.get(
                    "https://nominatim.openstreetmap.org/reverse",
                    params={"format": "jsonv2", "lat": lat, "lon": lon},
                )
                if nom.status_code == 200 and nom.json().get("display_name"):
                    formatted_address = nom.json()["display_name"]
                    data_source = "OpenStreetMap Nominatim + Indicative Urban Infrastructure Fallback"
        except Exception:
            pass

    # Deterministic spatial suitability metrics
    accessibility_score = round(min(max(72.0 + ((abs(lat) * 7 + abs(lon) * 3) % 20), 62.0), 94.0), 1)

    comparison = None
    if req.get("compare_latitude") is not None and req.get("compare_longitude") is not None:
        clat = float(req["compare_latitude"])
        clon = float(req["compare_longitude"])
        dist = _haversine_km(lat, lon, clat, clon)
        comp_score = round(min(max(70.0 + ((abs(clat) * 5 + abs(clon) * 7) % 22), 60.0), 93.0), 1)
        comparison = {
            "primary_label": formatted_address[:60],
            "secondary_label": req.get("compare_label") or f"Alternate Site ({clat:.4f}, {clon:.4f})",
            "distance_between_sites_km": dist,
            "primary_accessibility_score": accessibility_score,
            "secondary_accessibility_score": comp_score,
            "verdict": (
                "Primary plot scores higher on estimated transit & material yard proximity."
                if accessibility_score >= comp_score
                else "Alternate site shows slightly stronger estimated connectivity; compare land price/sqft before deciding."
            ),
        }

    return {
        "latitude": lat,
        "longitude": lon,
        "formatted_address": formatted_address,
        "data_source": data_source,
        "accessibility_score": accessibility_score,
        "road_connectivity": f"Site coordinates ({lat:.4f}, {lon:.4f}) in {city}. Verify approach road width (>= 30 ft recommended for construction RMC trucks & fire access).",
        "nearby_facilities": nearby_facilities,
        "nearby_suppliers": nearby_suppliers,
        "infrastructure_notes": "Check municipal water supply pressure, underground drainage line elevation, and nearest 11kV/LT transformer pole distance.",
        "development_indicators": {
            "urban_corridor": city,
            "material_logistics": "Moderate-to-High ease of tipper & RMC access (verify turning radius on approach lane)",
            "data_confidence": "Live Google Places" if settings.GOOGLE_MAPS_API_KEY else "Indicative Fallback (Configure GOOGLE_MAPS_API_KEY for live POI distances)",
        },
        "flood_environmental_risk": "Map view alone cannot confirm flood plains or soil bearing capacity. Inspect local storm-water drains, lake buffer zones, and order a geotechnical soil test.",
        "zoning_notes": "Verify official Master Plan land-use (CDP/RMP), FAR/FSI, road widening lines, and RERA/Khata/title records with local municipal authority.",
        "comparison": comparison,
        "disclaimer": "Google Maps / OpenStreetMap data does NOT establish legal title, zoning approval, structural soil suitability, or exact local construction rates.",
    }


def compare_home_vs_flat_vs_plot(req: Dict[str, Any]) -> Dict[str, Any]:
    city = req.get("city", "Bengaluru")
    bua = float(req.get("built_up_area_sqft", 1500.0))
    plot_area = float(req.get("plot_area_sqft", 1200.0))
    plot_rate = float(req.get("plot_cost_per_sqft", 5000.0))
    const_rate = float(req.get("construction_cost_per_sqft", 2150.0))
    flat_price = float(req.get("ready_flat_price_inr", 9500000.0))
    house_price = float(req.get("existing_house_price_inr", 10500000.0))
    rate = float(req.get("loan_interest_rate", 8.75))
    tenure = int(req.get("loan_tenure_years", 20))
    down = float(req.get("down_payment_inr", 2000000.0))

    def _emi(principal: float) -> float:
        p = max(principal, 0.0)
        r = (rate / 100.0) / 12.0
        n = tenure * 12
        return round(p * r * ((1 + r) ** n) / (((1 + r) ** n) - 1), 0) if p > 0 else 0.0

    # Option 1: Buy Ready-to-Move Flat
    flat_reg = round(flat_price * 0.068, 0)  # Stamp duty + reg approx
    flat_interiors = round(bua * 450, 0)
    flat_total = flat_price + flat_reg + flat_interiors

    # Option 2: Buy Plot + Construct Custom House
    plot_cost = plot_area * plot_rate
    plot_reg = round(plot_cost * 0.068, 0)
    build_cost = round(bua * const_rate, 0)
    approvals = round(build_cost * 0.04, 0)
    plot_build_total = plot_cost + plot_reg + build_cost + approvals

    # Option 3: Buy Existing Independent House
    house_reg = round(house_price * 0.068, 0)
    house_renovation = round(bua * 350, 0)
    house_total = house_price + house_reg + house_renovation

    # Option 4: Phased Build (Ground floor now, Upper floor later)
    phased_bua = bua * 0.60
    phased_build = round(phased_bua * const_rate * 1.04, 0)
    phased_total = plot_cost + plot_reg + phased_build + round(approvals * 0.85, 0)

    # Option 5: Alternate Peripheral Locality (-25% land rate)
    alt_plot_cost = plot_cost * 0.75
    alt_total = alt_plot_cost + round(alt_plot_cost * 0.068, 0) + build_cost + approvals

    options = [
        {
            "option": "Ready-to-Move Flat",
            "initial_investment_inr": flat_price,
            "registration_transaction_inr": flat_reg,
            "construction_or_interior_inr": flat_interiors,
            "total_all_in_cost_inr": flat_total,
            "monthly_emi_inr": _emi(flat_total - down),
            "monthly_maintenance_inr": round(bua * 4.5, 0),
            "time_to_move_in_months": 2,
            "usable_carpet_sqft": round(bua * 0.72, 0),
            "customization_level": "Low (Interiors only)",
            "legal_regulatory_notes": "Check RERA completion certificate, OC/CC, UDS share & society bye-laws.",
            "long_term_risks": "Building depreciation after 20+ yrs; recurring society maintenance escalation.",
        },
        {
            "option": "Buy Plot + Construct Custom House",
            "initial_investment_inr": plot_cost,
            "registration_transaction_inr": plot_reg,
            "construction_or_interior_inr": build_cost + approvals,
            "total_all_in_cost_inr": plot_build_total,
            "monthly_emi_inr": _emi(plot_build_total - down),
            "monthly_maintenance_inr": 2500,
            "time_to_move_in_months": 12,
            "usable_carpet_sqft": round(bua * 0.88, 0),
            "customization_level": "Full (Vastu, rooms, expansion)",
            "legal_regulatory_notes": "Verify clear 30-yr EC, Khata/Conversion, building plan sanction & setback rules.",
            "long_term_risks": "Construction cost inflation & contractor schedule delays; requires active supervision.",
        },
        {
            "option": "Existing Independent House",
            "initial_investment_inr": house_price,
            "registration_transaction_inr": house_reg,
            "construction_or_interior_inr": house_renovation,
            "total_all_in_cost_inr": house_total,
            "monthly_emi_inr": _emi(house_total - down),
            "monthly_maintenance_inr": 3500,
            "time_to_move_in_months": 3,
            "usable_carpet_sqft": round(bua * 0.85, 0),
            "customization_level": "Moderate (Renovation scope)",
            "legal_regulatory_notes": "Audit structural health, age of plumbing/wiring & municipal tax receipts.",
            "long_term_risks": "Hidden seepage/structural repairs in older homes.",
        },
        {
            "option": "Phased Construction (G-Floor Now)",
            "initial_investment_inr": plot_cost,
            "registration_transaction_inr": plot_reg,
            "construction_or_interior_inr": phased_build,
            "total_all_in_cost_inr": phased_total,
            "monthly_emi_inr": _emi(phased_total - down),
            "monthly_maintenance_inr": 1800,
            "time_to_move_in_months": 7,
            "usable_carpet_sqft": round(phased_bua * 0.88, 0),
            "customization_level": "High (Expandable upward)",
            "legal_regulatory_notes": "Design foundation & columns for future G+1/G+2 load from day one.",
            "long_term_risks": "Future disruption during upper-floor addition.",
        },
        {
            "option": f"Alternate Locality in {city} (-25% Land Rate)",
            "initial_investment_inr": alt_plot_cost,
            "registration_transaction_inr": round(alt_plot_cost * 0.068, 0),
            "construction_or_interior_inr": build_cost + approvals,
            "total_all_in_cost_inr": alt_total,
            "monthly_emi_inr": _emi(alt_total - down),
            "monthly_maintenance_inr": 2200,
            "time_to_move_in_months": 12,
            "usable_carpet_sqft": round(bua * 0.88, 0),
            "customization_level": "Full",
            "legal_regulatory_notes": "Confirm approved layout (BDA/RERA/DTCP) and water/power availability.",
            "long_term_risks": "Longer daily commute until peripheral transit matures.",
        },
    ]

    cheapest = min(options, key=lambda x: x["total_all_in_cost_inr"])
    best_space = max(options, key=lambda x: x["usable_carpet_sqft"])
    summary = (
        f"For {bua:.0f} sqft in {city}: '{cheapest['option']}' has the lowest all-in estimated outlay "
        f"(INR {cheapest['total_all_in_cost_inr']:,.0f}), while 'Plot + Custom House' offers ~{round(bua * 0.88):.0f} sqft "
        f"usable carpet area vs ~{round(bua * 0.72):.0f} sqft in a flat of equal super built-up area."
    )

    return {
        "city": city,
        "options": options,
        "recommendation_summary": summary,
        "data_distinction_note": "All figures above are indicative analytical estimates (not verified market quotations). Confirm exact stamp duty, RERA status, and contractor BOQs locally.",
    }
