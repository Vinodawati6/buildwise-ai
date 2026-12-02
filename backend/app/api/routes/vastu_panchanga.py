from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.routes.projects import get_owned_project
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import PanchangaReport, User, VastuReport
from app.schemas.schemas import PanchangaRequest, VastuAnalyzeRequest
from app.services.vastu_panchanga_engine import analyze_vastu_layout, generate_panchanga_report

router = APIRouter(tags=["Vastu Shastra & Panchanga"])


@router.post("/vastu/analyze")
def analyze_vastu(
    payload: VastuAnalyzeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(db, payload.project_id, current_user)
    inputs_dict = payload.model_dump()
    result = analyze_vastu_layout(inputs_dict)

    report = VastuReport(
        project_id=project.id,
        inputs=inputs_dict,
        overall_score=result["overall_score"],
        kitchen_analysis=result["kitchen_analysis"],
        zone_assessments=result["zone_assessments"],
        remedies=result["remedies"],
        engineering_safety_notes=result["engineering_safety_notes"],
        language=payload.language,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return {"id": report.id, "project_id": project.id, **result}


@router.get("/vastu/project/{project_id}")
def get_vastu_history(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(db, project_id, current_user)
    rows = db.query(VastuReport).filter(VastuReport.project_id == project.id).order_by(VastuReport.created_at.desc()).all()
    return [
        {
            "id": r.id,
            "inputs": r.inputs,
            "overall_score": r.overall_score,
            "kitchen_analysis": r.kitchen_analysis,
            "zone_assessments": r.zone_assessments,
            "remedies": r.remedies,
            "engineering_safety_notes": r.engineering_safety_notes,
            "language": r.language,
            "disclaimer": r.disclaimer,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


@router.post("/panchanga/calculate")
def calculate_panchanga(
    payload: PanchangaRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = generate_panchanga_report(
        target_date=payload.target_date,
        location_name=payload.location_name,
        lat=payload.latitude,
        lon=payload.longitude,
        regional_calendar=payload.regional_calendar,
        language=payload.language,
    )

    if payload.project_id:
        project = get_owned_project(db, payload.project_id, current_user)
        row = PanchangaReport(
            project_id=project.id,
            target_date=payload.target_date,
            location_name=payload.location_name,
            latitude=payload.latitude,
            longitude=payload.longitude,
            regional_calendar=payload.regional_calendar,
            language=payload.language,
            panchanga_data=result["panchanga_data"],
            auspicious_dates=result["auspicious_dates"],
            calculation_source=result["calculation_source"],
        )
        db.add(row)
        db.commit()
    return result
