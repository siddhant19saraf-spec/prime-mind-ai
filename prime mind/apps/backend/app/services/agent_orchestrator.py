import json
import logging
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.agent import Agent, AgentStatus
from app.models.task import Task, TaskStatus
from app.models.goal import Goal, GoalStatus
from app.agents.executive_agent import ExecutiveAgent
from app.agents.planner_agent import PlannerAgent
from app.agents.research_agent import ResearchAgent
from app.agents.finance_agent import FinanceAgent
from app.agents.operations_agent import OperationsAgent
from app.agents.evaluation_agent import EvaluationAgent
from app.agents.reporting_agent import ReportingAgent
from app.agents.memory_agent import MemoryAgent
from app.agents.message_bus import AgentMessage, message_bus
from app.agents.consensus_engine import ConsensusEngine
from app.schemas.agent import AgentMessage as AgentMessageSchema

logger = logging.getLogger(__name__)


class AgentOrchestrator:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.agents = {
            "executive": ExecutiveAgent(session),
            "planner": PlannerAgent(session),
            "research": ResearchAgent(session),
            "finance": FinanceAgent(session),
            "operations": OperationsAgent(session),
            "evaluation": EvaluationAgent(session),
            "reporting": ReportingAgent(session),
            "memory": MemoryAgent(session),
        }
        self.consensus = ConsensusEngine()
        self._register_bus_callbacks()

    def _register_bus_callbacks(self):
        async def log_message(msg: AgentMessage):
            logger.info(
                f"[Bus] {msg.sender} -> {msg.receiver}: {msg.task[:60]} "
                f"(confidence={msg.confidence})"
            )
        message_bus.on_message(log_message)

    async def route_message(self, message: AgentMessageSchema) -> dict:
        target = self.agents.get(message.to_agent)
        if not target:
            msg = AgentMessage(
                sender="orchestrator",
                receiver=message.from_agent,
                task=f"Agent '{message.to_agent}' not found",
                status="error",
                content=f"No agent registered as '{message.to_agent}'",
                goal_id=str(message.goal_id) if message.goal_id else "",
            )
            await message_bus.send(msg)
            return {"status": "error", "message": f"Agent '{message.to_agent}' not found"}

        result = await target.process({
            "type": message.message_type,
            "content": message.content,
            "goal_id": str(message.goal_id) if message.goal_id else None,
            "task_id": str(message.task_id) if message.task_id else None,
            "metadata": message.metadata or {},
            "from_agent": message.from_agent,
        })

        bus_msg = AgentMessage(
            sender=message.to_agent,
            receiver=message.from_agent,
            task=message.message_type,
            status=result.get("status", "completed"),
            confidence=result.get("confidence", 0.8),
            content=result.get("output", ""),
            goal_id=str(message.goal_id) if message.goal_id else "",
        )
        await message_bus.send(bus_msg)
        return result

    async def execute_goal(self, goal_id: str, user_id: str) -> dict:
        result = await self.session.execute(select(Goal).where(Goal.id == uuid.UUID(goal_id)))
        goal = result.scalar_one_or_none()
        if not goal:
            return {"status": "error", "message": "Goal not found"}

        logger.info(f"Starting autonomous execution for goal: {goal.title}")

        await message_bus.send(AgentMessage(
            sender="orchestrator", receiver="executive",
            task=f"Starting goal: {goal.title}", goal_id=goal_id,
            status="initiated", confidence=1.0,
        ))

        goal.status = GoalStatus.PLANNING
        goal.progress = 5.0
        await self.session.flush()

        exec_result = await self.agents["executive"].process({
            "type": "plan",
            "goal_id": goal_id,
            "goal_title": goal.title,
            "goal_description": goal.description or "",
        })

        plan_result = await self.agents["planner"].process({
            "type": "execute",
            "goal_id": goal_id,
            "title": goal.title,
            "description": goal.description or "",
        })

        dag_data = None
        if plan_result.get("status") == "success":
            metadata = plan_result.get("metadata", {})
            dag_tasks = metadata.get("tasks", [])

            if dag_tasks:
                goal.execution_plan = json.dumps(dag_tasks)
                goal.status = GoalStatus.IN_PROGRESS
                goal.progress = 15.0
                await self.session.flush()

                for task_data in dag_tasks:
                    deps = task_data.get("dependencies", [])
                    clean_deps = [d for d in deps if d] if isinstance(deps, list) else None

                    task = Task(
                        goal_id=goal.id,
                        title=task_data.get("title", ""),
                        description=task_data.get("description", ""),
                        task_type=task_data.get("type", "execution"),
                        assigned_agent=task_data.get("assigned_agent", "research"),
                        status=TaskStatus.PENDING,
                        execution_order=task_data.get("order", 0),
                        dependencies=clean_deps,
                        input_data=task_data.get("input"),
                    )
                    self.session.add(task)

                await self.session.flush()

                exec_result = await self._execute_dag(goal_id, user_id, dag_tasks)
            else:
                exec_result = await self._execute_linear(goal_id, user_id)
        else:
            exec_result = await self._execute_linear(goal_id, user_id)

        goal_db = await self.session.execute(select(Goal).where(Goal.id == uuid.UUID(goal_id)))
        goal = goal_db.scalar_one_or_none()
        if goal and exec_result.get("status") == "success":
            goal.status = GoalStatus.COMPLETED
            goal.progress = 100.0
            await self.session.flush()

        await message_bus.send(AgentMessage(
            sender="orchestrator", receiver="executive",
            task=f"Goal completed: {goal.title if goal else 'unknown'}",
            goal_id=goal_id, status="completed",
            confidence=exec_result.get("confidence", 0.9),
        ))

        return exec_result

    async def _execute_dag(self, goal_id: str, user_id: str, dag_tasks: list) -> dict:
        all_completed = []
        all_failed = []

        db_result = await self.session.execute(
            select(Task).where(Task.goal_id == uuid.UUID(goal_id)).order_by(Task.execution_order)
        )
        all_db_tasks = {t.title: t for t in db_result.scalars().all()}

        db_active_agents = await self.session.execute(
            select(Agent).where(Agent.is_active == True)
        )
        agent_map = {a.agent_type.value: a for a in db_active_agents.scalars().all()}

        sequential_order = []
        for t in dag_tasks:
            pg = t.get("parallel_group")
            if pg:
                order = int(pg) if isinstance(pg, (int, str)) and str(pg).isdigit() else 0
            else:
                order = t.get("order", 0)
            pair = next((p for p in sequential_order if p[0] == order), None)
            if pair:
                pair[1].append(t)
            else:
                sequential_order.append((order, [t]))

        for _order, task_list in sorted(sequential_order):
            for task_data in task_list:
                task = all_db_tasks.get(task_data.get("title", ""))
                if not task or task.status != TaskStatus.PENDING:
                    continue

                deps_met = True
                if task.dependencies:
                    deps_met = all(
                        all_db_tasks.get(d) and all_db_tasks[d].status == TaskStatus.COMPLETED
                        for d in task.dependencies
                    )

                if not deps_met:
                    continue

                task.status = TaskStatus.IN_PROGRESS
                task.progress = 0.3
                await self.session.flush()

                await message_bus.send(AgentMessage(
                    sender="orchestrator", receiver=task.assigned_agent or "research",
                    task=f"Executing: {task.title}", goal_id=goal_id,
                    status="in_progress", confidence=0.9,
                ))

                agent = self.agents.get(task.assigned_agent or "research")
                if agent:
                    agent_result = await agent.process({
                        "type": "execute",
                        "task_id": str(task.id),
                        "title": task.title,
                        "description": task.description or "",
                        "input": task.input_data or "",
                        "goal_id": goal_id,
                        "user_id": user_id,
                    })

                    task.output_data = agent_result.get("output", "")
                    task.status = TaskStatus.COMPLETED if agent_result.get("status") == "success" else TaskStatus.FAILED
                    task.progress = 1.0 if agent_result.get("status") == "success" else 0.0

                    agent_model = agent_map.get(task.assigned_agent or "")
                    if agent_model:
                        agent_model.total_tasks += 1
                        if task.status == TaskStatus.COMPLETED:
                            agent_model.successful_tasks += 1
                        else:
                            agent_model.failed_tasks += 1

                    await self.session.flush()

                    if task.status == TaskStatus.COMPLETED:
                        all_completed.append(task)
                    else:
                        all_failed.append(task)
                        retry = task_data.get("retry_on_fail", False)
                        max_retries = task_data.get("max_retries", 1)
                        if retry:
                            for attempt in range(max_retries):
                                logger.info(f"Retrying task '{task.title}' (attempt {attempt + 2})")
                                task.status = TaskStatus.IN_PROGRESS
                                await self.session.flush()
                                retry_result = await agent.process({
                                    "type": "execute",
                                    "task_id": str(task.id),
                                    "title": task.title,
                                    "description": task.description or "",
                                    "input": task.input_data or "",
                                    "goal_id": goal_id,
                                    "user_id": user_id,
                                    "retry": True,
                                    "attempt": attempt + 1,
                                })
                                if retry_result.get("status") == "success":
                                    task.status = TaskStatus.COMPLETED
                                    task.progress = 1.0
                                    task.output_data = retry_result.get("output", "")
                                    all_completed.append(task)
                                    if task in all_failed:
                                        all_failed.remove(task)
                                    await self.session.flush()
                                    break
                                else:
                                    task.status = TaskStatus.FAILED
                                    await self.session.flush()

                    await message_bus.send(AgentMessage(
                        sender=task.assigned_agent or "research",
                        receiver="orchestrator",
                        task=f"Completed: {task.title}", goal_id=goal_id,
                        status=task.status.value,
                        confidence=0.85 if task.status == TaskStatus.COMPLETED else 0.3,
                    ))

        return await self._finalize_goal(goal_id, user_id, all_completed, all_failed)

    async def _execute_linear(self, goal_id: str, user_id: str) -> dict:
        result = await self.session.execute(
            select(Task).where(Task.goal_id == uuid.UUID(goal_id)).order_by(Task.execution_order)
        )
        tasks = result.scalars().all()

        completed = []
        failed = []

        for task in tasks:
            if task.status != TaskStatus.PENDING:
                continue

            agent = self.agents.get(task.assigned_agent or "research")
            if not agent:
                continue

            task.status = TaskStatus.IN_PROGRESS
            await self.session.flush()

            agent_result = await agent.process({
                "type": "execute",
                "task_id": str(task.id),
                "title": task.title,
                "description": task.description or "",
                "input": task.input_data or "",
                "goal_id": goal_id,
                "user_id": user_id,
            })

            task.output_data = agent_result.get("output", "")
            task.status = TaskStatus.COMPLETED if agent_result.get("status") == "success" else TaskStatus.FAILED
            task.progress = 1.0 if agent_result.get("status") == "success" else 0.0

            if task.status == TaskStatus.COMPLETED:
                completed.append(task)
            else:
                failed.append(task)

            await self.session.flush()

        return await self._finalize_goal(goal_id, user_id, completed, failed)

    async def _finalize_goal(self, goal_id: str, user_id: str, completed: list, failed: list) -> dict:
        evaluation = await self.agents["evaluation"].process({
            "type": "evaluate_goal", "goal_id": goal_id,
        })
        await self.agents["memory"].process({
            "type": "store_goal_memory", "goal_id": goal_id, "user_id": user_id,
        })
        report = await self.agents["reporting"].process({
            "type": "generate_report", "goal_id": goal_id, "user_id": user_id,
        })
        return {
            "status": "success" if not failed else "partial",
            "goal_id": goal_id,
            "completed": len(completed),
            "failed": len(failed),
            "evaluation": evaluation,
            "report": report,
        }
