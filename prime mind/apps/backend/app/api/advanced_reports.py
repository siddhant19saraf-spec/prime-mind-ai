from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.services.advanced_report_service import AdvancedReportService

router = APIRouter()


async def _call_report_service(goal_id: str, session: AsyncSession, method: str):
    service = AdvancedReportService(session)
    result = await getattr(service, f"generate_{method}")(goal_id)
    if isinstance(result, dict) and "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


@router.get("/swot/{goal_id}")
async def get_swot(goal_id: str, session: AsyncSession = Depends(get_session)):
    return await _call_report_service(goal_id, session, "swot")


@router.get("/risk-matrix/{goal_id}")
async def get_risk_matrix(goal_id: str, session: AsyncSession = Depends(get_session)):
    return await _call_report_service(goal_id, session, "risk_matrix")


@router.get("/forecast/{goal_id}")
async def get_forecast(goal_id: str, session: AsyncSession = Depends(get_session)):
    return await _call_report_service(goal_id, session, "forecast")


@router.get("/decision-log/{goal_id}")
async def get_decision_log(goal_id: str, session: AsyncSession = Depends(get_session)):
    return await _call_report_service(goal_id, session, "decision_log")


@router.get("/action-plan/{goal_id}")
async def get_action_plan(goal_id: str, session: AsyncSession = Depends(get_session)):
    return await _call_report_service(goal_id, session, "action_plan")


@router.get("/full-package/{goal_id}")
async def get_full_package(goal_id: str, session: AsyncSession = Depends(get_session)):
    return await _call_report_service(goal_id, session, "full_package")
