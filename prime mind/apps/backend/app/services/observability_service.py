import logging
import uuid
from datetime import datetime, timezone, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.models.log import LogEntry, LogLevel, LogSource
from app.models.goal import Goal, GoalStatus
from app.models.task import Task, TaskStatus
from app.models.agent import Agent
from app.models.evaluation import EvaluationResult
from app.agents.message_bus import message_bus

logger = logging.getLogger(__name__)


class ObservabilityService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_dashboard(self, goal_id: str = None) -> dict:
        log_count = await self._count_logs()
        error_count = await self._count_errors()
        agent_perf = await self._get_agent_performance()
        recent_logs = await self._get_recent_logs(limit=50)
        timeline = []
        if goal_id:
            timeline = message_bus.get_workflow_timeline(goal_id)

        return {
            "logs": {
                "total": log_count,
                "errors_24h": error_count,
                "recent": recent_logs,
            },
            "agents": agent_perf,
            "workflow_timeline": timeline,
            "summary": {
                "total_logs": log_count,
                "error_rate": round(error_count / max(log_count, 1) * 100, 1),
                "active_goals": await self._count_active_goals(),
            },
        }

    async def get_agent_timeline(self, goal_id: str) -> list[dict]:
        return message_bus.get_workflow_timeline(goal_id)

    async def get_execution_graph(self, goal_id: str) -> dict:
        goal_uuid = uuid.UUID(goal_id) if isinstance(goal_id, str) else goal_id
        result = await self.session.execute(select(Goal).where(Goal.id == goal_uuid))
        goal = result.scalar_one_or_none()
        if not goal:
            return {"error": "Goal not found"}

        tasks_result = await self.session.execute(
            select(Task).where(Task.goal_id == goal_uuid).order_by(Task.execution_order)
        )
        tasks = tasks_result.scalars().all()

        return {
            "goal_id": goal_id,
            "goal_title": goal.title,
            "status": goal.status.value,
            "progress": goal.progress,
            "nodes": [
                {
                    "id": str(t.id),
                    "label": t.title,
                    "agent": t.assigned_agent,
                    "status": t.status.value,
                    "type": t.task_type.value,
                    "progress": t.progress,
                    "order": t.execution_order,
                }
                for t in tasks
            ],
            "edges": [
                {"from": str(t.id), "to": str(dep)}
                for t in tasks if t.dependencies
                for dep in (t.dependencies or []) if dep
            ],
        }

    async def get_agent_metrics(self) -> list[dict]:
        agents_result = await self.session.execute(select(Agent))
        agents = agents_result.scalars().all()
        return [
            {
                "name": a.name,
                "type": a.agent_type.value,
                "status": a.status.value,
                "total_tasks": a.total_tasks,
                "successful": a.successful_tasks,
                "failed": a.failed_tasks,
                "avg_response_time": a.avg_response_time,
                "success_rate": round(
                    a.successful_tasks / max(a.total_tasks, 1) * 100, 1
                ),
                "last_active": a.last_active_at.isoformat() if a.last_active_at else None,
            }
            for a in agents
        ]

    async def get_goal_metrics(self, goal_id: str) -> dict:
        evals_result = await self.session.execute(
            select(EvaluationResult).where(EvaluationResult.goal_id == goal_id)
        )
        evals = evals_result.scalars().all()

        return {
            "evaluations": [
                {
                    "metric": e.metric.value,
                    "score": e.score,
                    "passed": e.passed,
                    "timestamp": e.created_at.isoformat(),
                }
                for e in evals
            ],
            "avg_score": round(sum(e.score for e in evals) / max(len(evals), 1), 2),
            "pass_rate": round(
                sum(1 for e in evals if e.passed) / max(len(evals), 1) * 100, 1
            ),
        }

    async def get_logs(self, level: str = None, source: str = None, limit: int = 100) -> list[dict]:
        query = select(LogEntry).order_by(LogEntry.created_at.desc())
        if level:
            try:
                query = query.where(LogEntry.level == LogLevel(level))
            except ValueError:
                pass
        if source:
            try:
                query = query.where(LogEntry.source == LogSource(source))
            except ValueError:
                pass
        result = await self.session.execute(query.limit(limit))
        logs = result.scalars().all()
        return [
            {
                "id": str(l.id),
                "level": l.level.value,
                "source": l.source.value,
                "message": l.message,
                "agent_id": l.agent_id,
                "trace_id": l.trace_id,
                "duration_ms": l.duration_ms,
                "created_at": l.created_at.isoformat(),
            }
            for l in logs
        ]

    async def _count_logs(self) -> int:
        result = await self.session.execute(select(func.count(LogEntry.id)))
        return result.scalar() or 0

    async def _count_errors(self) -> int:
        since = datetime.now(timezone.utc) - timedelta(hours=24)
        result = await self.session.execute(
            select(func.count(LogEntry.id))
            .where(LogEntry.level.in_([LogLevel.ERROR, LogLevel.CRITICAL]))
            .where(LogEntry.created_at >= since)
        )
        return result.scalar() or 0

    async def _count_active_goals(self) -> int:
        result = await self.session.execute(
            select(func.count(Goal.id))
            .where(Goal.status.in_([GoalStatus.IN_PROGRESS, GoalStatus.PLANNING]))
        )
        return result.scalar() or 0

    async def _get_agent_performance(self) -> list[dict]:
        agents_result = await self.session.execute(select(Agent))
        agents = agents_result.scalars().all()
        return [
            {
                "name": a.name,
                "type": a.agent_type.value,
                "status": a.status.value,
                "total_tasks": a.total_tasks,
                "success_rate": round(
                    a.successful_tasks / max(a.total_tasks, 1) * 100, 1
                ),
            }
            for a in agents
        ]

    async def _get_recent_logs(self, limit: int = 50) -> list[dict]:
        result = await self.session.execute(
            select(LogEntry).order_by(LogEntry.created_at.desc()).limit(limit)
        )
        logs = result.scalars().all()
        return [
            {
                "level": l.level.value,
                "message": l.message[:100],
                "source": l.source.value,
                "agent_id": l.agent_id,
                "timestamp": l.created_at.isoformat(),
            }
            for l in logs
        ]
