from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.core.database import get_session
from app.services.observability_service import ObservabilityService
from app.agents.message_bus import message_bus

router = APIRouter()


@router.get("/dashboard")
async def get_observability_dashboard(
    goal_id: Optional[str] = None,
    session: AsyncSession = Depends(get_session),
):
    service = ObservabilityService(session)
    return await service.get_dashboard(goal_id)


@router.get("/timeline/{goal_id}")
async def get_agent_timeline(
    goal_id: str,
    session: AsyncSession = Depends(get_session),
):
    service = ObservabilityService(session)
    return await service.get_agent_timeline(goal_id)


@router.get("/execution-graph/{goal_id}")
async def get_execution_graph(
    goal_id: str,
    session: AsyncSession = Depends(get_session),
):
    service = ObservabilityService(session)
    return await service.get_execution_graph(goal_id)


@router.get("/agent-metrics")
async def get_agent_metrics(
    session: AsyncSession = Depends(get_session),
):
    service = ObservabilityService(session)
    return await service.get_agent_metrics()


@router.get("/goal-metrics/{goal_id}")
async def get_goal_metrics(
    goal_id: str,
    session: AsyncSession = Depends(get_session),
):
    service = ObservabilityService(session)
    return await service.get_goal_metrics(goal_id)


@router.get("/logs")
async def get_logs(
    level: Optional[str] = None,
    source: Optional[str] = None,
    limit: int = Query(default=100, le=500),
    session: AsyncSession = Depends(get_session),
):
    service = ObservabilityService(session)
    return await service.get_logs(level=level, source=source, limit=limit)


@router.get("/message-bus")
async def get_message_bus(
    conversation_id: Optional[str] = None,
    goal_id: Optional[str] = None,
):
    if goal_id:
        return message_bus.get_workflow_timeline(goal_id)
    return message_bus.get_history(conversation_id)
