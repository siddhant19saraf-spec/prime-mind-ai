from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timedelta, timezone

from app.models.goal import Goal, GoalStatus
from app.models.task import Task, TaskStatus
from app.models.agent import Agent, AgentStatus
from app.models.memory import MemoryStore
from app.schemas.dashboard import DashboardResponse, DashboardMetrics


class DashboardService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_dashboard(self, user_id: str) -> DashboardResponse:
        goals = await self._fetch_goals(user_id)
        tasks = await self._fetch_tasks()
        agents = await self._fetch_agents()
        memories = await self._fetch_memories(user_id)
        reports = await self._fetch_reports()

        goal_list = list(goals)
        task_list = list(tasks)
        agent_list = list(agents)

        total_goals = len(goal_list)
        active_goals = sum(1 for g in goal_list if g.status in (GoalStatus.IN_PROGRESS, GoalStatus.PLANNING))
        completed_goals = sum(1 for g in goal_list if g.status == GoalStatus.COMPLETED)
        failed_goals = sum(1 for g in goal_list if g.status == GoalStatus.FAILED)

        total_tasks = len(task_list)
        completed_tasks = sum(1 for t in task_list if t.status == TaskStatus.COMPLETED)
        in_progress_tasks = sum(1 for t in task_list if t.status == TaskStatus.IN_PROGRESS)

        active_agents = sum(1 for a in agent_list if a.is_active)
        working_agents = sum(1 for a in agent_list if a.status == AgentStatus.WORKING)

        avg_progress = sum(g.progress for g in goal_list) / total_goals if total_goals else 0

        health_score = self._calculate_health_score(
            completed_goals, total_goals, completed_tasks, total_tasks, avg_progress
        )

        recent_window = datetime.now(timezone.utc) - timedelta(hours=24)
        risk_alerts = []
        for t in task_list:
            if t.status == TaskStatus.FAILED:
                risk_alerts.append({
                    "type": "task_failure",
                    "severity": "high",
                    "message": f"Task '{t.title}' failed",
                    "task_id": str(t.id),
                    "goal_id": str(t.goal_id),
                })
            elif t.status == TaskStatus.BLOCKED:
                risk_alerts.append({
                    "type": "task_blocked",
                    "severity": "medium",
                    "message": f"Task '{t.title}' is blocked",
                    "task_id": str(t.id),
                    "goal_id": str(t.goal_id),
                })

        for g in goal_list:
            if g.deadline and g.deadline < datetime.now(timezone.utc) and g.status != GoalStatus.COMPLETED:
                risk_alerts.append({
                    "type": "missed_deadline",
                    "severity": "critical",
                    "message": f"Goal '{g.title}' missed deadline",
                    "goal_id": str(g.id),
                })

        metrics = DashboardMetrics(
            total_goals=total_goals,
            active_goals=active_goals,
            completed_goals=completed_goals,
            failed_goals=failed_goals,
            total_tasks=total_tasks,
            completed_tasks=completed_tasks,
            in_progress_tasks=in_progress_tasks,
            active_agents=active_agents,
            working_agents=working_agents,
            total_memories=len(memories),
            recent_reports=len(reports),
            avg_goal_progress=round(avg_progress, 1),
            business_health_score=round(health_score, 1),
            risk_alert_count=len(risk_alerts),
        )

        goal_progress = [
            {"id": str(g.id), "title": g.title, "progress": g.progress, "status": g.status.value}
            for g in goal_list
        ]

        agent_status = [
            {"name": a.name, "type": a.agent_type.value, "status": a.status.value, "total_tasks": a.total_tasks}
            for a in agent_list
        ]

        recent_tasks = [
            {
                "id": str(t.id),
                "title": t.title,
                "status": t.status.value,
                "agent": t.assigned_agent,
                "goal_id": str(t.goal_id),
            }
            for t in task_list[:10]
        ]

        timeline = [
            {"id": str(g.id), "title": g.title, "status": g.status.value, "timestamp": g.updated_at.isoformat()}
            for g in sorted(goal_list, key=lambda x: x.updated_at, reverse=True)[:10]
        ]

        recommendations = self._generate_recommendations(
            health_score, risk_alerts, active_goals, completed_goals
        )

        memory_insights = [
            {
                "key": m.key,
                "summary": m.summary or m.content[:100],
                "type": m.memory_type.value,
                "importance": m.importance_score,
            }
            for m in memories[:5]
        ]

        return DashboardResponse(
            metrics=metrics,
            goal_progress=goal_progress,
            agent_status=agent_status,
            recent_tasks=recent_tasks,
            timeline=timeline,
            risk_alerts=risk_alerts,
            recommendations=recommendations,
            memory_insights=memory_insights,
        )

    def _calculate_health_score(self, completed_goals: int, total_goals: int, completed_tasks: int, total_tasks: int, avg_progress: float) -> float:
        goal_score = (completed_goals / max(total_goals, 1)) * 40
        task_score = (completed_tasks / max(total_tasks, 1)) * 30
        progress_score = (avg_progress / 100) * 30
        return min(goal_score + task_score + progress_score, 100)

    def _generate_recommendations(self, health_score: float, risk_alerts: list, active_goals: int, completed_goals: int) -> list[str]:
        recs = []
        if health_score < 50:
            recs.append("Business health score is low - review active goals and failed tasks")
        if len(risk_alerts) > 5:
            recs.append(f"Multiple risk alerts ({len(risk_alerts)}) detected - immediate attention needed")
        if active_goals > 5:
            recs.append("Consider prioritizing fewer goals for better focus")
        if completed_goals > 0:
            recs.append("Review completed goal reports for actionable insights")
        recs.append("Run memory analysis to discover hidden patterns")
        return recs[:5]

    async def _fetch_goals(self, user_id: str):
        result = await self.session.execute(
            select(Goal).where(Goal.owner_id == user_id, Goal.is_active == True).order_by(Goal.created_at.desc())
        )
        return result.scalars().all()

    async def _fetch_tasks(self):
        result = await self.session.execute(
            select(Task).order_by(Task.created_at.desc()).limit(200)
        )
        return result.scalars().all()

    async def _fetch_agents(self):
        result = await self.session.execute(
            select(Agent).order_by(Agent.agent_type).limit(50)
        )
        return result.scalars().all()

    async def _fetch_memories(self, user_id: str):
        result = await self.session.execute(
            select(MemoryStore).where(MemoryStore.user_id == user_id).order_by(MemoryStore.importance_score.desc()).limit(20)
        )
        return result.scalars().all()

    async def _fetch_reports(self):
        from app.models.report import Report
        result = await self.session.execute(
            select(Report).order_by(Report.created_at.desc()).limit(10)
        )
        return result.scalars().all()
