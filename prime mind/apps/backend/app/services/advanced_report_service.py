import logging
import uuid
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from google.adk.agents import Agent as AdkAgent
from google.genai import Client

from app.core.config import settings
from app.models.goal import Goal
from app.models.task import Task, TaskStatus
from app.models.evaluation import EvaluationResult
from app.agents.message_bus import message_bus

logger = logging.getLogger(__name__)

_client: Client | None = None


def _get_client() -> Client:
    global _client
    if _client is None:
        _client = Client(api_key=settings.GOOGLE_API_KEY)
    return _client


_ANALYST_SYSTEM = "You are a senior business analyst at PrimeMind AI. Generate data-driven analysis with specific insights, evidence, and recommendations."


async def _call_llm(prompt: str) -> str:
    response = _get_client().models.generate_content(
        model="gemini-2.0-flash",
        contents=[_ANALYST_SYSTEM, prompt],
    )
    return response.text.strip() if response and response.text else ""


def _build_context(goal, tasks=None, evals=None, timeline=None) -> str:
    parts = [f"Goal: {goal.title}", f"Description: {goal.description or '(none)'}",
             f"Status: {goal.status.value}", f"Progress: {goal.progress}%"]
    if tasks:
        completed = sum(1 for t in tasks if t.status == TaskStatus.COMPLETED)
        failed = sum(1 for t in tasks if t.status == TaskStatus.FAILED)
        parts.append(f"Tasks: {len(tasks)} total, {completed} completed, {failed} failed")
        parts.append("Task details:\n" + "\n".join(
            f"- {t.title} | agent={t.assigned_agent} | status={t.status.value} | progress={t.progress}" for t in tasks[:20]
        ))
    if evals:
        parts.append("Evaluations:\n" + "\n".join(f"- {e.metric.value}: {e.score:.2f}" for e in evals))
    if timeline:
        parts.append("Timeline:\n" + "\n".join(
            f"- {t['sender']}->{t['receiver']}: {t['task'][:60]}" for t in timeline[-15:]
        ))
    return "\n".join(parts)


class AdvancedReportService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def _load_goal(self, goal_id: str) -> Goal | None:
        goal_uuid = uuid.UUID(goal_id) if isinstance(goal_id, str) else goal_id
        result = await self.session.execute(select(Goal).where(Goal.id == goal_uuid))
        return result.scalar_one_or_none()

    async def _load_tasks(self, goal_id: str) -> list:
        goal_uuid = uuid.UUID(goal_id) if isinstance(goal_id, str) else goal_id
        result = await self.session.execute(select(Task).where(Task.goal_id == goal_uuid))
        return list(result.scalars().all())

    async def _load_evals(self, goal_id: str) -> list:
        goal_uuid = uuid.UUID(goal_id) if isinstance(goal_id, str) else goal_id
        result = await self.session.execute(select(EvaluationResult).where(EvaluationResult.goal_id == goal_uuid))
        return list(result.scalars().all())

    async def generate_swot(self, goal_id: str) -> dict:
        goal = await self._load_goal(goal_id)
        if not goal:
            return {"error": "Goal not found"}
        tasks = await self._load_tasks(goal_id)
        evals = await self._load_evals(goal_id)
        timeline = message_bus.get_workflow_timeline(goal_id)
        context = _build_context(goal, tasks, evals, timeline)

        prompt = f"""Based on this business goal execution data, generate a detailed SWOT analysis:

{context}

Provide output as JSON:
{{
  "title": "SWOT Analysis: {goal.title}",
  "generated_at": "...",
  "strengths": [{{"item": "...", "evidence": "..."}}],
  "weaknesses": [{{"item": "...", "evidence": "..."}}],
  "opportunities": [{{"item": "...", "evidence": "..."}}],
  "threats": [{{"item": "...", "evidence": "..."}}],
  "recommendations": ["..."],
  "confidence": 0.0-1.0
}}"""
        llm_result = await _call_llm(prompt)
        parsed = self._try_parse_json(llm_result)
        return parsed or {"title": f"SWOT Analysis: {goal.title}", "generated_at": datetime.now(timezone.utc).isoformat(),
                          "strengths": [], "weaknesses": [], "opportunities": [], "threats": [], "recommendations": [], "confidence": 0.5}

    async def generate_risk_matrix(self, goal_id: str) -> dict:
        goal = await self._load_goal(goal_id)
        if not goal:
            return {"error": "Goal not found"}
        tasks = await self._load_tasks(goal_id)
        timeline = message_bus.get_workflow_timeline(goal_id)
        failed = sum(1 for t in tasks if t.status == TaskStatus.FAILED)

        prompt = f"""Based on this business goal execution data, generate a detailed risk matrix:

Goal: {goal.title}
Status: {goal.status.value}
Progress: {goal.progress}%
Tasks: {len(tasks)} total, {failed} failed

Timeline:
{chr(10).join(f'- {t["sender"]}->{t["receiver"]}: {t["task"][:60]} ({t["status"]})' for t in (timeline or [])[-15:])}

Output as JSON:
{{
  "title": "Risk Matrix: {goal.title}",
  "generated_at": "...",
  "risks": [{{"risk": "...", "probability": "low|medium|high", "impact": "low|medium|high|critical", "mitigation": "...", "status": "..."}}],
  "overall_risk_level": "low|medium|high",
  "risk_score": 0.0-1.0,
  "confidence": 0.0-1.0
}}"""
        llm_result = await _call_llm(prompt)
        parsed = self._try_parse_json(llm_result)
        return parsed or {"title": f"Risk Matrix: {goal.title}", "generated_at": datetime.now(timezone.utc).isoformat(),
                          "risks": [], "overall_risk_level": "low", "risk_score": 0.0, "confidence": 0.5}

    async def generate_forecast(self, goal_id: str) -> dict:
        goal = await self._load_goal(goal_id)
        if not goal:
            return {"error": "Goal not found"}
        tasks = await self._load_tasks(goal_id)
        evals = await self._load_evals(goal_id)
        context = _build_context(goal, tasks, evals)

        prompt = f"""Based on this business goal execution data, generate a financial forecast:

{context}

Output as JSON:
{{
  "title": "Financial Forecast: {goal.title}",
  "generated_at": "...",
  "projections": {{"year_1": {{"investment": 0, "savings": 0, "roi": 0.0}}, "year_2": {{...}}, "year_3": {{...}}}},
  "kpis": {{"payback_period_months": 0, "irr": 0.0, "npv": 0, "margin_improvement": 0.0}},
  "assumptions": ["..."],
  "confidence": 0.0-1.0
}}"""
        llm_result = await _call_llm(prompt)
        parsed = self._try_parse_json(llm_result)
        return parsed or {"title": f"Financial Forecast: {goal.title}", "generated_at": datetime.now(timezone.utc).isoformat(),
                          "projections": {}, "kpis": {}, "assumptions": [], "confidence": 0.5}

    async def generate_decision_log(self, goal_id: str) -> dict:
        timeline = message_bus.get_workflow_timeline(goal_id)
        decisions = []
        for entry in timeline:
            if entry["status"] == "completed":
                decisions.append({
                    "timestamp": entry["timestamp"],
                    "agent": entry["sender"],
                    "action": entry["task"],
                    "confidence": entry["confidence"],
                })
        return {
            "title": "Decision Log",
            "goal_id": goal_id,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "total_decisions": len(decisions),
            "decisions": decisions,
        }

    async def generate_action_plan(self, goal_id: str) -> dict:
        goal = await self._load_goal(goal_id)
        if not goal:
            return {"error": "Goal not found"}
        tasks = await self._load_tasks(goal_id)
        context = _build_context(goal, tasks)

        prompt = f"""Based on this business goal execution data, generate an action plan with next steps:

{context}

Output as JSON:
{{
  "title": "Action Plan: {goal.title}",
  "generated_at": "...",
  "status": "{goal.status.value}",
  "progress": {goal.progress},
  "actions": [{{"task": "...", "agent": "...", "status": "...", "order": 0, "progress": 0.0}}],
  "next_steps": ["..."],
  "confidence": 0.0-1.0
}}"""
        llm_result = await _call_llm(prompt)
        parsed = self._try_parse_json(llm_result)
        if parsed:
            return parsed
        return {
            "title": f"Action Plan: {goal.title}", "generated_at": datetime.now(timezone.utc).isoformat(),
            "status": goal.status.value, "progress": goal.progress,
            "actions": [{"task": t.title, "agent": t.assigned_agent, "status": t.status.value, "order": t.execution_order, "progress": t.progress} for t in tasks],
            "next_steps": ["Review completed tasks for insights", "Store lessons in organizational memory", "Generate follow-up recommendations"],
        }

    async def generate_full_package(self, goal_id: str) -> dict:
        goal = await self._load_goal(goal_id)
        if not goal:
            return {"error": "Goal not found"}

        swot, risk, forecast, decisions, action_plan = await self._run_parallel(
            self.generate_swot(goal_id), self.generate_risk_matrix(goal_id),
            self.generate_forecast(goal_id), self.generate_decision_log(goal_id),
            self.generate_action_plan(goal_id),
        )

        context = _build_context(goal)
        summary_prompt = f"Generate a 2-3 paragraph executive summary for the following goal:\n\n{context}"
        summary_text = await _call_llm(summary_prompt)

        return {
            "package": "Complete Executive Package",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "executive_summary": summary_text or "Executive summary generated.",
            "swot_analysis": swot,
            "risk_matrix": risk,
            "financial_forecast": forecast,
            "decision_log": decisions,
            "action_plan": action_plan,
        }

    async def _run_parallel(self, *coros):
        import asyncio
        return await asyncio.gather(*coros)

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
