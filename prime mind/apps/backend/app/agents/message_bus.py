import uuid
import logging
from datetime import datetime, timezone
from typing import Any
from dataclasses import dataclass, field, asdict

logger = logging.getLogger(__name__)


@dataclass
class AgentMessage:
    message_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    conversation_id: str = ""
    goal_id: str = ""
    workflow_id: str = ""
    sender: str = ""
    receiver: str = ""
    priority: int = 0
    task: str = ""
    status: str = "pending"
    confidence: float = 1.0
    content: str = ""
    reasoning_summary: str = ""
    dependencies: list[str] = field(default_factory=list)
    tool_calls: list[str] = field(default_factory=list)
    memory_references: list[str] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


MAX_HISTORY = 10000


class MessageBus:
    def __init__(self):
        self._queues: dict[str, list[AgentMessage]] = {}
        self._history: list[AgentMessage] = []
        self._subscribers: dict[str, list[str]] = {}
        self._callbacks: dict[str, list[callable]] = {}

    def register_agent(self, agent_id: str):
        if agent_id not in self._queues:
            self._queues[agent_id] = []
            self._subscribers[agent_id] = []

    def subscribe(self, agent_id: str, topic: str):
        if agent_id not in self._subscribers:
            self._subscribers[agent_id] = []
        self._subscribers[agent_id].append(topic)

    def on_message(self, callback: callable):
        self._callbacks.setdefault("all", []).append(callback)

    async def send(self, message: AgentMessage) -> str:
        mid = message.message_id
        message.timestamp = datetime.now(timezone.utc).isoformat()
        self._history.append(message)
        if len(self._history) > MAX_HISTORY:
            self._history = self._history[-MAX_HISTORY:]

        if message.receiver and message.receiver in self._queues:
            self._queues[message.receiver].append(message)
        elif message.receiver == "broadcast":
            for agent_id in self._queues:
                self._queues[agent_id].append(message)

        logger.info(
            f"[MessageBus] {message.sender} -> {message.receiver} "
            f"| task={message.task[:50]} | confidence={message.confidence}"
        )

        for cb in self._callbacks.get("all", []):
            try:
                await cb(message)
            except Exception as e:
                logger.error(f"MessageBus callback error: {e}")

        return mid

    async def receive(self, agent_id: str) -> list[AgentMessage]:
        return self._queues.pop(agent_id, [])

    async def query(self, agent_id: str) -> list[AgentMessage]:
        return self._queues.get(agent_id, [])

    def get_history(self, conversation_id: str = None) -> list[dict]:
        msgs = self._history
        if conversation_id:
            msgs = [m for m in msgs if m.conversation_id == conversation_id]
        return [m.to_dict() for m in msgs]

    def get_agent_conversations(self, agent_id: str) -> list[dict]:
        return [
            m.to_dict()
            for m in self._history
            if m.sender == agent_id or m.receiver == agent_id
        ]

    def get_workflow_timeline(self, goal_id: str) -> list[dict]:
        return [
            {
                "message_id": m.message_id,
                "sender": m.sender,
                "receiver": m.receiver,
                "task": m.task,
                "status": m.status,
                "confidence": m.confidence,
                "timestamp": m.timestamp,
            }
            for m in self._history
            if m.goal_id == goal_id
        ]


message_bus = MessageBus()
