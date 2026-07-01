from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.services.knowledge_graph_service import KnowledgeGraphService

router = APIRouter()


@router.get("")
@router.get("/")
async def get_knowledge_graph(
    goal_id: str | None = Query(default=None),
    session: AsyncSession = Depends(get_session),
):
    service = KnowledgeGraphService(session)
    if goal_id:
        return await service.get_graph_for_goal(goal_id)
    return await service.get_full_graph()


@router.get("/timeline/{goal_id}")
async def get_graph_timeline(
    goal_id: str,
    session: AsyncSession = Depends(get_session),
):
    service = KnowledgeGraphService(session)
    return await service.get_timeline(goal_id)
