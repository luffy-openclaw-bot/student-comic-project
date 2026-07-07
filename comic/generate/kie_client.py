"""
KIE.AI Z-Image client — cheapest image generation ($0.004/image).

API: kie.ai
Flow: POST /jobs/createTask → taskId → GET /jobs/recordInfo → resultUrls
Prompt limit: 1000 characters (must truncate/compress to fit)
"""
import time
import os
import json
import httpx

KIE_API_KEY = os.environ.get("KIE_API_KEY", "")
KIE_BASE = "https://api.kie.ai/api/v1"


def submit_zimage(prompt: str, aspect_ratio: str = "1:1") -> str:
    """Submit a Z-Image generation task. Returns taskId."""
    headers = {
        "Authorization": f"Bearer {KIE_API_KEY}",
        "Content-Type": "application/json",
    }
    # Truncate prompt to 1000 chars (Z-Image limit)
    if len(prompt) > 1000:
        prompt = prompt[:997] + "..."
    
    r = httpx.post(
        f"{KIE_BASE}/jobs/createTask",
        headers=headers,
        json={
            "model": "z-image",
            "input": {
                "prompt": prompt,
                "aspect_ratio": aspect_ratio,
                "nsfw_checker": True,
            },
        },
        timeout=30,
    )
    data = r.json()
    if data.get("code") == 200:
        return data["data"]["taskId"]
    raise RuntimeError(f"KIE API error: {data}")


def poll_zimage(task_id: str, max_attempts: int = 60, interval: int = 3) -> str:
    """Poll task status. Returns image URL on success."""
    headers = {"Authorization": f"Bearer {KIE_API_KEY}"}
    for attempt in range(max_attempts):
        time.sleep(interval)
        r = httpx.get(
            f"{KIE_BASE}/jobs/recordInfo",
            headers=headers,
            params={"taskId": task_id},
            timeout=15,
        )
        data = r.json()
        state = data.get("data", {}).get("state", "")
        
        if state == "success":
            result_json = data["data"].get("resultJson", "")
            if result_json:
                result = json.loads(result_json)
                urls = result.get("resultUrls", [])
                if urls:
                    return urls[0]
            raise RuntimeError(f"No resultUrls in: {result_json}")
        elif state == "fail":
            fail_msg = data.get("data", {}).get("failMsg", "unknown")
            raise RuntimeError(f"Generation failed: {fail_msg}")
    
    raise TimeoutError(f"Z-Image generation timed out after {max_attempts} attempts")


def generate_zimage(prompt: str, aspect_ratio: str = "1:1") -> str:
    """Submit + poll. Returns image URL."""
    task_id = submit_zimage(prompt, aspect_ratio)
    return poll_zimage(task_id)


def download_image(url: str, filepath: str) -> int:
    """Download image to local file."""
    r = httpx.get(url, timeout=30, follow_redirects=True)
    if r.status_code == 200:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "wb") as f:
            f.write(r.content)
        return len(r.content)
    raise RuntimeError(f"Download failed: HTTP {r.status_code}")