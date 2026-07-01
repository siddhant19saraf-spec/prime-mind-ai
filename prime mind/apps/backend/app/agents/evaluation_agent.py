import logging
from sqlalchemy.ext.asyncio import AsyncSession
from google.adk.agents import Agent as AdkAgent
from sqlalchemy import select

from app.agents.base_agent import BasePrimeMindAgent, AgentResponse
from app.agents.llm_utils import call_llm
from app.agents.message_bus import message_bus
from app.models.evaluation import EvaluationResult, EvaluationMetric
from app.models.goal import Goal
from app.models.task import Task

logger = logging.getLogger(__name__)


_EVAL_SYSTEM = """You are the EVALUATION AGENT of PrimeMind AI.
You are the quality gatekeeper.

Score outputs on these dimensions (0.0-1.0):
- **Accuracy**: Factual correctness and data quality
- **Consistency**: Internal coherence across all outputs
- **Completeness**: All aspects of the goal are addressed
- **Risk**: Quality of risk identification and mitigation
- **Business Impact**: Expected business value

Threshold: 0.7 — any score below triggers automatic revision request.

Provide specific evidence and reasoning for every score."""


_EVAL_PROMPT = """Goal: {title}
Description: {description}
Progress: {progress}%

Task completion: {completed}/{total} tasks done, {failed} failed

Task details:
{tasks}

Agent communication timeline:
{timeline}

Evaluate this goal's execution quality. For each dimension, provide:
- Score (0.0-1.0)
- Specific evidence from the data
- Whether it passes (>= 0.7)

Output as JSON:
{{
  "scores": {{
    "accuracy": {{"score": 0.0-1.0, "evidence": "...", "passed": true/false}},
    "consistency": {{"score": 0.0-1.0, "evidence": "...", "passed": true/false}},
    "completeness": {{"score": 0.0-1.0, "evidence": "...", "passed": true/false}},
    "risk": {{"score": 0.0-1.0, "evidence": "...", "passed": true/false}},
    "business_impact": {{"score": 0.0-1.0, "evidence": "...", "passed": true/false}}
  }},
  "overall": {{"average": 0.0-1.0, "passed": true/false, "needs_improvement": true/false}},
  "recommendations": ["..."],
  "reasoning": "..."
}}"""


class EvaluationAgent(BasePrimeMindAgent):
    def __init__(self, session: AsyncSession):
        super().__init__(session, "evaluation")

    def _create_adk_agent(self) -> AdkAgent:
        return AdkAgent(
            name="evaluation_agent",
            model="gemini-2.0-flash",
            instruction=_EVAL_SYSTEM,
            description="Evaluation agent that ensures quality across all outputs",
        )

    async def plan(self, input_data: dict) -> AgentResponse:
        prompt = f"Create an evaluation plan for: {input_data.get('goal_title', input_data.get('title', 'Unspecified'))}\n\nWhat dimensions should be evaluated? What thresholds are appropriate?"
        llm_result = await call_llm(self.adk_agent, prompt)
        return AgentResponse(
            status="success",
            output=llm_result or "Evaluation plan ready",
            confidence=0.95,
            reasoning_summary="Ready to evaluate all agent outputs on 5 quality dimensions",
        )

    async def execute(self, input_data: dict) -> AgentResponse:
        goal_id = input_data.get("goal_id", "")
        await self._log_activity("info", "Evaluating goal", {"goal_id": goal_id})
        return await self._evaluate_goal(goal_id)

    async def review(self, input_data: dict) -> AgentResponse:
        prompt = "Review the evaluation methodology. Is it comprehensive? Are thresholds appropriate? Provide critique."
        llm_result = await call_llm(self.adk_agent, prompt)
        return AgentResponse(
            status="success",
            output=llm_result or "Evaluation methodology review complete",
            confidence=0.95,
            reasoning_summary="Evaluation criteria reviewed via AI",
        )

    async def reflect(self, input_data: dict) -> AgentResponse:
        goal_id = input_data.get("goal_id", "")
        result = await self.session.execute(select(EvaluationResult).where(EvaluationResult.goal_id == goal_id))
        evals = result.scalars().all()
        scores = {e.metric.value: e.score for e in evals}
        scores_str = "\n".join(f"- {k}: {v:.2f}" for k, v in scores.items())
        prompt = f"Reflect on evaluation results for goal {goal_id}:\n\n{scores_str}\n\nWhat patterns emerge? What should be improved in future evaluations?"
        llm_result = await call_llm(self.adk_agent, prompt)
        return AgentResponse(
            status="success",
            output=llm_result or f"Reflection: {len(evals)} evaluations performed",
            confidence=0.9,
            reasoning_summary=f"Evaluation history analyzed via AI",
        )

    async def _evaluate_goal(self, goal_id: str | None) -> AgentResponse:
        if not goal_id:
            return AgentResponse(status="error", output="No goal_id provided", confidence=0.0)

        result = await self.session.execute(select(Goal).where(Goal.id == goal_id))
        goal = result.scalar_one_or_none()
        if not goal:
            return AgentResponse(status="error", output="Goal not found", confidence=0.0)

        tasks_result = await self.session.execute(select(Task).where(Task.goal_id == goal_id))
        tasks = tasks_result.scalars().all()
        total = len(tasks)
        completed = sum(1 for t in tasks if t.status.value == "completed")
        failed = sum(1 for t in tasks if t.status.value == "failed")

        tasks_str = "\n".join(
            f"- {t.title}: status={t.status.value}, agent={t.assigned_agent}, progress={t.progress}"
            for t in tasks[:20]
        ) if tasks else "(no tasks)"

        timeline = message_bus.get_workflow_timeline(goal_id)
        timeline_str = "\n".join(
            f"- {t['sender']}->{t['receiver']}: {t['task'][:60]} ({t['status']})"
            for t in timeline[-15:]
        ) if timeline else "(no timeline)"

        prompt = _EVAL_PROMPT.format(
            title=goal.title, description=goal.description or "(none)",
            progress=goal.progress or 0, completed=completed, total=total,
            failed=failed, tasks=tasks_str, timeline=timeline_str,
        )
        llm_result = await call_llm(self.adk_agent, prompt)
        parsed = self._try_parse_json(llm_result)

        if parsed and "scores" in parsed:
            saved_scores = {}
            for dim, data in parsed["scores"].items():
                metric_map = {
                    "accuracy": EvaluationMetric.ACCURACY,
                    "consistency": EvaluationMetric.COHERENCE,
                    "completeness": EvaluationMetric.COMPLETENESS,
                    "risk": EvaluationMetric.QUALITY,
                    "business_impact": EvaluationMetric.QUALITY,
                }
                metric = metric_map.get(dim, EvaluationMetric.QUALITY)
                score_val = data.get("score", 0.5)
                passed = data.get("passed", score_val >= 0.7)
                saved_scores[dim] = await self._save_eval(goal_id, metric, score_val, passed)
            avg_score = parsed.get("overall", {}).get("average",
                sum(s["score"] for s in saved_scores.values()) / len(saved_scores) if saved_scores else 0.5)
            all_passed = parsed.get("overall", {}).get("passed",
                all(s["passed"] for s in saved_scores.values()))
            needs_improvement = parsed.get("overall", {}).get("needs_improvement", avg_score < 0.7)
            recommendations = parsed.get("recommendations", [])
        else:
            accuracy = completed / max(total, 1)
            consistency = 1.0 - (failed / max(total, 1))
            completeness = (goal.progress or 0) / 100.0
            risk_score = 1.0 - (failed / max(total, 1))
            business_impact = min(accuracy + 0.1, 1.0)

            saved_scores = {
                "accuracy": await self._save_eval(goal_id, EvaluationMetric.ACCURACY, accuracy, accuracy >= 0.7),
                "consistency": await self._save_eval(goal_id, EvaluationMetric.COHERENCE, consistency, consistency >= 0.7),
                "completeness": await self._save_eval(goal_id, EvaluationMetric.COMPLETENESS, completeness, completeness >= 0.7),
                "risk": await self._save_eval(goal_id, EvaluationMetric.QUALITY, risk_score, risk_score >= 0.7),
                "business_impact": await self._save_eval(goal_id, EvaluationMetric.QUALITY, business_impact, business_impact >= 0.7),
            }
            avg_score = sum(s["score"] for s in saved_scores.values()) / len(saved_scores)
            all_passed = all(s["passed"] for s in saved_scores.values())
            needs_improvement = avg_score < 0.7
            recommendations = ["Review failed tasks and address root causes"] if needs_improvement else []

        result_text = f"## Evaluation Results: {goal.title}\n\n"
        if parsed and "scores" in parsed:
            result_text += llm_result
        else:
            for name, s in saved_scores.items():
                result_text += f"- **{name.title()}**: {s['score']:.2f} {'PASS' if s['passed'] else 'FAIL'}\n"
            result_text += f"\n**Average Score**: {avg_score:.2f}\n"
            result_text += f"**Overall**: {'PASSED' if all_passed else 'NEEDS IMPROVEMENT'}\n"
            if recommendations:
                result_text += "\n### Recommendations\n" + "\n".join(f"- {r}" for r in recommendations)

        return AgentResponse(
            status="success",
            output=result_text,
            confidence=avg_score,
            reasoning_summary=f"Evaluated goal '{goal.title}': avg score {avg_score:.2f}, {'passed' if all_passed else 'needs improvement'}",
            next_actions=["executive:review"] if all_passed else ["operations:improve"],
            metadata={
                "scores": {k: v["score"] for k, v in saved_scores.items()},
                "avg_score": avg_score,
                "passed": all_passed,
                "recommendations": recommendations,
            },
        )

    async def _save_eval(self, goal_id: str, metric: EvaluationMetric, score: float, passed: bool) -> dict:
        eval_record = EvaluationResult(
            goal_id=goal_id,
            metric=metric,
            score=round(score, 4),
            threshold=0.7,
            passed=passed,
            evaluated_by="evaluation_agent",
        )
        self.session.add(eval_record)
        await self.session.flush()
        return {"metric": metric.value, "score": round(score, 2), "passed": passed}

    async def _handle_custom(self, input_data: dict) -> AgentResponse:
        msg_type = input_data.get("type", "")
        if msg_type == "evaluate_goal":
            return await self._evaluate_goal(input_data.get("goal_id"))
        if msg_type == "evaluate_task":
            prompt = f"Evaluate this task output:\n\nTitle: {input_data.get('title', '')}\nDescription: {input_data.get('description', '')}\n\nProvide quality scores and reasoning."
            llm_result = await call_llm(self.adk_agent, prompt)
            return AgentResponse(status="success", output=llm_result or "Task evaluated", confidence=0.85, reasoning_summary="Task quality assessed via AI")
        if msg_type == "check_threshold":
            scores = input_data.get("scores", {})
            below = [k for k, v in scores.items() if v < 0.7]
            return AgentResponse(
                status="success",
                output=f"{len(below)} metrics below threshold: {below}",
                confidence=0.9,
                reasoning_summary=f"{len(below)} quality gates failed",
            )
        return AgentResponse(status="success", output="Evaluation processed", confidence=0.8)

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
