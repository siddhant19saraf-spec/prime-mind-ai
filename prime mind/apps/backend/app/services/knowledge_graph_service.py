import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.goal import Goal
from app.models.task import Task
from app.models.agent import Agent
from app.models.memory import MemoryStore
from app.models.knowledge import KnowledgeEntity
from app.models.report import Report

logger = logging.getLogger(__name__)


class KnowledgeGraphService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_graph(self, filters: dict = None) -> dict:
        filters = filters or {}
        nodes = []
        edges = []

        goals = await self._fetch_goals(filters)
        goal_ids = [g.id for g in goals]

        tasks_by_goal: dict[str, list] = {}
        reports_by_goal: dict[str, list] = {}
        knowledge_by_goal: dict[str, list] = {}

        if goal_ids:
            tasks_result = await self.session.execute(
                select(Task).where(Task.goal_id.in_(goal_ids))
            )
            for t in tasks_result.scalars().all():
                tasks_by_goal.setdefault(str(t.goal_id), []).append(t)

            reports_result = await self.session.execute(
                select(Report).where(Report.goal_id.in_(goal_ids))
            )
            for r in reports_result.scalars().all():
                reports_by_goal.setdefault(str(r.goal_id), []).append(r)

            knowledge_result = await self.session.execute(
                select(KnowledgeEntity).where(KnowledgeEntity.goal_id.in_(goal_ids))
            )
            for k in knowledge_result.scalars().all():
                knowledge_by_goal.setdefault(str(k.goal_id), []).append(k)

        for g in goals:
            node_id = f"goal:{g.id}"
            nodes.append({
                "id": node_id,
                "type": "goal",
                "label": g.title[:50],
                "status": g.status.value,
                "progress": g.progress,
                "group": "goals",
            })

            for t in tasks_by_goal.get(str(g.id), []):
                task_id = f"task:{t.id}"
                nodes.append({
                    "id": task_id,
                    "type": "task",
                    "label": t.title[:50],
                    "status": t.status.value,
                    "agent": t.assigned_agent,
                    "group": "tasks",
                })
                edges.append({
                    "source": node_id,
                    "target": task_id,
                    "label": "has_task",
                    "type": "owns",
                })
                if t.dependencies:
                    for dep_id in t.dependencies:
                        if dep_id:
                            edges.append({
                                "source": f"task:{dep_id}",
                                "target": task_id,
                                "label": "depends_on",
                                "type": "depends_on",
                            })

            for r in reports_by_goal.get(str(g.id), []):
                report_id = f"report:{r.id}"
                nodes.append({
                    "id": report_id,
                    "type": "report",
                    "label": r.title[:50],
                    "report_type": r.report_type.value if hasattr(r.report_type, 'value') else str(r.report_type),
                    "group": "reports",
                })
                edges.append({
                    "source": node_id,
                    "target": report_id,
                    "label": "generated",
                    "type": "generated",
                })

            for k in knowledge_by_goal.get(str(g.id), []):
                kid = f"knowledge:{k.id}"
                nodes.append({
                    "id": kid,
                    "type": "knowledge",
                    "label": k.title[:50],
                    "group": "knowledge",
                })
                edges.append({
                    "source": node_id,
                    "target": kid,
                    "label": "produced",
                    "type": "generated",
                })

        agents_result = await self.session.execute(select(Agent))
        agents = agents_result.scalars().all()
        for a in agents:
            agent_id = f"agent:{a.agent_type.value}"
            if not any(n["id"] == agent_id for n in nodes):
                nodes.append({
                    "id": agent_id,
                    "type": "agent",
                    "label": a.name,
                    "agent_type": a.agent_type.value,
                    "status": a.status.value,
                    "group": "agents",
                })

        return {"nodes": nodes, "edges": edges}

    async def get_graph_for_goal(self, goal_id: str) -> dict:
        return await self.get_graph({"goal_id": goal_id})

    async def get_full_graph(self) -> dict:
        return await self.get_graph()

    async def get_timeline(self, goal_id: str) -> list[dict]:
        from app.agents.message_bus import message_bus
        return message_bus.get_workflow_timeline(goal_id)

    async def _fetch_goals(self, filters: dict):
        query = select(Goal).where(Goal.is_active == True)
        if filters.get("goal_id"):
            query = query.where(Goal.id == filters["goal_id"])
        if filters.get("status"):
            query = query.where(Goal.status == filters["status"])
        query = query.order_by(Goal.created_at.desc()).limit(50)
        result = await self.session.execute(query)
        return result.scalars().all()
