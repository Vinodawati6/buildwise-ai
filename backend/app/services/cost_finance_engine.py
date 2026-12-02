from typing import Any, Dict, List
from sqlalchemy.orm import Session

from app.data.seed_data import INDIAN_CITY_RATES
from app.models.models import MaterialPrice


def calculate_cost_estimate(db: Session, req: Dict[str, Any]) -> Dict[str, Any]:
    city = req.get("city", "Bengaluru")
    city_info = INDIAN_CITY_RATES.get(city, INDIAN_CITY_RATES["Bengaluru"])

    area = float(req["built_up_area_sqft"])
    floors = int(req.get("floors", 2))
    quality = req.get("construction_quality", "Standard")
    mat_quality = req.get("material_quality", "Standard")
    complexity = req.get("architectural_complexity", "Moderate")
    finishing = req.get("finishing_standard", "Standard")

    quality_mult = {"Economy": 0.84, "Standard": 1.0, "Premium": 1.32, "Luxury": 1.55}.get(quality, 1.0)
    mat_mult = {"Economy": 0.90, "Standard": 1.0, "Premium": 1.24}.get(mat_quality, 1.0)
    comp_mult = {"Simple": 0.94, "Moderate": 1.0, "Complex": 1.14}.get(complexity, 1.0)
    fin_mult = {"Economy": 0.88, "Standard": 1.0, "Premium": 1.28}.get(finishing, 1.0)
    floor_mult = 1.0 + max(floors - 1, 0) * 0.035

    base_rate = city_info["base_rate"]
    effective_rate = round(base_rate * quality_mult * comp_mult * floor_mult * (0.55 * mat_mult + 0.45 * fin_mult), 0)

    # Fetch DB material prices for this city (custom verified quotes take priority)
    db_prices = db.query(MaterialPrice).filter(MaterialPrice.city == city).all()
    if not db_prices:
        db_prices = db.query(MaterialPrice).filter(MaterialPrice.city == "Bengaluru").all()

    price_map: Dict[str, MaterialPrice] = {}
    for mp in db_prices:
        if mp.material_name not in price_map or mp.is_verified_quote:
            price_map[mp.material_name] = mp

    def _rate(name: str, default: float) -> float:
        row = price_map.get(name)
        return float(row.unit_price_inr) if row else default

    # Standard Civil Quantity Thumb Rules (Indian residential construction)
    cement_bags = round(area * 0.42, 0)
    steel_mt = round((area * 3.85) / 1000.0, 2)
    msand_cft = round(area * 1.85, 0)
    agg_cft = round(area * 1.35, 0)
    aac_blocks = round(area * 1.15, 0)  # AAC block equivalent or bricks * 9
    tiles_sqft = round(area * 1.12, 0)
    paint_litres = round(area * 0.18, 0)

    cement_cost = round(cement_bags * _rate("OPC/PPC Cement (50 kg bag)", 400.0) * mat_mult, 0)
    steel_cost = round(steel_mt * _rate("TMT Steel Fe550D", 65000.0) * mat_mult, 0)
    sand_cost = round(msand_cft * _rate("Manufactured Sand (M-Sand)", 60.0), 0)
    agg_cost = round(agg_cft * _rate("20mm Crushed Aggregate", 50.0), 0)
    bricks_cost = round(aac_blocks * _rate("AAC Blocks (600x200x150mm)", 62.0) * 1.15, 0)
    tiles_cost = round(tiles_sqft * _rate("Vitrified Flooring Tiles (2x2 ft)", 68.0) * fin_mult * 1.35, 0)
    paint_cost = round(paint_litres * _rate("Exterior Emulsion Paint", 340.0) * fin_mult * 1.45, 0)

    total_construction_base = round(area * effective_rate, 0)
    land_cost = float(req.get("land_cost_inr", 0.0)) if req.get("include_land_cost") else 0.0

    # Complete 20-head breakdown A through T (aligned cleanly to total construction cost)
    site_prep = round(total_construction_base * 0.015, 0)
    excavation_found = round(total_construction_base * 0.095, 0)
    structural_misc = round(max(total_construction_base * 0.14, agg_cost + total_construction_base * 0.06), 0)
    electrical = round(total_construction_base * 0.065 * fin_mult, 0)
    plumbing = round(total_construction_base * 0.06 * fin_mult, 0)
    doors_windows = round(total_construction_base * 0.065 * fin_mult, 0)
    kitchen_install = round(total_construction_base * 0.055 * fin_mult, 0)
    bathrooms = round(total_construction_base * 0.045 * fin_mult, 0)
    interiors = round(total_construction_base * 0.075 * fin_mult, 0)
    labour = round(total_construction_base * 0.25 * city_info["labour_mult"] / max(city_info["material_mult"], 0.9), 0)
    architect_fees = round(total_construction_base * 0.04, 0)
    approvals = round(total_construction_base * 0.03, 0)

    subtotal_b_to_s = (
        site_prep + excavation_found + structural_misc + cement_cost + steel_cost + sand_cost + bricks_cost
        + electrical + plumbing + tiles_cost + doors_windows + paint_cost + kitchen_install
        + bathrooms + interiors + labour + architect_fees + approvals
    )
    contingency = round(subtotal_b_to_s * 0.08, 0)
    total_construction = round(subtotal_b_to_s + contingency, 0)
    effective_final_rate = round(total_construction / max(area, 1), 0)

    line_items = [
        {"code": "A", "head": "Land Purchase (if applicable)", "amount_inr": land_cost, "category": "Land"},
        {"code": "B", "head": "Site Preparation & Clearing", "amount_inr": site_prep, "category": "Substructure"},
        {"code": "C", "head": "Excavation & Foundation", "amount_inr": excavation_found, "category": "Substructure"},
        {"code": "D", "head": "Structural Construction & Aggregate", "amount_inr": structural_misc, "category": "Structure"},
        {"code": "E", "head": "Cement (OPC/PPC)", "amount_inr": cement_cost, "category": "Core Material"},
        {"code": "F", "head": "TMT Steel Reinforcement", "amount_inr": steel_cost, "category": "Core Material"},
        {"code": "G", "head": "Sand (M-Sand / Plaster Sand)", "amount_inr": sand_cost, "category": "Core Material"},
        {"code": "H", "head": "Bricks / AAC Blocks", "amount_inr": bricks_cost, "category": "Masonry"},
        {"code": "I", "head": "Electrical Work & Wiring", "amount_inr": electrical, "category": "MEP"},
        {"code": "J", "head": "Plumbing & Sanitary Rough-in", "amount_inr": plumbing, "category": "MEP"},
        {"code": "K", "head": "Flooring & Wall Tiles", "amount_inr": tiles_cost, "category": "Finishes"},
        {"code": "L", "head": "Doors, Windows & Grills", "amount_inr": doors_windows, "category": "Finishes"},
        {"code": "M", "head": "Painting & Putty", "amount_inr": paint_cost, "category": "Finishes"},
        {"code": "N", "head": "Kitchen Installation", "amount_inr": kitchen_install, "category": "Interiors"},
        {"code": "O", "head": "Bathrooms & Sanitary Fixtures", "amount_inr": bathrooms, "category": "Interiors"},
        {"code": "P", "head": "Interior Woodwork & Finishes", "amount_inr": interiors, "category": "Interiors"},
        {"code": "Q", "head": "Skilled & Unskilled Labour", "amount_inr": labour, "category": "Labour"},
        {"code": "R", "head": "Architect & Structural Engineering Fees", "amount_inr": architect_fees, "category": "Professional Fees"},
        {"code": "S", "head": "Statutory Permissions & Approvals", "amount_inr": approvals, "category": "Approvals"},
        {"code": "T", "head": "Contingency Reserve (8%)", "amount_inr": contingency, "category": "Reserve"},
    ]

    material_quantities = [
        {"material_name": "OPC/PPC Cement (50 kg bag)", "quantity": cement_bags, "unit": "bags", "unit_rate_inr": _rate("OPC/PPC Cement (50 kg bag)", 400.0), "total_cost_inr": cement_cost, "notes": "~0.42 bags/sqft thumb rule"},
        {"material_name": "TMT Steel Fe550D", "quantity": steel_mt, "unit": "MT", "unit_rate_inr": _rate("TMT Steel Fe550D", 65000.0), "total_cost_inr": steel_cost, "notes": "~3.85 kg/sqft for G+1 RCC"},
        {"material_name": "Manufactured Sand (M-Sand)", "quantity": msand_cft, "unit": "cft", "unit_rate_inr": _rate("Manufactured Sand (M-Sand)", 60.0), "total_cost_inr": sand_cost, "notes": "Concrete + masonry + plastering"},
        {"material_name": "20mm Crushed Aggregate", "quantity": agg_cft, "unit": "cft", "unit_rate_inr": _rate("20mm Crushed Aggregate", 50.0), "total_cost_inr": agg_cost, "notes": "PCC + RCC structural mix"},
        {"material_name": "AAC Blocks / Clay Bricks", "quantity": aac_blocks, "unit": "blocks", "unit_rate_inr": _rate("AAC Blocks (600x200x150mm)", 62.0), "total_cost_inr": bricks_cost, "notes": "600x200x150mm block equivalent"},
        {"material_name": "Vitrified Flooring Tiles", "quantity": tiles_sqft, "unit": "sqft", "unit_rate_inr": _rate("Vitrified Flooring Tiles (2x2 ft)", 68.0), "total_cost_inr": tiles_cost, "notes": "Includes 12% cutting wastage"},
        {"material_name": "Interior & Exterior Paint", "quantity": paint_litres, "unit": "litres", "unit_rate_inr": _rate("Exterior Emulsion Paint", 340.0), "total_cost_inr": paint_cost, "notes": "2 coats primer + 2 coats emulsion"},
    ]

    stage_expenses = [
        {"stage": "1. Pre-Construction & Approvals", "pct": 7, "amount_inr": round(total_construction * 0.07, 0)},
        {"stage": "2. Excavation, Foundation & Plinth", "pct": 18, "amount_inr": round(total_construction * 0.18, 0)},
        {"stage": "3. RCC Superstructure & Roof", "pct": 27, "amount_inr": round(total_construction * 0.27, 0)},
        {"stage": "4. Masonry, Plumbing & Electrical", "pct": 18, "amount_inr": round(total_construction * 0.18, 0)},
        {"stage": "5. Plastering, Flooring & Painting", "pct": 15, "amount_inr": round(total_construction * 0.15, 0)},
        {"stage": "6. Kitchen, Interiors & Handover", "pct": 15, "amount_inr": round(total_construction * 0.15, 0)},
    ]

    min_budget = round(total_construction * 0.84, 0)
    std_budget = total_construction
    prem_budget = round(total_construction * 1.28, 0)

    has_verified = any(mp.is_verified_quote for mp in db_prices)
    source_note = (
        f"Indicative estimate based on {city} ({city_info['state']} PWD / Market Benchmark, ref date 2026-12-01)"
        + (" merged with user-verified supplier quotations." if has_verified else ". No live supplier API feed connected — obtain 3 local contractor BOQs before tender.")
    )

    return {
        "city": city,
        "district": req.get("district") or city_info["district"],
        "locality": req.get("locality", "Standard Residential Zone"),
        "plot_size_sqft": float(req["plot_size_sqft"]),
        "built_up_area_sqft": area,
        "floors": floors,
        "construction_quality": quality,
        "material_quality": mat_quality,
        "architectural_complexity": complexity,
        "finishing_standard": finishing,
        "cost_per_sqft": effective_final_rate,
        "total_construction_cost": total_construction,
        "total_with_land": round(total_construction + land_cost, 0),
        "minimum_budget": min_budget,
        "standard_budget": std_budget,
        "premium_budget": prem_budget,
        "contingency_reserve": contingency,
        "line_items": line_items,
        "material_quantities": material_quantities,
        "stage_expenses": stage_expenses,
        "scenarios": {
            "low": {"label": "Economy / Value-Engineered", "cost_per_sqft": round(effective_final_rate * 0.84, 0), "total_inr": min_budget},
            "medium": {"label": "Standard Specification", "cost_per_sqft": effective_final_rate, "total_inr": std_budget},
            "high": {"label": "Premium / Architectural Finish", "cost_per_sqft": round(effective_final_rate * 1.28, 0), "total_inr": prem_budget},
        },
        "data_source_note": source_note,
        "price_reference_date": "2026-12-01",
    }


def _calc_emi(principal: float, annual_rate_pct: float, years: int) -> float:
    if principal <= 0 or years <= 0:
        return 0.0
    r = (annual_rate_pct / 100.0) / 12.0
    n = years * 12
    if r == 0:
        return round(principal / n, 0)
    emi = principal * r * ((1 + r) ** n) / (((1 + r) ** n) - 1)
    return round(emi, 0)


def analyze_financial_plan(req: Dict[str, Any]) -> Dict[str, Any]:
    total_savings = float(req["total_savings"])
    cash = float(req["current_available_cash"])
    income = float(req["monthly_income"])
    expenses = float(req["monthly_expenses"])
    existing_emi = float(req.get("existing_loans_emi", 0.0))
    land_cost = float(req.get("expected_land_cost", 0.0))
    const_budget = float(req["construction_budget"])
    future_monthly_sav = float(req.get("expected_future_monthly_savings", 25000.0))
    months = int(req.get("months_until_completion", 12))
    rate = float(req.get("loan_interest_rate", 8.75))
    tenure = int(req.get("loan_tenure_years", 20))

    total_project_cost = round(land_cost + const_budget, 0)
    emergency_reserve = round(max(expenses * 6, const_budget * 0.08), 0)
    projected_savings_during_build = round(future_monthly_sav * months, 0)
    usable_own_funds = round(max(total_savings + cash * 0.5 - emergency_reserve, 0) + projected_savings_during_build, 0)

    raw_gap = max(total_project_cost - usable_own_funds, 0.0)
    loan_req = float(req["loan_amount"]) if req.get("loan_amount") is not None else raw_gap
    emi = _calc_emi(loan_req, rate, tenure)

    surplus = max(income - expenses - existing_emi, 0.0)
    foir = ((existing_emi + emi) / income * 100.0) if income > 0 else 100.0
    monthly_savings_target = round(raw_gap / max(months, 1), 0) if loan_req == 0 else round(max(future_monthly_sav, surplus * 0.6), 0)

    # Affordability Score (0 - 100)
    coverage_ratio = min(usable_own_funds / max(total_project_cost, 1), 1.0)
    foir_score = max(0.0, 50.0 - max(foir - 35.0, 0.0) * 1.4)
    score = round(min(max(coverage_ratio * 50.0 + foir_score, 10.0), 98.0), 1)

    if score >= 75 and foir <= 45:
        risk = "Low Risk (Healthy Buffer)"
    elif score >= 50 and foir <= 55:
        risk = "Moderate Risk (Manageable EMI)"
    else:
        risk = "High Risk (Stretch Budget / Tight Cashflow)"

    plans = [
        {
            "name": "Budget-Friendly Plan",
            "target_cost_inr": round(total_project_cost * 0.85, 0),
            "loan_needed_inr": round(max(total_project_cost * 0.85 - usable_own_funds, 0), 0),
            "estimated_emi_inr": _calc_emi(max(total_project_cost * 0.85 - usable_own_funds, 0), rate, tenure),
            "highlights": "Optimize built-up area by 12%, standard vitrified flooring, defer non-essential false ceiling & luxury woodwork.",
        },
        {
            "name": "Balanced Plan",
            "target_cost_inr": total_project_cost,
            "loan_needed_inr": round(loan_req, 0),
            "estimated_emi_inr": emi,
            "highlights": "Full planned scope with 8% contingency reserve, standard branded MEP & modular kitchen.",
        },
        {
            "name": "Premium Plan",
            "target_cost_inr": round(total_project_cost * 1.25, 0),
            "loan_needed_inr": round(max(total_project_cost * 1.25 - usable_own_funds, 0), 0),
            "estimated_emi_inr": _calc_emi(max(total_project_cost * 1.25 - usable_own_funds, 0), rate, tenure),
            "highlights": "Upgraded Italian marble/engineered wood, home automation, solar net-metering & turnkey designer interiors.",
        },
    ]

    loan_comparison = []
    for yr in [10, 15, 20, 25]:
        yr_emi = _calc_emi(loan_req, rate, yr)
        total_paid = yr_emi * yr * 12
        loan_comparison.append(
            {
                "tenure_years": yr,
                "monthly_emi_inr": yr_emi,
                "total_interest_inr": round(max(total_paid - loan_req, 0), 0),
                "total_repayment_inr": round(total_paid, 0),
            }
        )

    shortfall_recs: List[str] = []
    if raw_gap > 0 or foir > 45:
        shortfall_recs = [
            f"Reduce built-up area by 10-15% to save approximately INR {round(const_budget * 0.12):,} immediately.",
            "Build in 2 phases: complete Ground Floor livable unit first, construct First Floor after 24 months of savings.",
            "Substitute Italian stone/teak with vitrified tiles and engineered WPC frames to save 8-10% on finishes.",
            "Defer modular wardrobe/false-ceiling upgrades until post-handover cashflow stabilizes.",
            f"Delay construction start by 6 months to accumulate ~INR {round(surplus * 6):,} extra equity and reduce loan EMI.",
            "Compare emerging peripheral localities with 20-30% lower plot cost per sqft.",
        ]
    else:
        shortfall_recs = [
            "Your available liquidity covers the estimated build comfortably. Keep at least 6 months of household expenses untouched as an emergency reserve.",
            "Lock cement and steel rates via staggered supplier rate contracts ahead of foundation and slab stages.",
        ]

    return {
        "total_project_cost": total_project_cost,
        "available_resources": usable_own_funds,
        "funding_gap": round(raw_gap, 0),
        "recommended_emergency_reserve": emergency_reserve,
        "monthly_savings_target": monthly_savings_target,
        "estimated_loan_required": round(loan_req, 0),
        "monthly_emi": emi,
        "foir_pct": round(foir, 1),
        "affordability_score": score,
        "risk_assessment": risk,
        "plans": plans,
        "loan_comparison": loan_comparison,
        "shortfall_recommendations": shortfall_recs,
        "disclaimer": "Financial projections are planning estimates only. BuildWise AI does not guarantee home loan approval, interest rates, or property appreciation.",
    }
