import asyncio
import logging
from datetime import datetime, timezone
from google.adk.agents import Agent as AdkAgent
from google.genai import Client

from app.core.config import settings

logger = logging.getLogger(__name__)

_client: Client | None = None


def _get_client() -> Client:
    global _client
    if _client is None:
        _client = Client(api_key=settings.GOOGLE_API_KEY)
    return _client


async def _call_genai(system: str, prompt: str) -> str:
    client = _get_client()

    def _sync():
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=[system, prompt],
        )
        if response and hasattr(response, "text") and response.text:
            return response.text.strip()
        return ""

    return await asyncio.to_thread(_sync)


class ConsensusInput:
    def __init__(self, agent_id: str, analysis: str, confidence: float, evidence: list[str]):
        self.agent_id = agent_id
        self.analysis = analysis
        self.confidence = confidence
        self.evidence = evidence


class ConsensusResult:
    def __init__(
        self,
        chosen_agent: str,
        chosen_analysis: str,
        confidence: float,
        rejected: list[dict],
        reasoning: str,
        discussion_rounds: int = 0,
    ):
        self.chosen_agent = chosen_agent
        self.chosen_analysis = chosen_analysis
        self.confidence = confidence
        self.rejected = rejected
        self.reasoning = reasoning
        self.discussion_rounds = discussion_rounds


_CONSENSUS_SYSTEM = """You are the CONSENSUS FACILITATOR for PrimeMind AI agents.

When agents disagree, you must:
1. Review all submissions carefully
2. Identify points of agreement and disagreement
3. Evaluate evidence quality and confidence levels
4. Facilitate structured discussion between differing viewpoints
5. Recommend the best resolution based on evidence
6. If no clear winner emerges, recommend executive override

Be objective, analytical, and fair."""


class ConsensusEngine:
    def __init__(self, max_rounds: int = 3):
        self._history: list[dict] = []
        self.max_rounds = max_rounds
        self._agent = AdkAgent(
            name="consensus_facilitator",
            model="gemini-2.0-flash",
            instruction=_CONSENSUS_SYSTEM,
        )

    async def resolve(
        self,
        topic: str,
        submissions: list[ConsensusInput],
        executive_override: str | None = None,
    ) -> ConsensusResult:
        if not submissions:
            return ConsensusResult(
                chosen_agent="none", chosen_analysis="No submissions received",
                confidence=0.0, rejected=[], reasoning="No agents submitted analysis",
            )

        if executive_override:
            chosen = next((s for s in submissions if s.agent_id == executive_override), submissions[0])
            result = ConsensusResult(
                chosen_agent=chosen.agent_id, chosen_analysis=chosen.analysis,
                confidence=chosen.confidence,
                rejected=[{"agent_id": s.agent_id, "confidence": s.confidence, "analysis": s.analysis[:200]}
                          for s in submissions if s.agent_id != executive_override],
                reasoning=f"Executive override by {executive_override}",
                discussion_rounds=0,
            )
            self._store(topic, result)
            return result

        submissions_str = "\n\n".join(
            f"--- Agent: {s.agent_id} ---\nConfidence: {s.confidence:.2f}\nEvidence: {', '.join(s.evidence[:5])}\nAnalysis: {s.analysis[:500]}"
            for s in submissions
        )

        discussion_round = 0
        current_analysis = submissions_str

        for round_num in range(self.max_rounds):
            discussion_round = round_num + 1
            high_conf = [s for s in submissions if s.confidence >= 0.8]
            low_conf = [s for s in submissions if s.confidence < 0.8]

            if len(high_conf) == len(submissions):
                break

            if len(low_conf) == 0:
                break

            prompt = (
                f"Consensus topic: {topic}\n\n"
                f"Current submissions:\n{current_analysis}\n\n"
                f"Discussion Round {discussion_round}/{self.max_rounds}:\n"
                f"Review all submissions. Identify:\n"
                f"1. Points of agreement\n"
                f"2. Points of disagreement\n"
                f"3. Which agent has the strongest evidence\n"
                f"4. Recommended resolution\n\n"
                f"Output as JSON:\n"
                f"{{\"agreements\": [\"...\"], \"disagreements\": [\"...\"], "
                f"\"strongest_case\": \"agent_id\", \"resolution\": \"...\", "
                f"\"confidence\": 0.0-1.0, \"reasoning\": \"...\"}}"
            )

            round_result = await _call_genai(_CONSENSUS_SYSTEM, prompt)

            if round_result:
                try:
                    import json as json_mod
                    start = round_result.index("{")
                    end = round_result.rindex("}") + 1
                    parsed = json_mod.loads(round_result[start:end])
                    if parsed.get("strongest_case"):
                        strongest = parsed["strongest_case"]
                        best = next((s for s in submissions if s.agent_id == strongest), None)
                        if best and best.confidence >= 0.7:
                            result = ConsensusResult(
                                chosen_agent=best.agent_id,
                                chosen_analysis=best.analysis,
                                confidence=parsed.get("confidence", best.confidence),
                                rejected=[{"agent_id": s.agent_id, "confidence": s.confidence, "analysis": s.analysis[:200]}
                                          for s in submissions if s.agent_id != best.agent_id],
                                reasoning=parsed.get("reasoning", "Consensus reached via multi-round discussion"),
                                discussion_rounds=discussion_round,
                            )
                            self._store(topic, result)
                            logger.info(f"[Consensus] Topic='{topic[:50]}' Chosen={result.chosen_agent} "
                                        f"Rounds={discussion_round} Confidence={result.confidence:.2f}")
                            return result
                except (ValueError, json_mod.JSONDecodeError):
                    pass

            current_analysis = round_result or current_analysis

        best = max(submissions, key=lambda s: s.confidence)
        tie_winners = [s for s in submissions if s.confidence == best.confidence]
        if len(tie_winners) > 1:
            best_with_most_evidence = max(tie_winners, key=lambda s: len(s.evidence))
            best = best_with_most_evidence

        result = ConsensusResult(
            chosen_agent=best.agent_id, chosen_analysis=best.analysis,
            confidence=best.confidence,
            rejected=[{"agent_id": s.agent_id, "confidence": s.confidence, "analysis": s.analysis[:200], "evidence_count": len(s.evidence)}
                      for s in submissions if s.agent_id != best.agent_id],
            reasoning=f"Consensus reached via confidence scoring after {discussion_round} round(s). "
                      f"Best: {best.agent_id} ({best.confidence:.2f}). Rejected {len(submissions) - 1} alternative(s).",
            discussion_rounds=discussion_round,
        )
        self._store(topic, result)
        logger.info(f"[Consensus] Topic='{topic[:50]}' Chosen={result.chosen_agent} "
                    f"Rounds={discussion_round} Confidence={result.confidence:.2f}")
        return result

    def _store(self, topic: str, result: ConsensusResult):
        self._history.append({
            "topic": topic,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "chosen_agent": result.chosen_agent,
            "confidence": result.confidence,
            "rejected_count": len(result.rejected),
            "discussion_rounds": result.discussion_rounds,
        })

    def get_history(self, limit: int = 20) -> list[dict]:
        return self._history[-limit:]


consensus_engine = ConsensusEngine()
