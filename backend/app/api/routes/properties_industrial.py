from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.routes.projects import get_owned_project
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import IndustrialPlan, PropertyComparison, PropertyListing, User
from app.schemas.schemas import HomeVsFlatCompareRequest, IndustrialPlanRequest, PropertyCompareRequest
from app.services.industrial_engine import generate_industrial_plan
from app.services.location_property_engine import compare_home_vs_flat_vs_plot

router = APIRouter(tags=["Properties & Industrial Planner"])


@router.get("/properties/listings")
def search_properties(
    city: Optional[str] = None,
    property_type: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    min_bedrooms: Optional[int] = None,
    min_area: Optional[float] = None,
    ready_to_move: Optional[bool] = None,
    max_workplace_km: Optional[float] = None,
    db: Session = Depends(get_db),
):
    q = db.query(PropertyListing)
    if city:
        q = q.filter(PropertyListing.city.ilike(f"%{city}%"))
    if property_type and property_type != "All":
        q = q.filter(PropertyListing.property_type == property_type)
    if min_price is not None:
        q = q.filter(PropertyListing.price_inr >= min_price)
    if max_price is not None:
        q = q.filter(PropertyListing.price_inr <= max_price)
    if min_bedrooms is not None and min_bedrooms > 0:
        q = q.filter(PropertyListing.bedrooms >= min_bedrooms)
    if min_area is not None:
        q = q.filter(PropertyListing.area_sqft >= min_area)
    if ready_to_move is not None:
        q = q.filter(PropertyListing.ready_to_move == ready_to_move)
    if max_workplace_km is not None:
        q = q.filter(PropertyListing.distance_workplace_km <= max_workplace_km)

    rows = q.all()
    return [
        {
            "id": r.id,
            "title": r.title,
            "property_type": r.property_type,
            "city": r.city,
            "locality": r.locality,
            "price_inr": r.price_inr,
            "price_per_sqft": r.price_per_sqft,
            "area_sqft": r.area_sqft,
            "bedrooms": r.bedrooms,
            "bathrooms": r.bathrooms,
            "ready_to_move": r.ready_to_move,
            "latitude": r.latitude,
            "longitude": r.longitude,
            "distance_school_km": r.distance_school_km,
            "distance_hospital_km": r.distance_hospital_km,
            "distance_workplace_km": r.distance_workplace_km,
            "builder_name": r.builder_name,
            "rera_id": r.rera_id,
            "listing_source": r.listing_source,
            "listing_date": r.listing_date,
            "amenities": r.amenities,
            "estimated_additional_cost_inr": r.estimated_additional_cost_inr,
            "is_sample_data": r.is_sample_data,
        }
        for r in rows
    ]


@router.post("/properties/compare")
def compare_properties(
    payload: PropertyCompareRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(db, payload.project_id, current_user)
    if len(payload.property_ids) < 2:
        raise HTTPException(status_code=400, detail="Select at least 2 properties to compare.")

    props = db.query(PropertyListing).filter(PropertyListing.id.in_(payload.property_ids)).all()
    if len(props) < 2:
        raise HTTPException(status_code=404, detail="Selected properties not found.")

    budget = project.available_budget or 10000000.0
    rows = []
    for p in props:
        all_in = p.price_inr + p.estimated_additional_cost_inr
        affordability = "Within Budget" if all_in <= budget else f"Over Budget by INR {all_in - budget:,.0f}"
        rows.append(
            {
                "id": p.id,
                "title": p.title,
                "property_type": p.property_type,
                "location": f"{p.locality}, {p.city}",
                "total_cost_inr": p.price_inr,
                "estimated_additional_expenses_inr": p.estimated_additional_cost_inr,
                "all_in_cost_inr": all_in,
                "price_per_sqft": p.price_per_sqft,
                "area_sqft": p.area_sqft,
                "status": "Ready to Move" if p.ready_to_move else "Under Construction",
                "accessibility": f"School {p.distance_school_km}km | Hospital {p.distance_hospital_km}km | Work {p.distance_workplace_km}km",
                "amenities_count": len(p.amenities or []),
                "amenities": p.amenities,
                "rera_id": p.rera_id,
                "budget_affordability": affordability,
            }
        )

    best_value = min(rows, key=lambda x: x["price_per_sqft"])
    summary = f"Lowest cost per sqft among selected options: '{best_value['title']}' at INR {best_value['price_per_sqft']:,.0f}/sqft (Demo sample dataset)."

    comp = PropertyComparison(
        project_id=project.id,
        comparison_mode="listing_vs_listing",
        property_ids=payload.property_ids,
        comparison_matrix={"items": rows},
        recommendation_summary=summary,
    )
    db.add(comp)
    db.commit()
    return {"id": comp.id, "items": rows, "recommendation_summary": summary, "is_sample_data": True}


@router.post("/properties/home-vs-flat")
def run_home_vs_flat_comparison(
    payload: HomeVsFlatCompareRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(db, payload.project_id, current_user)
    res = compare_home_vs_flat_vs_plot(payload.model_dump())
    comp = PropertyComparison(
        project_id=project.id,
        comparison_mode="home_vs_flat_vs_plot",
        property_ids=[],
        comparison_matrix=res,
        recommendation_summary=res["recommendation_summary"],
    )
    db.add(comp)
    db.commit()
    return res


@router.post("/industrial/plan")
def create_industrial_plan(
    payload: IndustrialPlanRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(db, payload.project_id, current_user)
    res = generate_industrial_plan(payload.model_dump())

    ip = IndustrialPlan(
        project_id=project.id,
        facility_type=res["facility_type"],
        industry_type=res["industry_type"],
        inputs=payload.model_dump(),
        zones=res["zones"],
        space_utilization=res["space_utilization"],
        machinery_layout=res["machinery_layout"],
        utility_checklist=res["utility_checklist"],
        estimated_cost_inr=res["estimated_cost_inr"],
        preliminary_schedule=res["preliminary_schedule"],
        engineering_review_flags=res["engineering_review_flags"],
        svg_layout=res["svg_layout"],
    )
    db.add(ip)
    db.commit()
    db.refresh(ip)
    return {"id": ip.id, "project_id": project.id, **res}


@router.get("/industrial/project/{project_id}")
def list_industrial_plans(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(db, project_id, current_user)
    rows = db.query(IndustrialPlan).filter(IndustrialPlan.project_id == project.id).order_by(IndustrialPlan.created_at.desc()).all()
    return [
        {
            "id": r.id,
            "facility_type": r.facility_type,
            "industry_type": r.industry_type,
            "inputs": r.inputs,
            "zones": r.zones,
            "space_utilization": r.space_utilization,
            "machinery_layout": r.machinery_layout,
            "utility_checklist": r.utility_checklist,
            "estimated_cost_inr": r.estimated_cost_inr,
            "preliminary_schedule": r.preliminary_schedule,
            "engineering_review_flags": r.engineering_review_flags,
            "svg_layout": r.svg_layout,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]
