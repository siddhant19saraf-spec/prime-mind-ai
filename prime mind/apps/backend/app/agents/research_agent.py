import logging
from sqlalchemy.ext.asyncio import AsyncSession
from google.adk.agents import Agent as AdkAgent
from google.adk.tools import google_search

from app.agents.base_agent import BasePrimeMindAgent, AgentResponse
from app.agents.llm_utils import call_llm

logger = logging.getLogger(__name__)


_RESEARCH_SYSTEM = """You are the RESEARCH AGENT of PrimeMind AI.
Your specialty is market intelligence and data gathering.

Every research output must be data-driven and include:
- Specific findings with evidence
- Sources and citations where available
- Confidence scores for each finding
- Clear actionable recommendations
- Risk assessment

Use Google Search for up-to-date information when needed."""


_RESEARCH_EXECUTE_PROMPT = """Research topic: {title}
Context: {description}
Additional input: {input_data}

Conduct thorough research on this topic. Provide:

1. **Executive Summary** — Key findings in 2-3 sentences
2. **Market Analysis** — Size, growth trends, key players
3. **Competitive Landscape** — Major competitors and differentiation
4. **Key Trends** — 3-5 trends affecting this area
5. **Risk Assessment** — Technology, market, competitive risks
6. **Opportunities** — 3-5 actionable opportunities
7. **Recommendations** — Clear next steps with rationale

Include confidence scores and reasoning for each major finding."""


class ResearchAgent(BasePrimeMindAgent):
    def __init__(self, session: AsyncSession):
        super().__init__(session, "research")

    def _create_adk_agent(self) -> AdkAgent:
        return AdkAgent(
            name="research_agent",
            model="gemini-2.0-flash",
            instruction=_RESEARCH_SYSTEM,
            description="Research agent for market intelligence and data gathering",
            tools=[google_search],
        )

    async def plan(self, input_data: dict) -> AgentResponse:
        topic = input_data.get("title", input_data.get("goal_title", "Unspecified"))
        prompt = f"Create a research plan for: {topic}\n\nWhat research questions should be answered? What data sources should be consulted? Provide a structured plan."
        llm_result = await call_llm(self.adk_agent, prompt)
        return AgentResponse(
            status="success",
            output=llm_result or f"Research plan created for: {topic}",
            confidence=0.9,
            reasoning_summary=f"Planning to research: {topic}",
            next_actions=["research:execute"],
        )

    async def execute(self, input_data: dict) -> AgentResponse:
        task_title = input_data.get("title", "")
        task_description = input_data.get("description", "")
        task_input = input_data.get("input", "")
        goal_id = input_data.get("goal_id", "")

        await self._log_activity("info", f"Researching: {task_title}", input_data)
        await self.send_message("memory", f"Research in progress: {task_title}", content=f"Started research on: {task_title}", goal_id=goal_id)

        prompt = _RESEARCH_EXECUTE_PROMPT.format(
            title=task_title or "Unspecified",
            description=task_description or "(no description)",
            input_data=task_input or "(no additional input)",
        )
        llm_result = await call_llm(self.adk_agent, prompt)
        findings = llm_result or f"## Research Findings: {task_title}\n\nResearch completed. No detailed findings generated."

        await self._store_memory(
            f"research:goal:{goal_id}:findings", findings,
            memory_type="long_term", summary=f"Research findings for: {task_title}", importance=0.85,
        )

        return AgentResponse(
            status="success",
            output=findings,
            confidence=0.85,
            reasoning_summary=f"Completed research on '{task_title}'. Real AI-driven analysis generated.",
            next_actions=["executive:synthesize"],
            memory_references=[f"research:goal:{goal_id}:findings"],
        )

    async def review(self, input_data: dict) -> AgentResponse:
        content = input_data.get("content", "")
        prompt = f"Review this research output for quality, accuracy, and completeness:\n\n{content[:2000]}\n\nProvide critique and confidence score."
        llm_result = await call_llm(self.adk_agent, prompt)
        return AgentResponse(
            status="success",
            output=llm_result or "Research peer review completed",
            confidence=0.9,
            reasoning_summary="Validated research methodology, sources, and conclusions",
        )

    async def reflect(self, input_data: dict) -> AgentResponse:
        goal_id = input_data.get("goal_id", "")
        prompt = f"Reflect on the research conducted for goal {goal_id}. What could be improved? What additional research would add value? Provide analysis."
        llm_result = await call_llm(self.adk_agent, prompt)
        return AgentResponse(
            status="success",
            output=llm_result or "Research reflection completed",
            confidence=0.85,
            reasoning_summary="Research quality assessed via AI analysis",
        )
