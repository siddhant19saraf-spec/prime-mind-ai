from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid


class ReportResponse(BaseModel):
    id: uuid.UUID
    goal_id: Optional[uuid.UUID] = None
    organization_id: uuid.UUID
    created_by: uuid.UUID
    title: str
    report_type: str
    format: str
    content: str
    summary: Optional[str] = None
    metrics: Optional[dict] = None
    recommendations: Optional[list] = None
    action_items: Optional[list] = None
    chart_data: Optional[dict] = None
    file_url: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ReportGenerate(BaseModel):
    goal_id: uuid.UUID
    report_type: str = "executive_summary"
    format: str = "markdown"
    include_charts: bool = True
