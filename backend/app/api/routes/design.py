from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.routes.projects import get_owned_project
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import ArchitecturalDesign, FloorPlan, Room, User
from app.schemas.schemas import DesignGenerateRequest
from app.services.design_engine import generate_architectural_designs

router = APIRouter(prefix="/design", tags=["AI Architectural Design Studio"])


def _serialize_design(d: ArchitecturalDesign) -> dict:
    return {
        "id": d.id,
        "project_id": d.project_id,
        "title": d.title,
        "variant_tier": d.variant_tier,
        "architectural_style": d.architectural_style,
        "interior_style": d.interior_style,
        "plot_width_ft": d.plot_width_ft,
        "plot_length_ft": d.plot_length_ft,
        "floors": d.floors,
        "built_up_area_sqft": d.built_up_area_sqft,
        "estimated_cost": d.estimated_cost,
        "concept_summary": d.concept_summary,
        "exterior_concept": d.exterior_concept,
        "room_interior_concepts": d.room_interior_concepts,
        "kitchen_layout": d.kitchen_layout,
        "bedroom_layouts": d.bedroom_layouts,
        "bathroom_designs": d.bathroom_designs,
        "elevation_design": d.elevation_design,
        "landscaping_concept": d.landscaping_concept,
        "furniture_suggestions": d.furniture_suggestions,
        "generated_image_url": d.generated_image_url,
        "generation_mode": d.generation_mode,
        "is_selected": d.is_selected,
        "disclaimer": d.disclaimer,
        "created_at": d.created_at.isoformat(),
        "floor_plans": [
            {
                "id": fp.id,
                "floor_number": fp.floor_number,
                "floor_label": fp.floor_label,
                "total_area_sqft": fp.total_area_sqft,
                "setbacks_ft": fp.setbacks_ft,
                "circulation_pct": fp.circulation_pct,
                "svg_markup": fp.svg_markup,
                "rooms": [
                    {
                        "id": r.id,
                        "name": r.name,
                        "room_type": r.room_type,
                        "x_ft": r.x_ft,
                        "y_ft": r.y_ft,
                        "width_ft": r.width_ft,
                        "length_ft": r.length_ft,
                        "area_sqft": r.area_sqft,
                        "vastu_zone": r.vastu_zone,
                        "ventilation_notes": r.ventilation_notes,
                        "furniture_items": r.furniture_items,
                    }
                    for r in fp.rooms
                ],
            }
            for fp in sorted(d.floor_plans, key=lambda x: x.floor_number)
        ],
    }


@router.post("/generate")
async def generate_designs(
    payload: DesignGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(db, payload.project_id, current_user)
    generated = await generate_architectural_designs(payload.model_dump())

    saved = []
    for item in generated:
        d = ArchitecturalDesign(
            project_id=project.id,
            title=item["title"],
            variant_tier=item["variant_tier"],
            architectural_style=item["architectural_style"],
            interior_style=item["interior_style"],
            plot_width_ft=item["plot_width_ft"],
            plot_length_ft=item["plot_length_ft"],
            floors=item["floors"],
            built_up_area_sqft=item["built_up_area_sqft"],
            estimated_cost=item["estimated_cost"],
            concept_summary=item["concept_summary"],
            exterior_concept=item["exterior_concept"],
            room_interior_concepts=item["room_interior_concepts"],
            kitchen_layout=item["kitchen_layout"],
            bedroom_layouts=item["bedroom_layouts"],
            bathroom_designs=item["bathroom_designs"],
            elevation_design=item["elevation_design"],
            landscaping_concept=item["landscaping_concept"],
            furniture_suggestions=item["furniture_suggestions"],
            generated_image_url=item["generated_image_url"],
            generation_mode=item["generation_mode"],
            is_selected=(item["variant_tier"] == "Balanced"),
        )
        db.add(d)
        db.flush()

        for fp_data in item["floor_plans"]:
            fp = FloorPlan(
                design_id=d.id,
                floor_number=fp_data["floor_number"],
                floor_label=fp_data["floor_label"],
                total_area_sqft=fp_data["total_area_sqft"],
                setbacks_ft=fp_data["setbacks_ft"],
                circulation_pct=fp_data["circulation_pct"],
                svg_markup=fp_data["svg_markup"],
            )
            db.add(fp)
            db.flush()

            for rm in fp_data["rooms"]:
                db.add(Room(floor_plan_id=fp.id, **rm))

        saved.append(d)

    db.commit()
    for d in saved:
        db.refresh(d)
    return [_serialize_design(d) for d in saved]


@router.get("/project/{project_id}")
def list_project_designs(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(db, project_id, current_user)
    designs = (
        db.query(ArchitecturalDesign)
        .filter(ArchitecturalDesign.project_id == project.id)
        .order_by(ArchitecturalDesign.created_at.desc())
        .all()
    )
    return [_serialize_design(d) for d in designs]


@router.post("/{design_id}/select")
def select_design(
    design_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    design = db.query(ArchitecturalDesign).filter(ArchitecturalDesign.id == design_id).first()
    if not design:
        raise HTTPException(status_code=404, detail="Design not found.")
    project = get_owned_project(db, design.project_id, current_user)
    db.query(ArchitecturalDesign).filter(ArchitecturalDesign.project_id == project.id).update({"is_selected": False})
    design.is_selected = True
    db.commit()
    db.refresh(design)
    return _serialize_design(design)
