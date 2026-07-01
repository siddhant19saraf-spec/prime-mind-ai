import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from google.adk.agents import Agent as AdkAgent

from app.agents.base_agent import BasePrimeMindAgent, AgentResponse
from app.memory.enterprise_memory import EnterpriseMemory
from app.models.goal import Goal
from app.models.task import Task
from app.models.evaluation import EvaluationResult
from app.models.knowledge import KnowledgeEntity, KnowledgeType
from app.models.memory import MemoryStore, MemoryType

logger = logging.getLogger(__name__)


class MemoryAgent(BasePrimeMindAgent):
    def __init__(self, session: AsyncSession):
        super().__init__(session, "memory")

    def _create_adk_agent(self) -> AdkAgent:
        return AdkAgent(
            name="memory_agent",
            model="gemini-flash-latest",
            instruction="""You are the MEMORY AGENT of PrimeMind AI.
You are the organizational memory of the entire system.

YOUR ROLE:
- Store all important information from agent activities
- Maintain multiple memory types:
  * Working Memory: Current session context
  * Session Memory: Conversation history
  * Long-Term Memory: Persistent knowledge
  * Semantic Memory: Facts and concepts
  * Procedural Memory: Processes and workflows
  * Organizational Knowledge: Best practices
  * Lessons Learned: From outcomes
- Retrieve relevant information using semantic search
- Generate summaries of past activities
- Track patterns and insights over time
- Support continuous learning from outcomes
- Store rejected reasoning for audit

Every interaction is an opportunity to learn.""",
            description="Memory agent for knowledge storage and retrieval",
        )

    async def plan(self, input_data: dict) -> AgentResponse:
        goal_id = input_data.get("goal_id", "")
        return AgentResponse(
            status="success",
            output=f"Memory plan: Will store goal context, agent interactions, evaluations, and lessons for {goal_id}",
            confidence=0.95,
            reasoning_summary="Planning comprehensive memory storage across all memory types",
        )

    async def execute(self, input_data: dict) -> AgentResponse:
        goal_id = input_data.get("goal_id", "")
        user_id = input_data.get("user_id", "")
        await self._store_goal_memory_full(goal_id, user_id)
        return AgentResponse(
            status="success",
            output=f"All memories stored for goal {goal_id}",
            confidence=0.9,
            reasoning_summary="Goal memories persisted across all memory types",
            next_actions=["executive:reflect"],
        )

    async def review(self, input_data: dict) -> AgentResponse:
        query = input_data.get("query", "")
        if query:
            em = EnterpriseMemory(self.session)
            results = await em.hybrid_search(query, limit=5)
            return AgentResponse(
                status="success",
                output=f"Found {len(results)} relevant memories",
                confidence=0.85,
                reasoning_summary=f"Retrieved memories matching '{query}'",
                metadata={"results": results},
            )
        return AgentResponse(
            status="success", output="Memory review complete", confidence=0.9,
        )

    async def reflect(self, input_data: dict) -> AgentResponse:
        goal_id = input_data.get("goal_id", "")
        em = EnterpriseMemory(self.session)
        context = await em.recall_goal_context(goal_id) if goal_id else {}
        return AgentResponse(
            status="success",
            output=f"Memory reflection complete. {len(context.get('memories', []))} memories stored.",
            confidence=0.9,
            reasoning_summary="Knowledge base is well-populated with goal context",
        )

    async def handoff(self, input_data: dict) -> AgentResponse:
        target = input_data.get("handoff_target", "reporting")
        return AgentResponse(
            status="success",
            output=f"Memory context handed off to {target}",
            confidence=0.9,
            reasoning_summary=f"Providing memory context to {target} for report generation",
            next_actions=[f"await:{target}"],
        )

    async def _store_goal_memory_full(self, goal_id: str | None, user_id: str | None):
        if not goal_id:
            return

        result = await self.session.execute(select(Goal).where(Goal.id == goal_id))
        goal = result.scalar_one_or_none()
        if not goal:
            return

        tasks_result = await self.session.execute(select(Task).where(Task.goal_id == goal_id))
        tasks = tasks_result.scalars().all()

        evals_result = await self.session.execute(select(EvaluationResult).where(EvaluationResult.goal_id == goal_id))
        evals = evals_result.scalars().all()

        completed = sum(1 for t in tasks if t.status.value == "completed")
        total = len(tasks)
        failed = sum(1 for t in tasks if t.status.value == "failed")

        tasks_str = "\n".join(f"- {t.title}: {t.status.value}" for t in tasks[:20])
        evals_str = "\n".join(f"- {e.metric.value}: {e.score:.2f}" for e in evals) if evals else "(none)"

        from app.agents.llm_utils import call_llm_direct
        summary_prompt = f"""Goal: {goal.title}
Description: {goal.description or '(none)'}
Status: {goal.status.value}
Progress: {goal.progress}%
Tasks: {completed}/{total} completed, {failed} failed

Tasks:
{tasks_str}

Evaluations:
{evals_str}

Generate a concise knowledge summary (3-4 sentences) capturing:
1. What was achieved
2. Key lessons learned
3. Recommendations for similar future goals"""

        llm_summary = await call_llm_direct(
            "You are a knowledge management AI that creates concise, insightful summaries from business goal execution data.",
            summary_prompt,
        )
        smart_summary_text = llm_summary or f"Goal '{goal.title}' completed with {goal.progress}% progress. {completed}/{total} tasks completed."

        lesson_prompt = f"""From the following goal execution data, extract 3 specific lessons learned:

Goal: {goal.title}
Status: {goal.status.value}
Tasks: {completed}/{total} completed, {failed} failed

Tasks:
{tasks_str}

Evaluations:
{evals_str}

Output as JSON list:
[{{"lesson": "...", "outcome": "success|failure|insight", "recommendation": "..."}}]"""

        llm_lessons = await call_llm_direct(
            "You extract actionable lessons from business execution data.",
            lesson_prompt,
        )
        lessons = self._try_parse_json_list(llm_lessons) if llm_lessons else []

        em = EnterpriseMemory(self.session)

        await em.store_long_term(
            user_id, f"goal:{goal_id}:summary", smart_summary_text,
            summary=f"Business goal completed: {goal.title}", importance=0.9,
        )

        await em.store_semantic(
            f"goal:{goal_id}:metrics",
            f"Goal {goal.title}: {completed}/{total} tasks completed. Quality scores: {[{e.metric.value: e.score} for e in evals]}",
            tags=["metrics", "goal_performance"],
        )

        for lesson_data in lessons:
            lesson_content = f"Lesson: {lesson_data.get('lesson', '')}\nOutcome: {lesson_data.get('outcome', 'insight')}\nRecommendation: {lesson_data.get('recommendation', '')}"
            knowledge = KnowledgeEntity(
                goal_id=goal_id,
                title=f"Lesson: {lesson_data.get('lesson', '')[:80]}",
                content=lesson_content,
                knowledge_type=KnowledgeType.LEARNED,
                source="primemind_ai_workflow",
                tags=["lesson", "continuous_improvement", lesson_data.get('outcome', 'insight')],
                is_verified=True,
            )
            self.session.add(knowledge)

        main_lesson = (
            f"Goal: {goal.title}\n"
            f"Completed Tasks: {completed}/{total}\n"
            f"Progression: {goal.progress}%\n"
            f"Key Learning: {smart_summary_text}"
        )
        knowledge = KnowledgeEntity(
            goal_id=goal_id,
            title=f"Goal Achievement: {goal.title}",
            content=main_lesson,
            knowledge_type=KnowledgeType.LEARNED,
            source="primemind_ai_workflow",
            tags=["goal", "achievement", goal.status.value],
            is_verified=True,
        )
        self.session.add(knowledge)

        await self.session.flush()
        logger.info(f"[MemoryAgent] AI-enhanced memory stored for goal {goal_id}")

    def _try_parse_json_list(self, text: str) -> list:
        import json
        if not text:
            return []
        try:
            start = text.index("[")
            end = text.rindex("]") + 1
            return json.loads(text[start:end])
        except (ValueError, json.JSONDecodeError):
            return []

    async def _handle_custom(self, input_data: dict) -> AgentResponse:
        msg_type = input_data.get("type", "")
        em = EnterpriseMemory(self.session)

        if msg_type == "store_goal_memory":
            await self._store_goal_memory_full(
                input_data.get("goal_id"), input_data.get("user_id")
            )
            return AgentResponse(status="success", output="Goal memories stored", confidence=0.9)

        if msg_type == "store_conversation":
            await em.store(
                user_id=input_data.get("user_id"),
                memory_type="conversation",
                key=f"conversation:{input_data.get('session_id', 'unknown')}",
                content=input_data.get("content", ""),
                summary=input_data.get("summary"),
                session_id=input_data.get("session_id"),
            )
            return AgentResponse(status="success", output="Conversation stored", confidence=0.9)

        if msg_type == "retrieve":
            memories = await em.retrieve(input_data.get("query", ""), limit=10)
            return AgentResponse(status="success", output=f"Retrieved {len(memories)} memories", confidence=0.85, metadata={"memories": memories})

        if msg_type == "store_lesson":
            await em.store_lesson(
                user_id=input_data.get("user_id"),
                goal_id=input_data.get("goal_id", ""),
                lesson=input_data.get("lesson", ""),
                outcome=input_data.get("outcome", ""),
            )
            return AgentResponse(status="success", output="Lesson stored", confidence=0.9)

        if msg_type == "summarize":
            summary = await em.summarize_conversation(input_data.get("session_id", ""))
            return AgentResponse(status="success", output=summary, confidence=0.85)

        return AgentResponse(status="success", output="Memory operation completed", confidence=0.8)
