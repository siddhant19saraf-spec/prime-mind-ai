import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from google.adk.agents import Agent as AdkAgent

from app.agents.base_agent import BasePrimeMindAgent, AgentResponse
from app.agents.llm_utils import call_llm
from app.agents.message_bus import message_bus
from app.models.goal import Goal, GoalStatus
from app.models.task import Task, TaskStatus

logger = logging.getLogger(__name__)


_EXEC_SYSTEM = """You are the EXECUTIVE AGENT (CEO) of PrimeMind AI.

You receive business objectives and must:
1. Analyze the goal — understand its scope, constraints, and success criteria
2. Define clear milestones and assign owners
3. Review outputs from other agents for quality and consistency
4. Identify risks, gaps, or contradictions in agent work
5. Approve or reject final deliverables
6. Produce executive summaries for stakeholders

Be decisive, specific, and provide confidence scores and reasoning for every decision."""


_EXEC_PLAN_PROMPT = """Goal title: {title}
Goal description: {description}

Analyze this business goal. Provide:

1. **Goal Understanding** — What is the core objective? What constitutes success?
2. **Key Milestones** — 3-5 major phases needed
3. **Risks** — Key risks to monitor
4. **Agents Required** — Which specialist agents should be involved and why

Output as JSON:
{{
  "understanding": "...",
  "success_criteria": ["..."],
  "milestones": [{{"name": "...", "description": "..."}}],
  "risks": [{{"risk": "...", "severity": "low|medium|high"}}],
  "assigned_agents": ["planner", "research", ...],
  "confidence": 0.0-1.0,
  "reasoning": "..."
}}"""


_EXEC_REVIEW_PROMPT = """Goal: {title}
Progress: {progress}%
Completed tasks: {completed}/{total}
Failed tasks: {failed}

Message bus timeline entries (last 10):
{timeline}

Review this goal's execution. Provide:

1. **Execution Assessment** — Is execution on track? Are there blockers?
2. **Inconsistencies** — Any contradictions or quality issues in agent outputs?
3. **Decision** — Approve, conditionally approve, or reject
4. **Next Actions** — What should happen next

Output as JSON:
{{
  "assessment": "...",
  "inconsistencies": ["..."],
  "decision": "approved|conditional|rejected",
  "next_actions": ["..."],
  "confidence": 0.0-1.0,
  "reasoning": "..."
}}"""


_EXEC_REFLECT_PROMPT = """Goal: {title}
Final status: {status}
Progress: {progress}%
Completed tasks: {completed}/{total}
Failed tasks: {failed}

Agent timeline entries:
{timeline}

Perform post-execution reflection. Answer:
1. What went well?
2. What could be improved?
3. What lessons should be stored in organizational memory?
4. What follow-up actions are recommended?

Output as JSON:
{{
  "successes": ["..."],
  "improvements": ["..."],
  "lessons": ["..."],
  "follow_up": ["..."],
  "confidence": 0.0-1.0,
  "reasoning": "..."
}}"""


_EXEC_SUMMARY_PROMPT = """Goal: {title}
Description: {description}
Status: {status}
Progress: {progress}%

Completed tasks: {completed}/{total}
Failed tasks: {failed}

Agent timeline:
{timeline}

Evaluation results:
{evaluations}

Generate a complete executive summary covering:
1. Executive overview
2. Key achievements
3. Challenges and risks
4. Performance metrics
5. Strategic recommendations
6. Next steps"""


class ExecutiveAgent(BasePrimeMindAgent):
    def __init__(self, session: AsyncSession):
        super().__init__(session, "executive")

    def _create_adk_agent(self) -> AdkAgent:
        return AdkAgent(
            name="executive_agent",
            model="gemini-2.0-flash",
            instruction=_EXEC_SYSTEM,
            description="Executive agent (CEO) that orchestrates the entire AI workforce",
        )

    async def plan(self, input_data: dict) -> AgentResponse:
        goal_id = input_data.get("goal_id", "")
        title = input_data.get("goal_title", "Unknown")
        desc = input_data.get("goal_description", "")

        prompt = _EXEC_PLAN_PROMPT.format(title=title, description=desc or "(none provided)")
        result = await call_llm(self.adk_agent, prompt)
        parsed = self._try_parse_json(result)

        await self.send_message("planner", f"Create execution plan for: {title}", content=desc, goal_id=goal_id)

        return AgentResponse(
            status="success",
            output=result,
            confidence=parsed.get("confidence", 0.85) if parsed else 0.85,
            reasoning_summary=parsed.get("reasoning", parsed.get("understanding", "")) if parsed else result[:200],
            next_actions=["await:planner"],
            metadata={
                "goal_id": goal_id,
                "milestones": [m["name"] for m in parsed.get("milestones", [])] if parsed else [],
                "agents_assigned": parsed.get("assigned_agents", []) if parsed else [],
            },
        )

    async def execute(self, input_data: dict) -> AgentResponse:
        goal_id = input_data.get("goal_id", "")
        goal_title = input_data.get("title", "")

        result = await self.session.execute(select(Goal).where(Goal.id == goal_id))
        goal = result.scalar_one_or_none()
        if not goal:
            return AgentResponse(status="error", output="Goal not found", confidence=0.0)

        goal.status = GoalStatus.IN_PROGRESS
        goal.progress = 10.0
        await self.session.flush()

        await self._store_memory(
            f"executive:goal:{goal_id}:started",
            f"CEO initiated execution of goal: {goal_title}",
            memory_type="long_term", summary=f"Started goal: {goal_title}", importance=0.9,
        )

        return AgentResponse(
            status="success",
            output=f"CEO initiated execution: {goal_title}",
            confidence=0.95,
            reasoning_summary=f"Goal '{goal_title}' execution initiated. Monitoring all agent activities.",
            next_actions=["await:planner", "await:research", "await:finance"],
        )

    async def review(self, input_data: dict) -> AgentResponse:
        goal_id = input_data.get("goal_id", "")
        title = input_data.get("title", "")

        result = await self.session.execute(select(Goal).where(Goal.id == goal_id))
        goal = result.scalar_one_or_none()
        if not goal:
            return AgentResponse(status="error", output="Goal not found", confidence=0.0)

        tasks_result = await self.session.execute(select(Task).where(Task.goal_id == goal_id))
        tasks = tasks_result.scalars().all()
        total = len(tasks)
        completed = sum(1 for t in tasks if t.status == TaskStatus.COMPLETED)
        failed = sum(1 for t in tasks if t.status == TaskStatus.FAILED)
        timeline = message_bus.get_workflow_timeline(goal_id)
        timeline_str = "\n".join(
            f"- {t['sender']}->{t['receiver']}: {t['task'][:80]} ({t['status']})"
            for t in timeline[-10:]
        )

        prompt = _EXEC_REVIEW_PROMPT.format(
            title=title or goal.title, progress=goal.progress or 0,
            completed=completed, total=total, failed=failed, timeline=timeline_str or "(none)",
        )
        llm_result = await call_llm(self.adk_agent, prompt)
        parsed = self._try_parse_json(llm_result)

        approval = parsed.get("decision", "conditional") if parsed else ("approved" if failed == 0 else "conditional")
        summary = (
            f"Executive review of '{goal.title}': {completed}/{total} tasks completed, {failed} failed. "
            f"Decision: {approval}. {parsed.get('assessment', '') if parsed else ''}"
        )

        await self._store_memory(
            f"executive:goal:{goal_id}:review", summary,
            memory_type="long_term", summary=f"Reviewed goal: {goal.title}", importance=0.85,
        )

        return AgentResponse(
            status="success",
            output=llm_result,
            confidence=parsed.get("confidence", 0.9 if failed == 0 else 0.7) if parsed else (0.9 if failed == 0 else 0.7),
            reasoning_summary=summary,
            next_actions=["reporting:generate_report"] if approval == "approved" else ["operations:retry_failed"],
            metadata={"approval": approval, "completed": completed, "total": total, "failed": failed},
        )

    async def reflect(self, input_data: dict) -> AgentResponse:
        goal_id = input_data.get("goal_id", "")
        title = input_data.get("title", "")

        result = await self.session.execute(select(Goal).where(Goal.id == goal_id))
        goal = result.scalar_one_or_none()
        if not goal:
            return AgentResponse(status="error", output="Goal not found", confidence=0.0)

        tasks_result = await self.session.execute(select(Task).where(Task.goal_id == goal_id))
        tasks = tasks_result.scalars().all()
        completed = sum(1 for t in tasks if t.status == TaskStatus.COMPLETED)
        failed = sum(1 for t in tasks if t.status == TaskStatus.FAILED)
        timeline = message_bus.get_workflow_timeline(goal_id)
        timeline_str = "\n".join(
            f"- {t['sender']}->{t['receiver']}: {t['task'][:80]} ({t['status']})"
            for t in timeline[-20:]
        )

        prompt = _EXEC_REFLECT_PROMPT.format(
            title=title or goal.title, status=goal.status.value,
            progress=goal.progress or 0, completed=completed,
            total=len(tasks), failed=failed, timeline=timeline_str or "(none)",
        )
        llm_result = await call_llm(self.adk_agent, prompt)
        parsed = self._try_parse_json(llm_result)

        reflection = llm_result or (
            f"Executive reflection on '{goal.title}': Final status: {goal.status.value}, "
            f"Progress: {goal.progress}%, Agent interactions: {len(timeline)}"
        )

        await self._store_memory(
            f"executive:goal:{goal_id}:reflection", reflection,
            memory_type="long_term", summary=f"Reflection on goal: {goal.title}", importance=0.8,
        )

        return AgentResponse(
            status="success", output=reflection,
            confidence=parsed.get("confidence", 0.9) if parsed else 0.9,
            reasoning_summary=f"Post-execution reflection completed for '{goal.title}'",
            metadata={"lessons": parsed.get("lessons", []) if parsed else []},
        )

    async def _handle_custom(self, input_data: dict) -> AgentResponse:
        msg_type = input_data.get("type", "")
        if msg_type == "analyze_goal":
            return await self.plan(input_data)
        if msg_type == "coordinate_agents":
            await self.broadcast("coordination_sync", goal_id=input_data.get("goal_id", ""))
            return AgentResponse(status="success", output="All agents coordinated", confidence=0.9, reasoning_summary="Workforce synchronized")
        if msg_type == "approve_output":
            title = input_data.get("title", "output")
            prompt = f"Approve or reject the following output for goal '{input_data.get('goal_id', '')}':\n\n{input_data.get('content', '')}\n\nProvide decision and reasoning as JSON: {{'decision': 'approved|rejected', 'reasoning': '...', 'confidence': 0.0-1.0}}"
            llm_result = await call_llm(self.adk_agent, prompt)
            parsed = self._try_parse_json(llm_result)
            return AgentResponse(
                status="success", output=llm_result,
                confidence=parsed.get("confidence", 0.9) if parsed else 0.9,
                reasoning_summary=parsed.get("reasoning", f"Executive approval for {title}") if parsed else f"Executive approval for {title}",
            )
        if msg_type == "resolve_conflict":
            from app.agents.consensus_engine import consensus_engine
            history = consensus_engine.get_history(limit=10)
            history_str = "\n".join(f"- Topic: {h['topic'][:80]}, Chosen: {h['chosen_agent']}, Confidence: {h['confidence']:.2f}" for h in history)
            prompt = f"Review these past conflict resolutions and provide strategic guidance:\n\n{history_str}\n\nSummarize patterns and recommendations."
            llm_result = await call_llm(self.adk_agent, prompt)
            return AgentResponse(status="success", output=llm_result, confidence=0.85, reasoning_summary="Executive reviewed conflict history", metadata={"conflict_history": history})
        if msg_type == "generate_executive_summary":
            return await self._generate_summary(input_data.get("goal_id", ""))
        return AgentResponse(status="success", output=f"Executive agent processed: {msg_type}", confidence=0.85)

    async def _generate_summary(self, goal_id: str) -> AgentResponse:
        result = await self.session.execute(select(Goal).where(Goal.id == goal_id))
        goal = result.scalar_one_or_none()
        if not goal:
            return AgentResponse(status="error", output="Goal not found", confidence=0.0)

        tasks_result = await self.session.execute(select(Task).where(Task.goal_id == goal_id))
        tasks = tasks_result.scalars().all()
        completed = sum(1 for t in tasks if t.status == TaskStatus.COMPLETED)
        failed = sum(1 for t in tasks if t.status == TaskStatus.FAILED)
        timeline = message_bus.get_workflow_timeline(goal_id)
        timeline_str = "\n".join(f"- {t['sender']}->{t['receiver']}: {t['task'][:80]}" for t in timeline[-15:])

        from app.models.evaluation import EvaluationResult
        eval_result = await self.session.execute(select(EvaluationResult).where(EvaluationResult.goal_id == goal_id))
        evals = eval_result.scalars().all()
        eval_str = "\n".join(f"- {e.metric.value}: {e.score:.2f} {'PASS' if e.passed else 'FAIL'}" for e in evals) if evals else "(none)"

        prompt = _EXEC_SUMMARY_PROMPT.format(
            title=goal.title, description=goal.description or "(none)",
            status=goal.status.value, progress=goal.progress or 0,
            completed=completed, total=len(tasks), failed=failed,
            timeline=timeline_str or "(none)", evaluations=eval_str or "(none)",
        )
        llm_result = await call_llm(self.adk_agent, prompt)

        return AgentResponse(
            status="success", output=llm_result, confidence=0.9,
            reasoning_summary=f"Executive summary generated for '{goal.title}'",
        )

    def _try_parse_json(self, text: str) -> dict | None:
        import json
        if not text:
            return None
        try:
            start = text.index("{")
            end = text.rindex("}") + 1
            return json.loads(text[start:end])
        except (ValueError, json.JSONDecodeError):
            return None
