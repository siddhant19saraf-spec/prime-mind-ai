import uuid
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_session
from app.core.dependencies import get_current_active_user
from app.models.user import User
from app.models.report import Report
from app.schemas.report import ReportResponse, ReportGenerate

router = APIRouter()


@router.get("")
@router.get("/")
async def list_reports(
    goal_id: str = None,
    limit: int = Query(default=50, le=200),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    query = select(Report).order_by(Report.created_at.desc()).offset(offset).limit(limit)
    if goal_id:
        query = query.where(Report.goal_id == uuid.UUID(goal_id))
    result = await session.execute(query)
    return [ReportResponse.model_validate(r) for r in result.scalars().all()]


@router.get("/{report_id}")
async def get_report(
    report_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(select(Report).where(Report.id == report_id))
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found")
    return ReportResponse.model_validate(report)


@router.post("/generate", response_model=ReportResponse)
async def generate_report(
    payload: ReportGenerate,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    from app.services.report_service import ReportService
    service = ReportService(session)
    report = await service.generate_report(
        goal_id=payload.goal_id,
        user_id=current_user.id,
        report_type=payload.report_type,
        report_format=payload.format,
        include_charts=payload.include_charts,
    )
    return ReportResponse.model_validate(report)


@router.get("/{report_id}/export")
async def export_report(
    report_id: uuid.UUID,
    format: str = "pdf",
    session: AsyncSession = Depends(get_session),
):
    from app.services.report_service import ReportService
    service = ReportService(session)
    result = await service.export_report(report_id, format)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found")
    from fastapi.responses import FileResponse
    return FileResponse(result["path"], media_type=result["media_type"], filename=result["filename"])
