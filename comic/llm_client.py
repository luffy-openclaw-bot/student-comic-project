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
    max_tokens: int = 8000,
) -> str:
    """Call an OpenAI-compatible LLM API and return the text response.
    
    Note: GLM-5.x reasoning models put output in 'reasoning' field first,
    then 'content'. We need higher max_tokens for reasoning models.
    """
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
        timeout=300,
    )
    r.raise_for_status()
    data = r.json()
    msg = data["choices"][0]["message"]
    content = msg.get("content", "")
    # Some reasoning models (GLM-5.x) put everything in 'reasoning' field
    if not content and msg.get("reasoning"):
        content = msg["reasoning"]
    return content


from typing import Any


def llm_json(
    messages: list[dict],
    model: str | None = None,
    temperature: float = 0.3,
    max_tokens: int = 16000,
) -> dict[str, Any]:
    """Call LLM and parse JSON response. Handles code-fence wrapping."""
    raw = llm_chat(messages, model=model, temperature=temperature, max_tokens=max_tokens)
    # Strip markdown code fences if present
    text = raw.strip()
    if text.startswith("```"):
        # Remove first line (```json or ```)
        lines = text.split("\n")
        lines = lines[1:]  # skip opening fence
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]  # skip closing fence
        text = "\n".join(lines)

    # Try to extract JSON from text (handle extra text before/after JSON)
    text = text.strip()
    
    # Method 1: Find balanced braces
    first_brace = text.find("{")
    if first_brace != -1:
        depth = 0
        for i in range(first_brace, len(text)):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
                if depth == 0:
                    text = text[first_brace:i+1]
                    break
        else:
            # Unbalanced — fallback to first { to last }
            last_brace = text.rfind("}")
            if last_brace > first_brace:
                text = text[first_brace:last_brace + 1]

    return json.loads(text)