from datetime import date, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.data.seed_data import DEFAULT_25_STAGES
from app.models.models import (
    BuildingRequirement,
    ConstructionTask,
    FamilyMember,
    LandProperty,
    LocationData,
    Project,
    ProjectMilestone,
    User,
)
from app.schemas.schemas import ProjectCreate, ProjectUpdate

router = APIRouter(prefix="/projects", tags=["Projects & Onboarding"])


def get_owned_project(db: Session, project_id: int, user: User) -> Project:
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")
    if project.user_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Unauthorized access to this project.")
    return project


def _convert_land_units(width_ft: float, length_ft: float, unit: str) -> tuple[float, float, float, float, float]:
    # Accept width/length entered in ft (or convert if sqm/sqyd area scaling desired; here width/length are normalized to ft)
    if unit == "sqm":
        # Treat input width/length as metres when unit is sqm
        w_ft = width_ft * 3.28084
        l_ft = length_ft * 3.28084
    elif unit == "sqyd":
        # Treat input as yards
        w_ft = width_ft * 3.0
        l_ft = length_ft * 3.0
    else:
        w_ft = width_ft
        l_ft = length_ft

    sqft = round(w_ft * l_ft, 2)
    sqyd = round(sqft / 9.0, 2)
    sqm = round(sqft * 0.092903, 2)
    return round(w_ft, 2), round(l_ft, 2), sqft, sqyd, sqm


def serialize_project(p: Project) -> dict:
    land = p.land_property
    loc = p.location_data
    req = p.building_requirement
    tasks = sorted(p.construction_tasks, key=lambda t: t.stage_number)
    avg_prog = round(sum(t.progress_pct for t in tasks) / len(tasks), 1) if tasks else 0.0
    total_spent = round(sum(e.actual_amount_inr for e in p.expenses), 0)

    return {
        "id": p.id,
        "project_name": p.project_name,
        "owner_full_name": p.owner_full_name,
        "project_type": p.project_type,
        "status": p.status,
        "country": p.country,
        "state": p.state,
        "district": p.district,
        "city": p.city,
        "address": p.address,
        "occupant_count": p.occupant_count,
        "floors": p.floors,
        "available_budget": p.available_budget,
        "current_savings": p.current_savings,
        "monthly_income": p.monthly_income,
        "monthly_savings_capacity": p.monthly_savings_capacity,
        "existing_loans": p.existing_loans,
        "expected_start_date": p.expected_start_date.isoformat() if p.expected_start_date else None,
        "expected_completion_date": p.expected_completion_date.isoformat() if p.expected_completion_date else None,
        "architectural_style": p.architectural_style,
        "special_requirements": p.special_requirements,
        "is_industrial": p.is_industrial,
        "created_at": p.created_at.isoformat(),
        "updated_at": p.updated_at.isoformat(),
        "progress_pct": avg_prog,
        "total_spent_inr": total_spent,
        "family_members": [
            {
                "id": fm.id,
                "name": fm.name,
                "relationship_role": fm.relationship_role,
                "age": fm.age,
                "accessibility_needs": fm.accessibility_needs,
                "room_preference": fm.room_preference,
            }
            for fm in p.family_members
        ],
        "land_property": {
            "ownership_status": land.ownership_status,
            "dimension_unit": land.dimension_unit,
            "width_ft": land.width_ft,
            "length_ft": land.length_ft,
            "total_area_sqft": land.total_area_sqft,
            "total_area_sqyd": land.total_area_sqyd,
            "total_area_sqm": land.total_area_sqm,
            "road_access": land.road_access,
            "plot_orientation": land.plot_orientation,
            "corner_plot": land.corner_plot,
            "soil_type": land.soil_type,
            "estimated_land_cost": land.estimated_land_cost,
        }
        if land
        else None,
        "location_data": {
            "latitude": loc.latitude,
            "longitude": loc.longitude,
            "formatted_address": loc.formatted_address,
            "accessibility_score": loc.accessibility_score,
            "data_source": loc.data_source,
        }
        if loc
        else None,
        "building_requirement": {
            "bedrooms": req.bedrooms,
            "bathrooms": req.bathrooms,
            "kitchens": req.kitchens,
            "kitchen_type": req.kitchen_type,
            "living_layout": req.living_layout,
            "dining_layout": req.dining_layout,
            "balconies": req.balconies,
            "parking_slots": req.parking_slots,
            "has_garden": req.has_garden,
            "has_pooja_room": req.has_pooja_room,
            "has_utility": req.has_utility,
            "staircase_type": req.staircase_type,
            "lighting_ventilation": req.lighting_ventilation,
            "preferred_orientation": req.preferred_orientation,
            "interior_style": req.interior_style,
            "built_up_area_sqft": req.built_up_area_sqft,
        }
        if req
        else None,
    }


@router.get("")
def list_projects(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(Project).filter(Project.user_id == current_user.id).order_by(Project.updated_at.desc()).all()
    return [serialize_project(p) for p in rows]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    start_d = payload.expected_start_date or (date.today() + timedelta(days=14))
    end_d = payload.expected_completion_date or (start_d + timedelta(days=340))

    project = Project(
        user_id=current_user.id,
        project_name=payload.project_name.strip(),
        owner_full_name=payload.owner_full_name.strip(),
        project_type=payload.project_type,
        status=payload.status,
        country=payload.country,
        state=payload.state,
        district=payload.district,
        city=payload.city,
        address=payload.address,
        occupant_count=payload.occupant_count,
        floors=payload.floors,
        available_budget=payload.available_budget,
        current_savings=payload.current_savings,
        monthly_income=payload.monthly_income,
        monthly_savings_capacity=payload.monthly_savings_capacity,
        existing_loans=payload.existing_loans,
        expected_start_date=start_d,
        expected_completion_date=end_d,
        architectural_style=payload.architectural_style,
        special_requirements=payload.special_requirements,
        is_industrial=payload.is_industrial or payload.project_type in {"Industrial", "Warehouse"},
    )
    db.add(project)
    db.flush()

    for fm in payload.family_members:
        db.add(FamilyMember(project_id=project.id, **fm.model_dump()))

    lp = payload.land_property
    w_ft, l_ft, sqft, sqyd, sqm = _convert_land_units(lp.width_ft, lp.length_ft, lp.dimension_unit)
    db.add(
        LandProperty(
            project_id=project.id,
            ownership_status=lp.ownership_status,
            dimension_unit=lp.dimension_unit,
            width_ft=w_ft,
            length_ft=l_ft,
            total_area_sqft=sqft,
            total_area_sqyd=sqyd,
            total_area_sqm=sqm,
            road_access=lp.road_access,
            plot_orientation=lp.plot_orientation,
            corner_plot=lp.corner_plot,
            soil_type=lp.soil_type,
            estimated_land_cost=lp.estimated_land_cost,
        )
    )

    db.add(
        LocationData(
            project_id=project.id,
            latitude=payload.latitude,
            longitude=payload.longitude,
            formatted_address=payload.address or f"{payload.city}, {payload.state}, {payload.country}",
            accessibility_score=78.0,
        )
    )

    br = payload.building_requirement
    bua = br.built_up_area_sqft or round(sqft * 0.72 * payload.floors, 0)
    db.add(
        BuildingRequirement(
            project_id=project.id,
            bedrooms=br.bedrooms,
            bathrooms=br.bathrooms,
            kitchens=br.kitchens,
            kitchen_type=br.kitchen_type,
            living_layout=br.living_layout,
            dining_layout=br.dining_layout,
            balconies=br.balconies,
            parking_slots=br.parking_slots,
            has_garden=br.has_garden,
            has_pooja_room=br.has_pooja_room,
            has_utility=br.has_utility,
            staircase_type=br.staircase_type,
            lighting_ventilation=br.lighting_ventilation,
            preferred_orientation=br.preferred_orientation,
            interior_style=br.interior_style,
            built_up_area_sqft=bua,
        )
    )

    # Auto-provision 25-stage construction schedule
    cursor = start_d
    budget_base = max(payload.available_budget, 1500000.0)
    for idx, title, group, days, dep, share in DEFAULT_25_STAGES:
        e_date = cursor + timedelta(days=days)
        db.add(
            ConstructionTask(
                project_id=project.id,
                stage_number=idx,
                title=title,
                phase_group=group,
                assigned_to="Turnkey Contractor" if idx >= 10 else "Architect / Consultant",
                start_date=cursor,
                end_date=e_date,
                duration_days=days,
                depends_on_stage=dep,
                budget_allocated_inr=round(budget_base * share, 0),
                progress_pct=0,
                status="pending",
            )
        )
        cursor = e_date

    db.add_all([
        ProjectMilestone(project_id=project.id, title="Design & Municipal Approvals", target_date=start_d + timedelta(days=80), completion_pct_required=20, payment_tranche_inr=round(budget_base * 0.10, 0)),
        ProjectMilestone(project_id=project.id, title="Foundation & Plinth Complete", target_date=start_d + timedelta(days=130), completion_pct_required=35, payment_tranche_inr=round(budget_base * 0.20, 0)),
        ProjectMilestone(project_id=project.id, title="RCC Superstructure & Roofing", target_date=start_d + timedelta(days=190), completion_pct_required=60, payment_tranche_inr=round(budget_base * 0.35, 0)),
        ProjectMilestone(project_id=project.id, title="Interiors & Handover", target_date=cursor, completion_pct_required=100, payment_tranche_inr=round(budget_base * 0.35, 0)),
    ])

    db.commit()
    db.refresh(project)
    return serialize_project(project)


@router.get("/{project_id}")
def get_project(project_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = get_owned_project(db, project_id, current_user)
    return serialize_project(project)


@router.put("/{project_id}")
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(db, project_id, current_user)
    for field, val in payload.model_dump(exclude_none=True).items():
        setattr(project, field, val)
    db.commit()
    db.refresh(project)
    return serialize_project(project)


@router.delete("/{project_id}")
def delete_project(project_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = get_owned_project(db, project_id, current_user)
    db.delete(project)
    db.commit()
    return {"deleted": True, "project_id": project_id}


@router.get("/{project_id}/dashboard")
def get_project_dashboard(project_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    p = get_owned_project(db, project_id, current_user)
    latest_cost = p.cost_estimates[-1] if p.cost_estimates else None
    latest_fin = p.financial_plans[-1] if p.financial_plans else None
    latest_vastu = p.vastu_reports[-1] if p.vastu_reports else None
    latest_design = p.architectural_designs[-1] if p.architectural_designs else None
    tasks = sorted(p.construction_tasks, key=lambda t: t.stage_number)
    completed_tasks = sum(1 for t in tasks if t.status == "completed")
    delayed_tasks = sum(1 for t in tasks if t.status == "delayed" or t.delay_days > 0)
    total_spent = sum(e.actual_amount_inr for e in p.expenses)

    return {
        "project": serialize_project(p),
        "kpis": {
            "available_budget_inr": p.available_budget,
            "estimated_cost_inr": latest_cost.total_construction_cost if latest_cost else None,
            "cost_per_sqft_inr": latest_cost.cost_per_sqft if latest_cost else None,
            "affordability_score": latest_fin.affordability_score if latest_fin else None,
            "vastu_score": latest_vastu.overall_score if latest_vastu else None,
            "designs_saved": len(p.architectural_designs),
            "tasks_total": len(tasks),
            "tasks_completed": completed_tasks,
            "tasks_delayed": delayed_tasks,
            "overall_progress_pct": round(sum(t.progress_pct for t in tasks) / len(tasks), 1) if tasks else 0.0,
            "total_expenses_inr": total_spent,
        },
        "latest_cost_stages": latest_cost.stage_expenses if latest_cost else [],
        "latest_design_title": latest_design.title if latest_design else None,
        "upcoming_tasks": [
            {
                "stage_number": t.stage_number,
                "title": t.title,
                "status": t.status,
                "progress_pct": t.progress_pct,
                "start_date": t.start_date.isoformat(),
                "end_date": t.end_date.isoformat(),
            }
            for t in tasks[:6]
        ],
    }
