from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.core.database import get_session
from app.core.dependencies import get_current_active_user
from app.models.user import User
from uuid import UUID


class WorkflowExecuteRequest(BaseModel):
    goal_id: UUID
    user_message: str | None = None


router = APIRouter()


@router.post("/execute")
async def execute_workflow(
    payload: WorkflowExecuteRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    from app.services.workflow_service import WorkflowService
    service = WorkflowService(session)
    result = await service.execute(payload.goal_id, current_user.id)
    return result


@router.get("/status/{goal_id}")
async def get_workflow_status(
    goal_id: str,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    from app.services.workflow_service import WorkflowService
    service = WorkflowService(session)
    return await service.get_status(goal_id)
