from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.routes.projects import get_owned_project
from app.core.database import get_db
from app.core.security import get_current_user
from app.data.seed_data import INDIAN_CITY_RATES
from app.models.models import CostEstimate, FinancialPlan, LocationData, MaterialPrice, MaterialQuantity, User
from app.schemas.schemas import (
    CostEstimateRequest,
    CustomMaterialPriceIn,
    FinancialPlanRequest,
    LocationAnalyzeRequest,
)
from app.services.cost_finance_engine import analyze_financial_plan, calculate_cost_estimate
from app.services.location_property_engine import analyze_location_intelligence

router = APIRouter(tags=["Location, Cost & Finance"])


@router.post("/location/analyze")
async def analyze_location(
    payload: LocationAnalyzeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(db, payload.project_id, current_user)
    report = await analyze_location_intelligence(payload.model_dump())

    loc = project.location_data
    if not loc:
        loc = LocationData(project_id=project.id)
        db.add(loc)
    loc.latitude = report["latitude"]
    loc.longitude = report["longitude"]
    loc.formatted_address = report["formatted_address"]
    loc.data_source = report["data_source"]
    loc.accessibility_score = report["accessibility_score"]
    loc.road_connectivity = report["road_connectivity"]
    loc.nearby_facilities = report["nearby_facilities"]
    loc.nearby_suppliers = report["nearby_suppliers"]
    loc.infrastructure_notes = report["infrastructure_notes"]
    loc.development_indicators = report["development_indicators"]
    loc.flood_environmental_risk = report["flood_environmental_risk"]
    loc.zoning_notes = report["zoning_notes"]

    db.commit()
    return {"project_id": project.id, **report}


@router.get("/cost/cities")
def list_cities():
    return [
        {"city": k, "state": v["state"], "district": v["district"], "base_rate_sqft": v["base_rate"], "lat": v["lat"], "lon": v["lon"]}
        for k, v in INDIAN_CITY_RATES.items()
    ]


@router.get("/cost/materials")
def list_material_prices(city: str = "Bengaluru", db: Session = Depends(get_db)):
    rows = db.query(MaterialPrice).filter(MaterialPrice.city == city).all()
    if not rows:
        rows = db.query(MaterialPrice).filter(MaterialPrice.city == "Bengaluru").all()
    return [
        {
            "id": r.id,
            "city": r.city,
            "material_name": r.material_name,
            "unit": r.unit,
            "unit_price_inr": r.unit_price_inr,
            "quality_tier": r.quality_tier,
            "source_type": r.source_type,
            "reference_date": r.reference_date,
            "is_verified_quote": r.is_verified_quote,
        }
        for r in rows
    ]


@router.post("/cost/materials/custom")
def upsert_custom_material_price(
    payload: CustomMaterialPriceIn,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing = (
        db.query(MaterialPrice)
        .filter(
            MaterialPrice.city == payload.city,
            MaterialPrice.material_name == payload.material_name,
            MaterialPrice.is_verified_quote == True,
        )
        .first()
    )
    if existing:
        existing.unit_price_inr = payload.unit_price_inr
        existing.source_type = payload.source_type
    else:
        existing = MaterialPrice(
            city=payload.city,
            material_name=payload.material_name,
            unit=payload.unit,
            unit_price_inr=payload.unit_price_inr,
            quality_tier=payload.quality_tier,
            source_type=payload.source_type,
            is_verified_quote=True,
        )
        db.add(existing)
    db.commit()
    db.refresh(existing)
    return {"saved": True, "id": existing.id, "material_name": existing.material_name, "unit_price_inr": existing.unit_price_inr}


@router.post("/cost/estimate")
def run_cost_estimate(
    payload: CostEstimateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(db, payload.project_id, current_user)
    res = calculate_cost_estimate(db, payload.model_dump())

    ce = CostEstimate(
        project_id=project.id,
        city=res["city"],
        district=res["district"],
        locality=res["locality"],
        plot_size_sqft=res["plot_size_sqft"],
        built_up_area_sqft=res["built_up_area_sqft"],
        floors=res["floors"],
        construction_quality=res["construction_quality"],
        material_quality=res["material_quality"],
        architectural_complexity=res["architectural_complexity"],
        finishing_standard=res["finishing_standard"],
        cost_per_sqft=res["cost_per_sqft"],
        total_construction_cost=res["total_construction_cost"],
        total_with_land=res["total_with_land"],
        minimum_budget=res["minimum_budget"],
        standard_budget=res["standard_budget"],
        premium_budget=res["premium_budget"],
        contingency_reserve=res["contingency_reserve"],
        line_items=res["line_items"],
        stage_expenses=res["stage_expenses"],
        scenarios=res["scenarios"],
        data_source_note=res["data_source_note"],
        price_reference_date=res["price_reference_date"],
    )
    db.add(ce)
    db.flush()

    for mq in res["material_quantities"]:
        db.add(MaterialQuantity(cost_estimate_id=ce.id, **mq))

    db.commit()
    db.refresh(ce)
    return {"id": ce.id, "project_id": project.id, **res}


@router.get("/cost/project/{project_id}")
def get_cost_history(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(db, project_id, current_user)
    rows = db.query(CostEstimate).filter(CostEstimate.project_id == project.id).order_by(CostEstimate.created_at.desc()).all()
    return [
        {
            "id": r.id,
            "city": r.city,
            "built_up_area_sqft": r.built_up_area_sqft,
            "construction_quality": r.construction_quality,
            "cost_per_sqft": r.cost_per_sqft,
            "total_construction_cost": r.total_construction_cost,
            "total_with_land": r.total_with_land,
            "minimum_budget": r.minimum_budget,
            "standard_budget": r.standard_budget,
            "premium_budget": r.premium_budget,
            "contingency_reserve": r.contingency_reserve,
            "line_items": r.line_items,
            "stage_expenses": r.stage_expenses,
            "scenarios": r.scenarios,
            "data_source_note": r.data_source_note,
            "price_reference_date": r.price_reference_date,
            "material_quantities": [
                {
                    "material_name": m.material_name,
                    "quantity": m.quantity,
                    "unit": m.unit,
                    "unit_rate_inr": m.unit_rate_inr,
                    "total_cost_inr": m.total_cost_inr,
                    "notes": m.notes,
                }
                for m in r.material_quantities
            ],
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


@router.post("/finance/analyze")
def run_financial_analysis(
    payload: FinancialPlanRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(db, payload.project_id, current_user)
    res = analyze_financial_plan(payload.model_dump())

    fp = FinancialPlan(
        project_id=project.id,
        inputs=payload.model_dump(),
        total_project_cost=res["total_project_cost"],
        available_resources=res["available_resources"],
        funding_gap=res["funding_gap"],
        recommended_emergency_reserve=res["recommended_emergency_reserve"],
        monthly_savings_target=res["monthly_savings_target"],
        estimated_loan_required=res["estimated_loan_required"],
        monthly_emi=res["monthly_emi"],
        affordability_score=res["affordability_score"],
        risk_assessment=res["risk_assessment"],
        plans=res["plans"],
        loan_comparison=res["loan_comparison"],
        shortfall_recommendations=res["shortfall_recommendations"],
    )
    db.add(fp)
    db.commit()
    db.refresh(fp)
    return {"id": fp.id, "project_id": project.id, **res}


@router.get("/finance/project/{project_id}")
def get_finance_history(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(db, project_id, current_user)
    rows = db.query(FinancialPlan).filter(FinancialPlan.project_id == project.id).order_by(FinancialPlan.created_at.desc()).all()
    return [
        {
            "id": r.id,
            "inputs": r.inputs,
            "total_project_cost": r.total_project_cost,
            "available_resources": r.available_resources,
            "funding_gap": r.funding_gap,
            "recommended_emergency_reserve": r.recommended_emergency_reserve,
            "monthly_savings_target": r.monthly_savings_target,
            "estimated_loan_required": r.estimated_loan_required,
            "monthly_emi": r.monthly_emi,
            "affordability_score": r.affordability_score,
            "risk_assessment": r.risk_assessment,
            "plans": r.plans,
            "loan_comparison": r.loan_comparison,
            "shortfall_recommendations": r.shortfall_recommendations,
            "disclaimer": r.disclaimer,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]
