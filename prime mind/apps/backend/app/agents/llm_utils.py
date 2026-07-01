import asyncio
import logging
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


async def call_llm(
    agent: AdkAgent,
    prompt: str,
    context: str = "",
) -> str:
    full_prompt = f"{context}\n\n{prompt}" if context else prompt
    try:
        model_attr = getattr(agent, "model", None)
        if model_attr and hasattr(model_attr, "generate_content_async"):
            response = await model_attr.generate_content_async(full_prompt)
            if response and hasattr(response, "text") and response.text:
                return response.text.strip()
    except Exception as e:
        logger.warning(f"ADK model call failed ({e}), using direct genai client")

    client = _get_client()
    instruction = getattr(agent, "instruction", "")
    contents = [instruction, full_prompt] if instruction else [full_prompt]

    def _sync_call():
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=contents,
        )
        if response and hasattr(response, "text") and response.text:
            return response.text.strip()
        return ""

    return await asyncio.to_thread(_sync_call)


async def call_llm_direct(
    system_prompt: str,
    user_prompt: str,
    model: str = "gemini-2.0-flash",
) -> str:
    client = _get_client()
    contents = [system_prompt, user_prompt]

    def _sync_call():
        response = client.models.generate_content(
            model=model,
            contents=contents,
        )
        if response and hasattr(response, "text") and response.text:
            return response.text.strip()
        return ""

    return await asyncio.to_thread(_sync_call)
