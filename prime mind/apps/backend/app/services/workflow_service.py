import logging
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.goal import Goal
from app.services.agent_orchestrator import AgentOrchestrator
from app.services.evaluation_service import EvaluationService
from app.services.report_service import ReportService

logger = logging.getLogger(__name__)


class WorkflowService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.orchestrator = AgentOrchestrator(session)
        self.evaluation_service = EvaluationService(session)
        self.report_service = ReportService(session)

    async def execute(self, goal_id: str, user_id: str) -> dict:
        goal_uuid = uuid.UUID(goal_id) if isinstance(goal_id, str) else goal_id
        result = await self.session.execute(select(Goal).where(Goal.id == goal_uuid))
        goal = result.scalar_one_or_none()
        if not goal:
            return {"status": "error", "message": "Goal not found"}

        logger.info(f"Starting workflow execution for goal: {goal.title} ({goal_id})")

        workflow_result = await self.orchestrator.execute_goal(goal_id, user_id)

        return workflow_result

    async def get_status(self, goal_id: str) -> dict:
        goal_uuid = uuid.UUID(goal_id) if isinstance(goal_id, str) else goal_id
        result = await self.session.execute(select(Goal).where(Goal.id == goal_uuid))
        goal = result.scalar_one_or_none()
        if not goal:
            return {"status": "error", "message": "Goal not found"}

        from app.models.task import Task
        tasks_result = await self.session.execute(
            select(Task).where(Task.goal_id == goal_uuid).order_by(Task.execution_order)
        )
        tasks = tasks_result.scalars().all()

        return {
            "goal_id": str(goal.id),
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
            "total_tasks": len(tasks),
            "completed_tasks": sum(1 for t in tasks if t.status.value == "completed"),
            "failed_tasks": sum(1 for t in tasks if t.status.value == "failed"),
        }
