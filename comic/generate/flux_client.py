"""
Flux API client — submit, poll, download images.

API: fluxapi.ai (Flux Kontext Pro)
Flow: POST /generate → taskId → GET /record-info → imageUrl → download
"""
import time
import os
import httpx
from comic.config import FLUXAPI_KEY, FLUXAPI_BASE, FLUXAPI_MODEL


def check_credits() -> int | None:
    """Check remaining credits. Returns count or None if unable to check."""
    try:
        r = httpx.get(
            f"{FLUXAPI_BASE}/user/self",
            headers={"Authorization": f"Bearer {FLUXAPI_KEY}"},
            timeout=10,
        )
        if r.status_code == 200:
            data = r.json()
            return data.get("data", {}).get("credits")
    except Exception:
        pass
    return None


def generate_image(prompt: str, aspect_ratio: str = "1:1") -> str:
    """
    Submit an image generation task and wait for completion.
    Returns the downloaded image URL (or raises on failure).
    """
    headers = {
        "Authorization": f"Bearer {FLUXAPI_KEY}",
        "Content-Type": "application/json",
    }

    # Submit
    r = httpx.post(
        f"{FLUXAPI_BASE}/flux/kontext/generate",
        headers=headers,
        json={
            "prompt": prompt,
            "enableTranslation": False,
            "aspectRatio": aspect_ratio,
            "outputFormat": "jpeg",
            "promptUpsampling": False,
            "model": FLUXAPI_MODEL,
            "safetyTolerance": 2,
        },
        timeout=30,
    )
    data = r.json()
    if data.get("code") != 200:
        raise RuntimeError(f"Flux API error: {data}")

    task_id = data["data"]["taskId"]

    # Poll
    for _ in range(30):
        time.sleep(5)
        r = httpx.get(
            f"{FLUXAPI_BASE}/flux/kontext/record-info",
            headers={"Authorization": f"Bearer {FLUXAPI_KEY}"},
            params={"taskId": task_id},
            timeout=15,
        )
        data = r.json()
        flag = data.get("data", {}).get("successFlag")
        if flag == 1:
            return data["data"]["response"]["resultImageUrl"]
        elif flag in [2, 3]:
            err = data.get("data", {}).get("errorMessage", "unknown")
            raise RuntimeError(f"Generation failed: {err}")

    raise TimeoutError("Image generation timed out")


def download_image(url: str, filepath: str) -> int:
    """Download image to local file. Returns file size in bytes."""
    r = httpx.get(url, timeout=30, follow_redirects=True)
    if r.status_code == 200:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "wb") as f:
            f.write(r.content)
        return len(r.content)
    raise RuntimeError(f"Download failed: HTTP {r.status_code}")