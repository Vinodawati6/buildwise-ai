from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.api.routes.projects import get_owned_project
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import AIConversation, GeneratedReport, User
from app.schemas.schemas import AssistantChatRequest
from app.services.ai_assistant_engine import generate_assistant_reply
from app.services.report_engine import (
    generate_project_csv_bytes,
    generate_project_excel_bytes,
    generate_project_pdf_bytes,
)

router = APIRouter(tags=["AI Assistant & Reports"])


@router.post("/assistant/chat")
async def chat_with_architect(
    payload: AssistantChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(db, payload.project_id, current_user) if payload.project_id else None

    db.add(
        AIConversation(
            project_id=project.id if project else None,
            user_id=current_user.id,
            language=payload.language,
            role="user",
            message=payload.message,
        )
    )

    res = await generate_assistant_reply(
        query=payload.message,
        language=payload.language,
        project=project,
    )

    assistant_msg = AIConversation(
        project_id=project.id if project else None,
        user_id=current_user.id,
        language=payload.language,
        role="assistant",
        message=res["reply"],
        sources=res["sources"],
        provider_mode=res["provider_mode"],
    )
    db.add(assistant_msg)
    db.commit()
    return res


@router.get("/assistant/history")
def get_chat_history(
    project_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(AIConversation).filter(AIConversation.user_id == current_user.id)
    if project_id:
        get_owned_project(db, project_id, current_user)
        q = q.filter(AIConversation.project_id == project_id)
    rows = q.order_by(AIConversation.created_at.asc()).limit(50).all()
    return [
        {
            "id": r.id,
            "role": r.role,
            "message": r.message,
            "language": r.language,
            "sources": r.sources,
            "provider_mode": r.provider_mode,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


@router.get("/reports/{project_id}/export/{fmt}")
def export_project_report(
    project_id: int,
    fmt: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(db, project_id, current_user)
    fmt = fmt.lower()
    safe_proj = "".join(c if c.isalnum() else "_" for c in project.project_name)[:40]

    if fmt == "pdf":
        data = generate_project_pdf_bytes(project)
        filename = f"BuildWise_{safe_proj}.pdf"
        media_type = "application/pdf"
    elif fmt in {"xlsx", "excel"}:
        data = generate_project_excel_bytes(project)
        filename = f"BuildWise_{safe_proj}.xlsx"
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        fmt = "xlsx"
    elif fmt == "csv":
        data = generate_project_csv_bytes(project)
        filename = f"BuildWise_{safe_proj}.csv"
        media_type = "text/csv"
    else:
        raise HTTPException(status_code=400, detail="Unsupported format. Use pdf, xlsx, or csv.")

    db.add(
        GeneratedReport(
            project_id=project.id,
            report_format=fmt,
            file_name=filename,
            sections_included=["Overview", "Location", "Cost", "Finance", "Vastu", "Panchanga", "Schedule"],
        )
    )
    db.commit()

    return Response(
        content=data,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/reports/{project_id}/history")
def list_report_history(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(db, project_id, current_user)
    rows = db.query(GeneratedReport).filter(GeneratedReport.project_id == project.id).order_by(GeneratedReport.created_at.desc()).all()
    return [
        {
            "id": r.id,
            "report_format": r.report_format,
            "file_name": r.file_name,
            "sections_included": r.sections_included,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]
