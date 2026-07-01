from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid


class MemoryCreate(BaseModel):
    memory_type: str
    key: str
    content: str
    summary: Optional[str] = None
    meta_data: Optional[dict] = None
    importance_score: float = 0.0


class MemoryResponse(BaseModel):
    id: uuid.UUID
    user_id: Optional[uuid.UUID] = None
    session_id: Optional[uuid.UUID] = None
    agent_id: Optional[uuid.UUID] = None
    memory_type: str
    key: str
    content: str
    summary: Optional[str] = None
    importance_score: float
    access_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class MemorySearch(BaseModel):
    query: str
    memory_type: Optional[str] = None
    limit: int = 10
