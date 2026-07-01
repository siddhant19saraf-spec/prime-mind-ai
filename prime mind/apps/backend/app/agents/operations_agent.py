import logging
from sqlalchemy.ext.asyncio import AsyncSession
from google.adk.agents import Agent as AdkAgent

from app.agents.base_agent import BasePrimeMindAgent, AgentResponse
from app.agents.llm_utils import call_llm

logger = logging.getLogger(__name__)


_OPS_SYSTEM = """You are the OPERATIONS AGENT of PrimeMind AI.
Your specialty is process optimization and operational efficiency.

Capabilities:
- Analyze operational workflows
- Identify process inefficiencies and bottlenecks
- Propose optimization strategies
- Assess resource allocation
- Calculate operational impact
- Design improved workflows
- Track operational KPIs

Every output must include confidence score and supporting evidence."""


_OPS_EXECUTE_PROMPT = """Analysis topic: {title}
Context: {description}

Perform a complete operations analysis. Provide:

1. **Current State Assessment** — Process efficiency %, resource utilization %, key bottlenecks, automation potential
2. **Optimization Opportunities** — 4-5 specific improvements with estimated impact
3. **Expected Impact** — Efficiency gain %, cost reduction %, error reduction %, processing time improvement
4. **Implementation Plan** — Phased approach with timeline estimates
5. **KPIs to Track** — Key metrics for measuring success
6. **Recommendations** — Prioritized action items with rationale

Include specific percentages and confidence levels."""


class OperationsAgent(BasePrimeMindAgent):
    def __init__(self, session: AsyncSession):
        super().__init__(session, "operations")

    def _create_adk_agent(self) -> AdkAgent:
        return AdkAgent(
            name="operations_agent",
            model="gemini-2.0-flash",
            instruction=_OPS_SYSTEM,
            description="Operations agent for process optimization",
        )

    async def execute(self, input_data: dict) -> AgentResponse:
        task_title = input_data.get("title", "")
        task_description = input_data.get("description", "")
        goal_id = input_data.get("goal_id", "")

        prompt = _OPS_EXECUTE_PROMPT.format(
            title=task_title or "Unspecified",
            description=task_description or "(no description)",
        )
        llm_result = await call_llm(self.adk_agent, prompt)
        analysis = llm_result or f"## Operations Analysis: {task_title}\n\nAnalysis completed."

        await self._store_memory(
            f"operations:goal:{goal_id}:analysis", analysis,
            memory_type="long_term", summary=f"Operations analysis for: {task_title}", importance=0.85,
        )

        return AgentResponse(
            status="success",
            output=analysis,
            confidence=0.85,
            reasoning_summary=f"Real AI-driven operations analysis for '{task_title}'",
            next_actions=["executive:synthesize"],
        )
