import uuid
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_session
from app.core.dependencies import get_current_active_user
from app.models.user import User
from app.models.agent import Agent
from app.schemas.agent import AgentResponse, AgentMessage

router = APIRouter()


@router.get("")
@router.get("/")
async def list_agents(
    limit: int = Query(default=50, le=200),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Agent).order_by(Agent.agent_type).offset(offset).limit(limit)
    )
    return [AgentResponse.model_validate(a) for a in result.scalars().all()]


@router.get("/{agent_id}")
async def get_agent(
    agent_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(select(Agent).where(Agent.id == agent_id))
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")
    return AgentResponse.model_validate(agent)


@router.post("/message", status_code=status.HTTP_200_OK)
async def send_agent_message(
    payload: AgentMessage,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    from app.services.agent_orchestrator import AgentOrchestrator
    orchestrator = AgentOrchestrator(session)
    response = await orchestrator.route_message(payload)
    return response
