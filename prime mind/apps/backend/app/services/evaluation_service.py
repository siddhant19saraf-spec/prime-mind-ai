import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.models.evaluation import EvaluationResult, EvaluationMetric
from app.models.goal import Goal
from app.models.task import Task


class EvaluationService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def evaluate_goal(self, goal_id: str) -> list[EvaluationResult]:
        goal_uuid = uuid.UUID(goal_id) if isinstance(goal_id, str) else goal_id
        result = await self.session.execute(select(Goal).where(Goal.id == goal_uuid))
        goal = result.scalar_one_or_none()
        if not goal:
            return []

        tasks_result = await self.session.execute(
            select(Task).where(Task.goal_id == goal_uuid)
        )
        tasks = tasks_result.scalars().all()

        evaluations = []

        total = len(tasks)
        completed = sum(1 for t in tasks if t.status.value == "completed")
        accuracy = completed / total if total else 1.0
        evaluations.append(await self._create_eval(goal_uuid, EvaluationMetric.ACCURACY, accuracy))

        task_types = set(t.task_type.value for t in tasks if t.task_type)
        completeness = len(task_types) / 5 if task_types else 0.5
        evaluations.append(await self._create_eval(goal_uuid, EvaluationMetric.COMPLETENESS, min(completeness, 1.0)))

        progress_score = goal.progress / 100.0
        evaluations.append(await self._create_eval(goal_uuid, EvaluationMetric.QUALITY, progress_score))

        return evaluations

    async def _create_eval(self, goal_id: str, metric: EvaluationMetric, score: float) -> EvaluationResult:
        eval_result = EvaluationResult(
            goal_id=goal_id,
            metric=metric,
            score=round(score, 4),
            threshold=0.7,
            passed=score >= 0.7,
            evaluated_by="evaluation_agent",
        )
        self.session.add(eval_result)
        await self.session.flush()
        await self.session.refresh(eval_result)
        return eval_result

    async def get_summary(self, goal_id: str) -> dict:
        goal_uuid = uuid.UUID(goal_id) if isinstance(goal_id, str) else goal_id
        result = await self.session.execute(
            select(EvaluationResult).where(EvaluationResult.goal_id == goal_uuid)
        )
        evals = result.scalars().all()

        if not evals:
            return {"goal_id": goal_id, "metrics": [], "avg_score": 0, "overall_pass": False}

        metrics = [
            {
                "metric": e.metric.value,
                "score": e.score,
                "threshold": e.threshold,
                "passed": e.passed,
            }
            for e in evals
        ]
        avg_score = sum(e.score for e in evals) / len(evals)
        overall_pass = all(e.passed for e in evals)

        return {
            "goal_id": goal_id,
            "metrics": metrics,
            "avg_score": round(avg_score, 2),
            "overall_pass": overall_pass,
            "total_evaluations": len(evals),
        }
