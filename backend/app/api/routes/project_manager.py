import re
from datetime import timedelta
from pathlib import Path
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.api.routes.projects import get_owned_project
from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import (
    ConstructionDiaryEntry,
    ConstructionTask,
    Contractor,
    Document,
    Expense,
    User,
)
from app.schemas.schemas import ContractorCreate, DiaryEntryCreate, ExpenseCreate, TaskUpdate

router = APIRouter(prefix="/pm", tags=["Construction Project Manager"])
settings = get_settings()

ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".csv", ".xlsx", ".docx", ".txt", ".dwg"}


def _propagate_schedule_delays(db: Session, project_id: int) -> None:
    tasks = (
        db.query(ConstructionTask)
        .filter(ConstructionTask.project_id == project_id)
        .order_by(ConstructionTask.stage_number.asc())
        .all()
    )
    by_stage = {t.stage_number: t for t in tasks}
    for t in tasks:
        if t.depends_on_stage and t.depends_on_stage in by_stage:
            parent = by_stage[t.depends_on_stage]
            if t.start_date < parent.end_date:
                t.start_date = parent.end_date
        t.end_date = t.start_date + timedelta(days=t.duration_days + max(t.delay_days, 0))


@router.get("/project/{project_id}")
def get_pm_workspace(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(db, project_id, current_user)
    tasks = sorted(project.construction_tasks, key=lambda x: x.stage_number)
    contractors = db.query(Contractor).filter(
        (Contractor.project_id == project.id) | (Contractor.project_id.is_(None))
    ).all()

    total_allocated = sum(t.budget_allocated_inr for t in tasks)
    total_actual_expenses = sum(e.actual_amount_inr for e in project.expenses)
    overall_progress = round(sum(t.progress_pct for t in tasks) / len(tasks), 1) if tasks else 0.0
    delay_alerts = [
        {"stage_number": t.stage_number, "title": t.title, "delay_days": t.delay_days, "new_end_date": t.end_date.isoformat()}
        for t in tasks
        if t.delay_days > 0 or t.status == "delayed"
    ]

    return {
        "project_id": project.id,
        "summary": {
            "total_stages": len(tasks),
            "completed_stages": sum(1 for t in tasks if t.status == "completed"),
            "overall_progress_pct": overall_progress,
            "total_allocated_inr": total_allocated,
            "total_spent_inr": total_actual_expenses,
            "variance_inr": total_allocated - total_actual_expenses,
            "delay_alerts": delay_alerts,
        },
        "tasks": [
            {
                "id": t.id,
                "stage_number": t.stage_number,
                "title": t.title,
                "phase_group": t.phase_group,
                "assigned_to": t.assigned_to,
                "start_date": t.start_date.isoformat(),
                "end_date": t.end_date.isoformat(),
                "duration_days": t.duration_days,
                "depends_on_stage": t.depends_on_stage,
                "budget_allocated_inr": t.budget_allocated_inr,
                "actual_spent_inr": t.actual_spent_inr,
                "progress_pct": t.progress_pct,
                "status": t.status,
                "delay_days": t.delay_days,
                "notes": t.notes,
            }
            for t in tasks
        ],
        "milestones": [
            {
                "id": m.id,
                "title": m.title,
                "target_date": m.target_date.isoformat(),
                "completion_pct_required": m.completion_pct_required,
                "is_achieved": overall_progress >= m.completion_pct_required or m.is_achieved,
                "payment_tranche_inr": m.payment_tranche_inr,
            }
            for m in project.milestones
        ],
        "expenses": [
            {
                "id": e.id,
                "category": e.category,
                "description": e.description,
                "vendor_name": e.vendor_name,
                "planned_amount_inr": e.planned_amount_inr,
                "actual_amount_inr": e.actual_amount_inr,
                "expense_date": e.expense_date.isoformat(),
                "payment_status": e.payment_status,
            }
            for e in sorted(project.expenses, key=lambda x: x.expense_date, reverse=True)
        ],
        "diary_entries": [
            {
                "id": d.id,
                "entry_date": d.entry_date.isoformat(),
                "weather": d.weather,
                "workers_on_site": d.workers_on_site,
                "work_completed": d.work_completed,
                "materials_received": d.materials_received,
                "issues_delays": d.issues_delays,
            }
            for d in sorted(project.diary_entries, key=lambda x: x.entry_date, reverse=True)
        ],
        "contractors": [
            {
                "id": c.id,
                "name": c.name,
                "specialty": c.specialty,
                "company_name": c.company_name,
                "phone": c.phone,
                "email": c.email,
                "city": c.city,
                "rating": c.rating,
                "contract_value_inr": c.contract_value_inr,
            }
            for c in contractors
        ],
        "documents": [
            {
                "id": doc.id,
                "title": doc.title,
                "category": doc.category,
                "file_name": doc.file_name,
                "file_size_bytes": doc.file_size_bytes,
                "uploaded_at": doc.uploaded_at.isoformat(),
            }
            for doc in sorted(project.documents, key=lambda x: x.uploaded_at, reverse=True)
        ],
    }


@router.put("/tasks/{task_id}")
def update_task(
    task_id: int,
    payload: TaskUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = db.query(ConstructionTask).filter(ConstructionTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")
    get_owned_project(db, task.project_id, current_user)

    for k, v in payload.model_dump(exclude_none=True).items():
        setattr(task, k, v)
    if task.progress_pct == 100 and payload.status is None:
        task.status = "completed"
    elif task.delay_days > 0 and task.status != "completed":
        task.status = "delayed"

    _propagate_schedule_delays(db, task.project_id)
    db.commit()
    db.refresh(task)
    return {"updated": True, "task_id": task.id, "end_date": task.end_date.isoformat(), "status": task.status}


@router.post("/expenses")
def add_expense(
    payload: ExpenseCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(db, payload.project_id, current_user)
    exp = Expense(**payload.model_dump())
    db.add(exp)
    if payload.task_id:
        task = db.query(ConstructionTask).filter(ConstructionTask.id == payload.task_id, ConstructionTask.project_id == project.id).first()
        if task:
            task.actual_spent_inr = (task.actual_spent_inr or 0) + payload.actual_amount_inr
    db.commit()
    db.refresh(exp)
    return {"id": exp.id, "actual_amount_inr": exp.actual_amount_inr}


@router.post("/diary")
def add_diary_entry(
    payload: DiaryEntryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_owned_project(db, payload.project_id, current_user)
    entry = ConstructionDiaryEntry(**payload.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return {"id": entry.id, "entry_date": entry.entry_date.isoformat()}


@router.post("/contractors")
def add_contractor(
    payload: ContractorCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.project_id:
        get_owned_project(db, payload.project_id, current_user)
    c = Contractor(**payload.model_dump())
    db.add(c)
    db.commit()
    db.refresh(c)
    return {"id": c.id, "name": c.name}


@router.post("/documents/upload")
async def upload_document(
    project_id: int = Form(...),
    title: str = Form(...),
    category: str = Form("Drawing"),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(db, project_id, current_user)
    raw_name = Path(file.filename or "document.txt").name
    ext = Path(raw_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"File type {ext} is not permitted.")

    content = await file.read()
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(status_code=400, detail=f"File exceeds {settings.MAX_UPLOAD_MB} MB limit.")

    safe_name = re.sub(r"[^a-zA-Z0-9._-]", "_", raw_name)
    proj_dir = settings.UPLOAD_DIR / f"project_{project.id}"
    proj_dir.mkdir(parents=True, exist_ok=True)
    target = proj_dir / safe_name
    target.write_bytes(content)

    doc = Document(
        project_id=project.id,
        title=title.strip(),
        category=category,
        file_name=safe_name,
        file_path=str(target),
        content_type=file.content_type or "application/octet-stream",
        file_size_bytes=len(content),
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return {"id": doc.id, "file_name": doc.file_name, "file_size_bytes": doc.file_size_bytes}


@router.get("/documents/{doc_id}")
def download_document(
    doc_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    get_owned_project(db, doc.project_id, current_user)
    path = Path(doc.file_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="File missing from storage.")
    return FileResponse(path=str(path), filename=doc.file_name, media_type=doc.content_type)
