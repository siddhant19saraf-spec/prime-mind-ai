import logging
from datetime import datetime, timezone
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_

from app.models.memory import MemoryStore, MemoryType
from app.models.knowledge import KnowledgeEntity, KnowledgeType

logger = logging.getLogger(__name__)


def _compute_importance(content: str, memory_type: str, access_count: int) -> float:
    base = 0.3
    if memory_type in ("long_term", "semantic", "procedural"):
        base = 0.6
    recency_bonus = 0.0
    content_length_bonus = min(len(content) / 1000, 0.2)
    access_bonus = min(access_count * 0.01, 0.1)
    return min(base + content_length_bonus + access_bonus, 1.0)


class EnterpriseMemory:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def store(
        self,
        user_id: str | None,
        memory_type: str,
        key: str,
        content: str,
        summary: str = None,
        meta_data: dict = None,
        session_id: str = None,
        agent_id: str = None,
        importance: float = None,
    ) -> dict:
        if importance is None:
            importance = _compute_importance(content, memory_type, 0)

        memory = MemoryStore(
            user_id=user_id,
            session_id=session_id,
            agent_id=agent_id,
            memory_type=MemoryType(memory_type),
            key=key,
            content=content,
            summary=summary or content[:150],
            importance_score=importance,
            meta_data=meta_data or {},
        )
        self.session.add(memory)
        await self.session.flush()
        await self.session.refresh(memory)
        logger.info(f"[Memory] Stored {memory_type}:{key} (importance={importance:.2f})")
        return {"id": str(memory.id), "key": key, "type": memory_type, "importance": importance}

    async def store_working(self, user_id: str, key: str, content: str, context: dict = None):
        return await self.store(user_id, "conversation", f"working:{key}", content, meta_data=context)

    async def store_session(self, user_id: str, session_id: str, key: str, content: str):
        return await self.store(user_id, "episodic", f"session:{session_id}:{key}", content, session_id=session_id)

    async def store_long_term(self, user_id: str, key: str, content: str, summary: str, importance: float = 0.8):
        return await self.store(user_id, "long_term", f"lt:{key}", content, summary=summary, importance=importance)

    async def store_semantic(self, key: str, content: str, tags: list[str] = None):
        return await self.store(None, "semantic", f"sem:{key}", content, meta_data={"tags": tags or []})

    async def store_procedural(self, key: str, content: str, steps: list[str] = None):
        return await self.store(None, "procedural", f"proc:{key}", content, meta_data={"steps": steps or []})

    async def store_lesson(self, user_id: str, goal_id: str, lesson: str, outcome: str):
        content = f"Lesson: {lesson}\nOutcome: {outcome}"
        knowledge = KnowledgeEntity(
            goal_id=goal_id,
            title=f"Lesson Learned: {lesson[:80]}",
            content=content,
            knowledge_type=KnowledgeType.LEARNED,
            source="primemind_ai_workflow",
            tags=["lesson", "continuous_improvement"],
            is_verified=True,
        )
        self.session.add(knowledge)
        await self.session.flush()
        await self.store_long_term(
            user_id, f"lesson:{goal_id}", content,
            summary=f"Lesson from goal execution: {lesson[:100]}",
            importance=0.75,
        )
        return {"status": "stored", "lesson": lesson[:80]}

    async def retrieve(self, query: str, memory_type: str = None, limit: int = 10) -> list[dict]:
        stmt = select(MemoryStore)
        conditions = [
            MemoryStore.content.ilike(f"%{query}%"),
            MemoryStore.key.ilike(f"%{query}%"),
            MemoryStore.summary.ilike(f"%{query}%"),
        ]
        stmt = stmt.where(or_(*conditions))
        if memory_type:
            stmt = stmt.where(MemoryStore.memory_type == MemoryType(memory_type))
        stmt = stmt.order_by(MemoryStore.importance_score.desc()).limit(limit)
        result = await self.session.execute(stmt)
        memories = result.scalars().all()

        for m in memories:
            m.access_count += 1
            m.importance_score = _compute_importance(m.content, m.memory_type.value, m.access_count)
        await self.session.flush()

        return [
            {
                "id": str(m.id),
                "key": m.key,
                "content": m.content[:500],
                "summary": m.summary,
                "type": m.memory_type.value,
                "importance": round(m.importance_score, 2),
                "access_count": m.access_count,
                "created_at": m.created_at.isoformat(),
            }
            for m in memories
        ]

    async def hybrid_search(
        self, query: str, limit: int = 10,
    ) -> list[dict]:
        results = await self.retrieve(query, limit=limit)
        return results

    async def recall_goal_context(self, goal_id: str) -> dict:
        result = await self.session.execute(
            select(MemoryStore).where(MemoryStore.key.ilike(f"%{goal_id}%"))
            .order_by(MemoryStore.created_at.desc())
        )
        memories = result.scalars().all()

        result = await self.session.execute(
            select(KnowledgeEntity).where(KnowledgeEntity.goal_id == goal_id)
        )
        knowledge = result.scalars().all()

        return {
            "memories": [
                {"key": m.key, "content": m.content[:300], "type": m.memory_type.value}
                for m in memories
            ],
            "knowledge": [
                {"title": k.title, "content": k.content[:300], "type": k.knowledge_type.value}
                for k in knowledge
            ],
        }

    async def summarize_conversation(self, session_id: str) -> str:
        result = await self.session.execute(
            select(MemoryStore)
            .where(MemoryStore.session_id == session_id)
            .order_by(MemoryStore.created_at)
        )
        memories = result.scalars().all()
        if not memories:
            return "No conversation history found."

        conv_text = "\n".join(f"[{m.memory_type.value}] {m.content[:300]}" for m in memories[:20])
        try:
            from app.agents.llm_utils import call_llm_direct
            prompt = f"Summarize this AI agent conversation history in 3-5 sentences:\n\n{conv_text}"
            summary = await call_llm_direct(
                "You summarize multi-agent conversation histories concisely.",
                prompt,
            )
            return summary or f"Conversation with {len(memories)} entries: " + conv_text[:200]
        except Exception:
            return f"Conversation with {len(memories)} entries:\n{conv_text[:500]}"
