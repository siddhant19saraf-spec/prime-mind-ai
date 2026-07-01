import uuid
import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from app.core.database import get_session
from app.core.dependencies import get_current_active_user
from app.models.user import User
from app.models.goal import Goal, GoalStatus, GoalPriority
from app.models.project import Project
from app.models.organization import Organization, OrganizationMember
from app.agents.message_bus import message_bus, AgentMessage

logger = logging.getLogger(__name__)
router = APIRouter()


class DemoRequest(BaseModel):
    objective: str = "Reduce operational costs by 20% while improving customer satisfaction"
    description: Optional[str] = None


@router.post("/run")
async def run_demo(
    payload: DemoRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    org_result = await session.execute(
        select(Organization).join(OrganizationMember).where(
            OrganizationMember.user_id == current_user.id
        )
    )
    org = org_result.scalar_one_or_none()
    if not org:
        result = await session.execute(select(Organization).limit(1))
        org = result.scalar_one_or_none()
    if not org:
        org = Organization(name="Demo Organization", slug=f"demo-{uuid.uuid4().hex[:8]}")
        session.add(org)
        await session.flush()
        member = OrganizationMember(organization_id=org.id, user_id=current_user.id)
        session.add(member)
        await session.flush()

    projects_result = await session.execute(
        select(Project).where(Project.organization_id == org.id).limit(1)
    )
    project = projects_result.scalar_one_or_none()
    if not project:
        project = Project(
            organization_id=org.id,
            name="Default Project",
            description="Auto-created demo project",
            created_by=current_user.id,
        )
        session.add(project)
        await session.flush()

    goal = Goal(
        project_id=project.id,
        owner_id=current_user.id,
        title=payload.objective,
        description=payload.description or f"Autonomous execution of: {payload.objective}",
        status=GoalStatus.PENDING,
        priority=GoalPriority.HIGH,
        progress=0.0,
    )
    session.add(goal)
    await session.flush()
    await session.refresh(goal)

    goal_id = str(goal.id)
    user_id = str(current_user.id)

    await message_bus.send(AgentMessage(
        sender="system", receiver="executive",
        task=f"New business objective: {payload.objective}",
        goal_id=goal_id, status="received", confidence=1.0,
        content=payload.objective,
    ))

    return {
        "status": "started",
        "goal_id": goal_id,
        "objective": payload.objective,
        "message": "Demo workflow initiated. Monitor progress on the dashboard.",
    }


@router.get("/status/{goal_id}")
async def get_demo_status(
    goal_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(select(Goal).where(Goal.id == goal_id))
    goal = result.scalar_one_or_none()
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")

    from app.models.task import Task
    tasks_result = await session.execute(
        select(Task).where(Task.goal_id == goal_id).order_by(Task.execution_order)
    )
    tasks = tasks_result.scalars().all()

    timeline = message_bus.get_workflow_timeline(goal_id)

    return {
        "goal_id": goal_id,
        "title": goal.title,
        "status": goal.status.value,
        "progress": goal.progress,
        "tasks": [
            {
                "id": str(t.id),
                "title": t.title,
                "status": t.status.value,
                "agent": t.assigned_agent,
                "progress": t.progress,
            }
            for t in tasks
        ],
        "timeline": timeline,
        "total_tasks": len(tasks),
        "completed_tasks": sum(1 for t in tasks if t.status.value == "completed"),
        "failed_tasks": sum(1 for t in tasks if t.status.value == "failed"),
    }
