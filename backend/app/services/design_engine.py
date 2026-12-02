import math
from typing import Any, Dict, List
import httpx

from app.core.config import get_settings

settings = get_settings()


def _room_rect_svg(room: Dict[str, Any], scale: float, ox: float, oy: float) -> str:
    x = ox + room["x_ft"] * scale
    y = oy + room["y_ft"] * scale
    w = room["width_ft"] * scale
    h = room["length_ft"] * scale

    fill_map = {
        "living": "#e0f2fe",
        "dining": "#dbeafe",
        "kitchen": "#fef3c7",
        "bedroom": "#ede9fe",
        "master_bedroom": "#e0e7ff",
        "bathroom": "#cffafe",
        "pooja": "#ffedd5",
        "parking": "#f1f5f9",
        "garden": "#dcfce7",
        "balcony": "#d1fae5",
        "staircase": "#e2e8f0",
        "utility": "#f3f4f6",
    }
    fill = fill_map.get(room["room_type"], "#f8fafc")
    cx = x + w / 2
    cy = y + h / 2
    dims = f"{room['width_ft']:.1f}' x {room['length_ft']:.1f}'"
    return (
        f'<g>'
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
        f'fill="{fill}" stroke="#0f172a" stroke-width="2" rx="2"/>'
        f'<text x="{cx:.1f}" y="{cy - 5:.1f}" text-anchor="middle" font-family="Inter, Arial, sans-serif" '
        f'font-size="10" font-weight="600" fill="#0f172a">{room["name"]}</text>'
        f'<text x="{cx:.1f}" y="{cy + 9:.1f}" text-anchor="middle" font-family="Inter, Arial, sans-serif" '
        f'font-size="8.5" fill="#475569">{dims} ({room["area_sqft"]:.0f} sqft)</text>'
        f'</g>'
    )


def _build_floor_svg(
    plot_w: float,
    plot_l: float,
    setbacks: Dict[str, float],
    rooms: List[Dict[str, Any]],
    floor_label: str,
    orientation: str,
) -> str:
    svg_w = 560
    svg_h = 480
    pad = 48
    scale = min((svg_w - 2 * pad) / max(plot_w, 1), (svg_h - 2 * pad) / max(plot_l, 1))
    ox = (svg_w - plot_w * scale) / 2
    oy = (svg_h - plot_l * scale) / 2
    pw = plot_w * scale
    pl = plot_l * scale

    bx = ox + setbacks["left"] * scale
    by = oy + setbacks["rear"] * scale
    bw = max(plot_w - setbacks["left"] - setbacks["right"], 8) * scale
    bl = max(plot_l - setbacks["front"] - setbacks["rear"], 8) * scale

    room_svgs = "\n".join(_room_rect_svg(r, scale, ox, oy) for r in rooms)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {svg_w} {svg_h}" width="100%" height="100%">
  <rect width="{svg_w}" height="{svg_h}" fill="#f8fafc" rx="12"/>
  <!-- Plot Boundary -->
  <rect x="{ox:.1f}" y="{oy:.1f}" width="{pw:.1f}" height="{pl:.1f}" fill="#ecfdf5" stroke="#059669" stroke-width="2" stroke-dasharray="6,4"/>
  <!-- Buildable Footprint -->
  <rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bl:.1f}" fill="#ffffff" stroke="#1e293b" stroke-width="3"/>
  {room_svgs}
  <!-- Compass & Title -->
  <text x="20" y="26" font-family="Inter, Arial, sans-serif" font-size="13" font-weight="700" fill="#0f172a">{floor_label} — Conceptual CAD Schematic</text>
  <text x="20" y="42" font-family="Inter, Arial, sans-serif" font-size="10" fill="#475569">Plot: {plot_w:.0f}' x {plot_l:.0f}' | Facing: {orientation} | Setbacks F:{setbacks['front']}' R:{setbacks['rear']}' L:{setbacks['left']}' Rt:{setbacks['right']}'</text>
  <g transform="translate({svg_w - 42}, 34)">
    <circle cx="0" cy="0" r="16" fill="#0f172a"/>
    <polygon points="0,-12 4,2 0,-1 -4,2" fill="#10b981"/>
    <text x="0" y="11" text-anchor="middle" font-size="8" font-weight="700" fill="#ffffff">N</text>
  </g>
  <text x="{svg_w / 2:.1f}" y="{svg_h - 12}" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="9" fill="#64748b">
    CONCEPTUAL SCHEMATIC ONLY — Verify dimensions, columns &amp; setbacks with a licensed Architect/Structural Engineer
  </text>
</svg>'''


def _pack_rooms_into_footprint(
    plot_w: float,
    plot_l: float,
    setbacks: Dict[str, float],
    specs: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    x0 = setbacks["left"]
    y0 = setbacks["rear"]
    usable_w = max(plot_w - setbacks["left"] - setbacks["right"], 12.0)
    usable_l = max(plot_l - setbacks["front"] - setbacks["rear"], 14.0)

    # Partition into two horizontal bands (rear/private zone and front/social zone)
    # plus optional parking strip at front-right if ground floor includes parking
    total_target = sum(s["target_area"] for s in specs) or 1.0
    scale_factor = (usable_w * usable_l) / total_target

    packed: List[Dict[str, Any]] = []
    # Split specs into rows of 2-3 rooms to produce clean orthogonal architectural rooms
    rows: List[List[Dict[str, Any]]] = []
    row_size = 2 if len(specs) <= 4 else 3
    for i in range(0, len(specs), row_size):
        rows.append(specs[i : i + row_size])

    row_weights = [sum(item["target_area"] for item in row) for row in rows]
    weight_sum = sum(row_weights) or 1.0

    cur_y = y0
    for row, r_weight in zip(rows, row_weights):
        row_h = usable_l * (r_weight / weight_sum)
        cur_x = x0
        for item in row:
            frac_w = item["target_area"] / (r_weight or 1.0)
            rw = usable_w * frac_w
            packed.append(
                {
                    "name": item["name"],
                    "room_type": item["room_type"],
                    "x_ft": round(cur_x, 2),
                    "y_ft": round(cur_y, 2),
                    "width_ft": round(rw, 2),
                    "length_ft": round(row_h, 2),
                    "area_sqft": round(rw * row_h, 1),
                    "vastu_zone": item.get("vastu_zone", "Center"),
                    "ventilation_notes": item.get("ventilation_notes", "Operable window + cross-ventilation"),
                    "furniture_items": item.get("furniture_items", []),
                }
            )
            cur_x += rw
        cur_y += row_h

    return packed


async def _try_generate_concept_image(prompt: str) -> tuple[str, str]:
    """Optionally call Gemini Imagen / OpenAI image generation if configured."""
    if settings.GEMINI_API_KEY:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.GEMINI_IMAGE_MODEL}:predict"
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(
                    url,
                    params={"key": settings.GEMINI_API_KEY},
                    json={"instances": [{"prompt": prompt}], "parameters": {"sampleCount": 1}},
                )
                if resp.status_code == 200:
                    data = resp.json()
                    preds = data.get("predictions") or []
                    if preds and preds[0].get("bytesBase64Encoded"):
                        b64 = preds[0]["bytesBase64Encoded"]
                        return f"data:image/png;base64,{b64}", "Gemini Imagen API"
        except Exception:
            pass

    if settings.OPENAI_API_KEY:
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(
                    "https://api.openai.com/v1/images/generations",
                    headers={"Authorization": f"Bearer {settings.OPENAI_API_KEY}"},
                    json={"model": "dall-e-3", "prompt": prompt, "size": "1024x1024", "n": 1},
                )
                if resp.status_code == 200:
                    data = resp.json()
                    img_url = data["data"][0].get("url", "")
                    if img_url:
                        return img_url, "OpenAI Image Generation API"
        except Exception:
            pass

    return "", "Parametric CAD Geometry + Conceptual Architectural Renderer (No external image key configured)"


def _generate_variant_design(params: Dict[str, Any], tier: str, area_mult: float, rate_per_sqft: float) -> Dict[str, Any]:
    plot_w = float(params["plot_width_ft"])
    plot_l = float(params["plot_length_ft"])
    floors = int(params["floors"])
    bedrooms = int(params["bedrooms"])
    bathrooms = int(params["bathrooms"])
    style = params["architectural_style"]
    interior_style = params["interior_style"]
    orientation = params["preferred_orientation"]

    setbacks = {
        "front": round(max(3.5, plot_l * 0.10 * (1.1 if tier == "Spacious" else 1.0)), 1),
        "rear": round(max(2.5, plot_l * 0.06), 1),
        "left": round(max(2.0, plot_w * 0.06), 1),
        "right": round(max(2.0, plot_w * 0.06), 1),
    }

    usable_per_floor = max((plot_w - setbacks["left"] - setbacks["right"]) * (plot_l - setbacks["front"] - setbacks["rear"]), 350.0)
    built_up_total = round(usable_per_floor * floors * area_mult, 1)
    est_cost = round(built_up_total * rate_per_sqft, 0)

    floor_plans_out = []
    gf_specs = [
        {"name": "Living Room", "room_type": "living", "target_area": 210, "vastu_zone": "Northeast", "ventilation_notes": "Large front picture window + cross breeze", "furniture_items": ["L-Shape Sofa", "Center Coffee Table", "Media Console"]},
        {"name": "Dining Area", "room_type": "dining", "target_area": 130, "vastu_zone": "West", "ventilation_notes": "Adjacent to skylight / side window", "furniture_items": ["6-Seater Dining Table", "Crockery Hutch"]},
        {"name": f"Kitchen ({params['kitchen_type']})", "room_type": "kitchen", "target_area": 115, "vastu_zone": "Southeast", "ventilation_notes": "Chimney duct + exhaust fan + utility door", "furniture_items": ["L-Counter Hob (East Facing)", "Sink (NE Corner)", "Tall Pantry Unit", "Refrigerator"]},
        {"name": "Pooja Alcove", "room_type": "pooja", "target_area": 36, "vastu_zone": "Northeast", "ventilation_notes": "Louvred transom + soft daylight", "furniture_items": ["Teak Mandir Unit"]},
        {"name": "Ground / Guest Bedroom", "room_type": "bedroom", "target_area": 140, "vastu_zone": "Northwest", "ventilation_notes": "2-side corner window", "furniture_items": ["Queen Bed", "Sliding Wardrobe", "Study Desk"]},
        {"name": "Common Bath + Utility", "room_type": "bathroom", "target_area": 55, "vastu_zone": "Northwest", "ventilation_notes": "2x2 ft exhaust ventilator", "furniture_items": ["Dry/Wet Partition", "Wall-Hung WC", "Vanity"]},
    ]
    if params.get("parking_slots", 1) > 0:
        gf_specs.append({"name": "Staircase + Covered Parking", "room_type": "parking", "target_area": 165, "vastu_zone": "Northwest", "ventilation_notes": "Open front porch & EV charging point", "furniture_items": ["EV 16A Point", "Shoe Rack", "Dog-Leg Stair"]})

    gf_rooms = _pack_rooms_into_footprint(plot_w, plot_l, setbacks, gf_specs)
    gf_svg = _build_floor_svg(plot_w, plot_l, setbacks, gf_rooms, f"{tier} Plan — Ground Floor", orientation)
    floor_plans_out.append(
        {
            "floor_number": 0,
            "floor_label": "Ground Floor",
            "total_area_sqft": round(sum(r["area_sqft"] for r in gf_rooms), 1),
            "setbacks_ft": setbacks,
            "circulation_pct": 14.5 if tier == "Compact" else 13.0,
            "svg_markup": gf_svg,
            "rooms": gf_rooms,
        }
    )

    remaining_beds = max(bedrooms - 1, 1)
    for f_idx in range(1, floors):
        upper_specs = []
        if f_idx == 1:
            upper_specs.append({"name": "Master Bedroom", "room_type": "master_bedroom", "target_area": 195, "vastu_zone": "Southwest", "ventilation_notes": "Cross-ventilated dual windows + balcony door", "furniture_items": ["King Bed (Head South)", "Walk-in Wardrobe", "Dresser"]})
            upper_specs.append({"name": "Master En-Suite", "room_type": "bathroom", "target_area": 55, "vastu_zone": "West", "ventilation_notes": "Exhaust + wet/dry glass shower", "furniture_items": ["Shower Cubicle", "Vanity", "WC"]})
            for b in range(remaining_beds):
                upper_specs.append({"name": f"Bedroom {b + 2}", "room_type": "bedroom", "target_area": 145, "vastu_zone": "Northwest" if b % 2 == 0 else "Southeast", "ventilation_notes": "Casement window with mosquito mesh", "furniture_items": ["Queen Bed", "Study Table", "Wardrobe"]})
            upper_specs.append({"name": "Family Lounge & Study", "room_type": "living", "target_area": 135, "vastu_zone": "Center", "ventilation_notes": "Overlooks staircase skylight", "furniture_items": ["2-Seater Sofa", "Bookshelf", "Work Desk"]})
            if params.get("balconies", 1) > 0:
                upper_specs.append({"name": "Sit-Out Balcony", "room_type": "balcony", "target_area": 75, "vastu_zone": "Northeast", "ventilation_notes": "Pergola shading + planter box", "furniture_items": ["2 Cane Chairs", "Planters"]})
        else:
            upper_specs.append({"name": f"Floor {f_idx} Multi-Purpose Hall", "room_type": "living", "target_area": 240, "vastu_zone": "Northeast", "ventilation_notes": "Open terrace sliding doors", "furniture_items": ["Lounge Seating", "Home Theater / Gym Setup"]})
            upper_specs.append({"name": "Terrace Garden & Solar Deck", "room_type": "garden", "target_area": 220, "vastu_zone": "North", "ventilation_notes": "Waterproofed pergola + solar PV mounting", "furniture_items": ["Planter Beds", "Outdoor Bench"]})

        u_rooms = _pack_rooms_into_footprint(plot_w, plot_l, setbacks, upper_specs)
        label = f"Floor {f_idx}" if f_idx > 1 else "First Floor"
        u_svg = _build_floor_svg(plot_w, plot_l, setbacks, u_rooms, f"{tier} Plan — {label}", orientation)
        floor_plans_out.append(
            {
                "floor_number": f_idx,
                "floor_label": label,
                "total_area_sqft": round(sum(r["area_sqft"] for r in u_rooms), 1),
                "setbacks_ft": setbacks,
                "circulation_pct": 12.5,
                "svg_markup": u_svg,
                "rooms": u_rooms,
            }
        )

    return {
        "title": f"{style} {tier} Residence ({bedrooms} BHK, G+{max(floors - 1, 0)})",
        "variant_tier": tier,
        "architectural_style": style,
        "interior_style": interior_style,
        "plot_width_ft": plot_w,
        "plot_length_ft": plot_l,
        "floors": floors,
        "built_up_area_sqft": built_up_total,
        "estimated_cost": est_cost,
        "concept_summary": (
            f"{tier} architectural concept tailored for a {plot_w:.0f}' x {plot_l:.0f}' {orientation}-facing plot "
            f"in {style} style with {interior_style} interiors, prioritizing {params['lighting_ventilation']}."
        ),
        "exterior_concept": {
            "facade_palette": "Warm off-white textured plaster, charcoal steel fins, natural teak cladding & low-E glazing",
            "roof_profile": "Flat insulated cool-roof slab with cantilevered rain chajjas and solar PV readiness",
            "climate_response": "Deep 2.5 ft sunshades on South/West elevations to cut summer solar heat gain",
        },
        "room_interior_concepts": [
            {"room": "Living & Dining", "theme": interior_style, "palette": "Ivory walls, walnut veneer, muted sage accents", "lighting": "3000K recessed LED + cove strip"},
            {"room": "Master Suite", "theme": f"{interior_style} Calm", "palette": "Sandstone beige, oak flooring, linen drapery", "lighting": "Warm bedside pendants + concealed curtain pelmet"},
            {"room": "Modular Kitchen", "theme": "Ergonomic Work Triangle", "palette": "Matte olive base cabinets, quartz countertop, fluted glass uppers", "lighting": "4000K task under-cabinet strips"},
        ],
        "kitchen_layout": {
            "layout_shape": params["kitchen_type"],
            "work_triangle_ft": "Stove (East) -> Sink (NE) -> Fridge (NW), total perimeter ~17.5 ft",
            "counter_height_in": 34,
            "utility_integration": "Dedicated wet-washing utility balcony with washing machine plumbing",
        },
        "bedroom_layouts": [
            {"name": "Master Bedroom", "recommended_size_ft": "12' x 15'", "bed_orientation": "Headboard South or West", "storage": "8 ft full-height wardrobe + loft"},
            {"name": "Secondary / Kids Bedroom", "recommended_size_ft": "11' x 12'", "bed_orientation": "Headboard South", "storage": "6 ft sliding wardrobe + ergonomic study corner"},
        ],
        "bathroom_designs": [
            {"zone": "Wet Shower Zone", "flooring": "Anti-skid matte R11 ceramic/porcelain tiles", "fixtures": "Concealed diverter, exhaust 150 CFM, solar hot-water mixer"},
            {"zone": "Dry Vanity Zone", "flooring": "Water-resistant vitrified tile", "fixtures": "Wall-hung WC with concealed cistern + backlit mirror"},
        ],
        "elevation_design": {
            "primary_elevation": f"{orientation} Facade with double-height stairwell glazing and vertical timber-finish louvers",
            "compound_wall": "5 ft plastered boundary wall with sliding MS laser-cut gate and pedestrian wicket",
            "material_finish": "Weather-shield exterior emulsion + natural stone plinth cladding",
        },
        "landscaping_concept": {
            "front_setback": "Permeable paver driveway + native low-water shrubs (Bougainvillea, Areca Palm)",
            "rainwater_harvesting": "Rooftop first-flush diverter feeding 6,000L underground sump & recharge pit",
            "terrace": "Heat-reflective white cool tiles + modular container herb garden" if params.get("has_garden") else "Cool-roof reflective coating",
        },
        "furniture_suggestions": [
            {"room": "Living", "items": ["3+2 Modular Sofa (30\" aisle clearance)", "Floating TV Unit", "Accent Lounge Chair"]},
            {"room": "Dining", "items": ["6-Seater Solid Wood Table (36\" pull-out clearance)", "Slim Sideboard"]},
            {"room": "Bedrooms", "items": ["Hydraulic Storage Bed", "Full-height Sliding Wardrobe", "Wall-mounted Study Desk"]},
        ],
        "floor_plans": floor_plans_out,
    }


async def generate_architectural_designs(params: Dict[str, Any]) -> List[Dict[str, Any]]:
    rate_base = 2150.0
    if params["budget_inr"] and params["plot_width_ft"] * params["plot_length_ft"] > 0:
        # Blend budget awareness into rate benchmark
        approx_area = max((params["plot_width_ft"] - 4) * (params["plot_length_ft"] - 6) * params["floors"], 800)
        implied_rate = params["budget_inr"] / approx_area
        rate_base = min(max(implied_rate, 1650.0), 3400.0)

    variants = [("Balanced", 0.92, rate_base)]
    if params.get("generate_alternatives", True):
        variants = [
            ("Compact", 0.78, rate_base * 0.90),
            ("Balanced", 0.92, rate_base),
            ("Spacious", 1.00, rate_base * 1.15),
        ]

    img_url = ""
    gen_mode = "Parametric CAD Geometry + Conceptual Architectural Renderer"
    if params.get("use_ai_image"):
        prompt = (
            f"Photorealistic architectural exterior concept of a {params['floors']}-floor "
            f"{params['architectural_style']} Indian residential building facing {params['preferred_orientation']} "
            f"on a {params['plot_width_ft']}x{params['plot_length_ft']} ft plot, warm lighting, landscaping, clean modern architecture."
        )
        img_url, gen_mode = await _try_generate_concept_image(prompt)

    results = []
    for tier, mult, rate in variants:
        d = _generate_variant_design(params, tier, mult, rate)
        d["generated_image_url"] = img_url
        d["generation_mode"] = gen_mode
        results.append(d)
    return results
