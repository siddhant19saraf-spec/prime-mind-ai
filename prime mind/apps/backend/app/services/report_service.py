import json
import logging
import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.models.report import Report, ReportType, ReportFormat
from app.models.goal import Goal
from app.models.task import Task
from app.models.evaluation import EvaluationResult
from app.models.memory import MemoryStore
from app.models.organization import Organization

logger = logging.getLogger(__name__)


class ReportService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def generate_report(
        self,
        goal_id: str,
        user_id: str,
        report_type: str = "executive_summary",
        report_format: str = "markdown",
        include_charts: bool = True,
    ) -> Report:
        goal_uuid = uuid.UUID(goal_id) if isinstance(goal_id, str) else goal_id
        result = await self.session.execute(select(Goal).where(Goal.id == goal_uuid))
        goal = result.scalar_one_or_none()
        if not goal:
            raise ValueError("Goal not found")

        tasks_result = await self.session.execute(
            select(Task).where(Task.goal_id == goal_uuid).order_by(Task.execution_order)
        )
        tasks = tasks_result.scalars().all()

        eval_result = await self.session.execute(
            select(EvaluationResult).where(EvaluationResult.goal_id == goal_uuid)
        )
        evaluations = eval_result.scalars().all()

        total_tasks = len(tasks)
        completed_tasks = sum(1 for t in tasks if t.status.value == "completed")
        failed_tasks = sum(1 for t in tasks if t.status.value == "failed")
        avg_score = sum(e.score for e in evaluations) / len(evaluations) if evaluations else 0

        metrics = {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "failed_tasks": failed_tasks,
            "completion_rate": round((completed_tasks / total_tasks * 100) if total_tasks else 0, 1),
            "avg_evaluation_score": round(avg_score, 2),
            "goal_progress": goal.progress,
        }

        recommendations = []
        if failed_tasks > 0:
            recommendations.append(f"Review {failed_tasks} failed tasks for improvement")
        if avg_score < 0.7:
            recommendations.append("Quality scores below threshold - consider revising approach")
        if goal.progress < 50:
            recommendations.append("Goal progress is below 50% - may need additional resources")

        action_items = []
        for t in tasks:
            if t.status.value != "completed":
                action_items.append({
                    "task": t.title,
                    "status": t.status.value,
                    "assigned_agent": t.assigned_agent,
                })

        content_parts = [
            f"# Executive Report: {goal.title}",
            f"**Generated:** {datetime.utcnow().isoformat()}",
            f"**Status:** {goal.status.value}",
            f"**Progress:** {goal.progress}%",
            "",
            "## Summary",
            f"Goal '{goal.title}' has been executed with {completed_tasks}/{total_tasks} tasks completed.",
            f"Overall evaluation score: {avg_score:.2f}",
            "",
            "## Key Metrics",
        ]
        for k, v in metrics.items():
            content_parts.append(f"- **{k.replace('_', ' ').title()}:** {v}")

        if evaluations:
            content_parts.extend(["", "## Evaluation Details"])
            for e in evaluations:
                content_parts.append(f"- {e.metric.value}: {e.score:.2f} (passed: {e.passed})")

        if recommendations:
            content_parts.extend(["", "## Recommendations"])
            for r in recommendations:
                content_parts.append(f"- {r}")

        if action_items:
            content_parts.extend(["", "## Action Items"])
            for a in action_items:
                content_parts.append(f"- {a['task']} ({a['status']}) - {a['assigned_agent']}")

        content = "\n".join(content_parts)

        report = Report(
            goal_id=goal.id,
            organization_id=goal.project.organization_id if goal.project else None,
            created_by=user_id,
            title=f"Executive Report - {goal.title}",
            report_type=report_type,
            format=report_format,
            content=content,
            summary=f"Goal {goal.title} completed with {metrics['completion_rate']}% task completion",
            metrics=metrics,
            recommendations=recommendations,
            action_items=action_items,
            chart_data={"metrics": metrics} if include_charts else None,
        )
        self.session.add(report)
        await self.session.flush()
        await self.session.refresh(report)
        return report

    async def export_report(self, report_id: uuid.UUID, export_format: str) -> dict | None:
        result = await self.session.execute(select(Report).where(Report.id == report_id))
        report = result.scalar_one_or_none()
        if not report:
            return None

        import tempfile, os
        if export_format == "pdf":
            from fpdf import FPDF
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Helvetica", size=12)
            for line in report.content.split("\n"):
                line = line.encode("latin-1", "replace").decode("latin-1")
                pdf.cell(200, 10, text=line, new_x="LMARGIN", new_y="NEXT")
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
            pdf.output(tmp.name)
            return {"path": tmp.name, "media_type": "application/pdf", "filename": f"report_{report_id}.pdf"}
        elif export_format == "json":
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".json", mode="w")
            json.dump({
                "title": report.title,
                "content": report.content,
                "metrics": report.metrics,
                "recommendations": report.recommendations,
                "action_items": report.action_items,
            }, tmp, indent=2)
            tmp.close()
            return {"path": tmp.name, "media_type": "application/json", "filename": f"report_{report_id}.json"}
        return None
