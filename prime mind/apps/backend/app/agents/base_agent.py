from abc import ABC, abstractmethod
from sqlalchemy.ext.asyncio import AsyncSession
from google.adk.agents import Agent as AdkAgent

from app.core.config import settings
from app.agents.message_bus import AgentMessage, message_bus


class AgentResponse:
    def __init__(
        self,
        status: str = "success",
        output: str = "",
        confidence: float = 1.0,
        reasoning_summary: str = "",
        dependencies: list[str] = None,
        next_actions: list[str] = None,
        memory_references: list[str] = None,
        metadata: dict = None,
    ):
        self.status = status
        self.output = output
        self.confidence = confidence
        self.reasoning_summary = reasoning_summary
        self.dependencies = dependencies or []
        self.next_actions = next_actions or []
        self.memory_references = memory_references or []
        self.metadata = metadata or {}

    def to_dict(self) -> dict:
        return {
            "status": self.status,
            "output": self.output,
            "confidence": self.confidence,
            "reasoning_summary": self.reasoning_summary,
            "dependencies": self.dependencies,
            "next_actions": self.next_actions,
            "memory_references": self.memory_references,
            "metadata": self.metadata,
        }


class BasePrimeMindAgent(ABC):
    def __init__(self, session: AsyncSession, agent_type: str):
        self.session = session
        self.agent_type = agent_type
        self.adk_agent = self._create_adk_agent()
        message_bus.register_agent(agent_type)

    @abstractmethod
    def _create_adk_agent(self) -> AdkAgent:
        pass

    async def process(self, input_data: dict) -> dict:
        msg_type = input_data.get("type", "")
        await self._log_activity("info", f"Processing: {msg_type}", input_data)

        if msg_type == "plan":
            return (await self.plan(input_data)).to_dict()
        elif msg_type == "execute_task":
            return (await self.execute(input_data)).to_dict()
        elif msg_type == "review":
            return (await self.review(input_data)).to_dict()
        elif msg_type == "reflect":
            return (await self.reflect(input_data)).to_dict()
        elif msg_type == "handoff":
            return (await self.handoff(input_data)).to_dict()
        else:
            return (await self._handle_custom(input_data)).to_dict()

    async def plan(self, input_data: dict) -> AgentResponse:
        return AgentResponse(
            status="success",
            output=f"{self.agent_type}: Planning completed",
            confidence=0.9,
            reasoning_summary="Default planning completed",
        )

    async def execute(self, input_data: dict) -> AgentResponse:
        return AgentResponse(
            status="success",
            output=f"{self.agent_type}: Execution completed",
            confidence=0.85,
            reasoning_summary="Default execution completed",
        )

    async def review(self, input_data: dict) -> AgentResponse:
        return AgentResponse(
            status="success",
            output=f"{self.agent_type}: Review completed",
            confidence=0.9,
            reasoning_summary="Default review completed",
        )

    async def reflect(self, input_data: dict) -> AgentResponse:
        return AgentResponse(
            status="success",
            output=f"{self.agent_type}: Reflection completed",
            confidence=0.8,
            reasoning_summary="Default reflection completed",
        )

    async def handoff(self, input_data: dict) -> AgentResponse:
        target = input_data.get("handoff_target", "")
        return AgentResponse(
            status="success",
            output=f"Handing off to {target}",
            confidence=1.0,
            reasoning_summary=f"Task delegated to {target}",
            next_actions=[f"await:{target}"],
        )

    async def _handle_custom(self, input_data: dict) -> AgentResponse:
        return AgentResponse(
            status="success",
            output=f"{self.agent_type}: Processed {input_data.get('type', 'unknown')}",
            confidence=0.8,
        )

    async def send_message(
        self,
        receiver: str,
        task: str,
        content: str = "",
        confidence: float = 1.0,
        goal_id: str = "",
        conversation_id: str = "",
        dependencies: list[str] = None,
        priority: int = 0,
    ) -> str:
        msg = AgentMessage(
            sender=self.agent_type,
            receiver=receiver,
            task=task,
            content=content,
            confidence=confidence,
            goal_id=goal_id,
            conversation_id=conversation_id or goal_id,
            dependencies=dependencies or [],
            priority=priority,
        )
        return await message_bus.send(msg)

    async def broadcast(self, task: str, content: str = "", goal_id: str = ""):
        msg = AgentMessage(
            sender=self.agent_type,
            receiver="broadcast",
            task=task,
            content=content,
            goal_id=goal_id,
            conversation_id=goal_id,
        )
        await message_bus.send(msg)

    async def receive_messages(self) -> list[AgentMessage]:
        return await message_bus.receive(self.agent_type)

    async def check_messages(self) -> list[AgentMessage]:
        return await message_bus.query(self.agent_type)

    async def _store_memory(self, key: str, content: str, memory_type: str = "conversation", summary: str = None, importance: float = None):
        from app.memory.enterprise_memory import EnterpriseMemory
        em = EnterpriseMemory(self.session)
        result = await em.store(
            user_id=None,
            memory_type=memory_type,
            key=key,
            content=content,
            summary=summary,
            agent_id=self.agent_type,
            importance=importance,
        )
        self._log_activity("info", f"Stored memory: {key}", {"memory_result": result})
        return result

    async def _retrieve_memory(self, query: str, limit: int = 5) -> list[dict]:
        from app.memory.enterprise_memory import EnterpriseMemory
        em = EnterpriseMemory(self.session)
        return await em.retrieve(query, limit=limit)

    async def _request_consensus(
        self, topic: str, analysis: str, confidence: float, evidence: list[str] = None,
    ) -> dict:
        from app.agents.consensus_engine import ConsensusEngine, ConsensusInput
        ce = ConsensusEngine()
        ci = ConsensusInput(
            agent_id=self.agent_type,
            analysis=analysis,
            confidence=confidence,
            evidence=evidence or [],
        )
        result = await ce.resolve(topic, [ci])
        return {
            "chosen": result.chosen_agent,
            "confidence": result.confidence,
            "reasoning": result.reasoning,
        }

    async def _log_activity(self, level: str, message: str, metadata: dict = None):
        from app.models.log import LogEntry, LogLevel, LogSource
        import logging
        logger = logging.getLogger(f"agent.{self.agent_type}")
        log_entry = LogEntry(
            level=LogLevel(level),
            source=LogSource.AGENT,
            message=message,
            agent_id=self.agent_type,
            meta_data=metadata or {},
        )
        self.session.add(log_entry)
        await self.session.flush()
        logger.info(f"[{self.agent_type}] {message}")
