from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_session
from app.core.dependencies import get_current_active_user
from app.models.user import User
from app.models.evaluation import EvaluationResult

router = APIRouter()


@router.get("")
@router.get("/")
async def list_evaluations(
    goal_id: str = None,
    limit: int = Query(default=50, le=500),
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    query = select(EvaluationResult).order_by(EvaluationResult.created_at.desc())
    if goal_id:
        query = query.where(EvaluationResult.goal_id == goal_id)
    result = await session.execute(query)
    evaluations = []
    for e in result.scalars().all():
        evaluations.append({
            "id": str(e.id),
            "goal_id": str(e.goal_id) if e.goal_id else None,
            "agent_id": str(e.agent_id) if e.agent_id else None,
            "metric": e.metric.value,
            "score": e.score,
            "threshold": e.threshold,
            "passed": e.passed,
            "details": e.details,
            "feedback": e.feedback,
            "created_at": e.created_at.isoformat(),
        })
    return evaluations


@router.get("/summary/{goal_id}")
async def get_evaluation_summary(
    goal_id: str,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    from app.services.evaluation_service import EvaluationService
    service = EvaluationService(session)
    return await service.get_summary(goal_id)
