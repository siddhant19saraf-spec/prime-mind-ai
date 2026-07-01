from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from typing import List

from app.core.database import get_session
from app.core.dependencies import get_current_active_user
from app.models.user import User
from app.models.memory import MemoryStore
from app.schemas.memory import MemoryCreate, MemoryResponse, MemorySearch

router = APIRouter()


@router.get("", response_model=List[MemoryResponse])
@router.get("/", response_model=List[MemoryResponse])
async def list_memories(
    memory_type: str = None,
    limit: int = 50,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    query = select(MemoryStore).where(
        or_(MemoryStore.user_id == current_user.id, MemoryStore.user_id.is_(None))
    )
    if memory_type:
        query = query.where(MemoryStore.memory_type == memory_type)
    query = query.order_by(MemoryStore.importance_score.desc()).limit(limit)
    result = await session.execute(query)
    return [MemoryResponse.model_validate(m) for m in result.scalars().all()]


@router.post("", response_model=MemoryResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=MemoryResponse, status_code=status.HTTP_201_CREATED)
async def create_memory(
    payload: MemoryCreate,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    memory = MemoryStore(
        user_id=current_user.id,
        memory_type=payload.memory_type,
        key=payload.key,
        content=payload.content,
        summary=payload.summary,
        meta_data=payload.meta_data,
        importance_score=payload.importance_score,
    )
    session.add(memory)
    await session.flush()
    await session.refresh(memory)
    return MemoryResponse.model_validate(memory)


@router.post("/search", response_model=List[MemoryResponse])
async def search_memories(
    payload: MemorySearch,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    query = select(MemoryStore).where(
        or_(
            MemoryStore.user_id == current_user.id,
            MemoryStore.user_id.is_(None),
        )
    )
    if payload.memory_type:
        query = query.where(MemoryStore.memory_type == payload.memory_type)
    query = query.where(
        or_(
            MemoryStore.content.ilike(f"%{payload.query}%"),
            MemoryStore.key.ilike(f"%{payload.query}%"),
            MemoryStore.summary.ilike(f"%{payload.query}%"),
        )
    )
    query = query.order_by(MemoryStore.importance_score.desc()).limit(payload.limit)
    result = await session.execute(query)
    memories = result.scalars().all()
    for m in memories:
        m.access_count += 1
    await session.flush()
    return [MemoryResponse.model_validate(m) for m in memories]


@router.delete("/{memory_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_memory(
    memory_id: str,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(MemoryStore).where(MemoryStore.id == memory_id, MemoryStore.user_id == current_user.id)
    )
    memory = result.scalar_one_or_none()
    if not memory:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Memory not found")
    await session.delete(memory)
