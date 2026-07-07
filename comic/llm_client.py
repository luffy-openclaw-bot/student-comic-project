"""LLM client for story analysis — OpenAI-compatible API."""
from typing import Any
import json
import os
import httpx
from comic.config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL


def llm_chat(
    messages: list[dict],
    model: str | None = None,
    temperature: float = 0.7,
    max_tokens: int = 4000,
) -> str:
    """Call an OpenAI-compatible LLM API and return the text response."""
    if not LLM_API_KEY:
        raise RuntimeError("LLM_API_KEY not set")

    headers = {
        "Authorization": f"Bearer {LLM_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model or LLM_MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }

    r = httpx.post(
        f"{LLM_BASE_URL}/chat/completions",
        headers=headers,
        json=payload,
        timeout=60,
    )
    r.raise_for_status()
    data = r.json()
    return data["choices"][0]["message"]["content"]


from typing import Any


def llm_json(
    messages: list[dict],
    model: str | None = None,
    temperature: float = 0.3,
) -> dict[str, Any]:
    """Call LLM and parse JSON response. Handles code-fence wrapping."""
    raw = llm_chat(messages, model=model, temperature=temperature)
    # Strip markdown code fences if present
    text = raw.strip()
    if text.startswith("```"):
        # Remove first line (```json or ```)
        lines = text.split("\n")
        lines = lines[1:]  # skip opening fence
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]  # skip closing fence
        text = "\n".join(lines)
    return json.loads(text)