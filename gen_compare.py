import json, urllib.request, time, os, sys

with open("/tmp/.kie_key") as f:
    API_KEY=f.read().strip()
CREATE_URL = "https://api.kie.ai/api/v1/jobs/createTask"
DETAIL_URL = "https://api.kie.ai/api/v1/jobs/recordInfo"
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "compare_results")
os.makedirs(OUT_DIR, exist_ok=True)

full_prompt = (
    "Children's educational manga illustration. Clean line art with soft cel-shading. "
    "Warm gentle color palette with soft pastels and warm golden undertones. Ghibli-inspired "
    "children's book illustration aesthetic. Simplified friendly character proportions: large "
    "expressive eyes, round soft faces, small bodies. Soft diffused lighting with gentle shadows. "
    "Moderate background detail that sets the scene without overpowering characters. NO text, NO "
    "speech bubbles, NO comic panels, NO words in the image. Single standalone illustration only, "
    "not a grid. Digital painting with smooth gradients, no harsh edges. Warm nostalgic color "
    "grading throughout. "
    "Wenwen is a 10-year-old Chinese girl with short black hair with bangs, a round face, and large "
    "expressive eyes. She wears a Hong Kong primary school uniform consisting of a white short-sleeved "
    "shirt with a blue pinafore dress, white socks, and black school shoes. She has a slim, slight build. "
    "Her personality is sensitive, thoughtful, and prone to emotional reactions, with a reflective and "
    "earnest demeanor. "
    "Scene: At the entrance of a classroom, Xiao Ling, a ponytailed Chinese girl in school uniform, "
    "accidentally bumps into Wenwen from behind. The plastic bag of red beans slips from Wenwen's hands, "
    "and red beans scatter dramatically across the floor in a wide cascade. Both girls freeze - Wenwen "
    "in stunned horror with mouth open, Xiao Ling in wide-eyed surprise at the moment of impact. "
    "Characters slightly larger and well-spaced for crop-friendliness. Wide dynamic shot capturing the "
    "full drama of the collision and scattering beans. Bright classroom lighting with dramatic motion lines."
)

print(f"Prompt length: {len(full_prompt)} chars")

def submit_task(model, input_obj):
    payload = {"model": model, "input": input_obj}
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(CREATE_URL, data=data, method="POST")
    req.add_header("Authorization", f"Bearer {API_KEY}")
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())

def check_task(task_id):
    url = f"{DETAIL_URL}?taskId={task_id}"
    req = urllib.request.Request(url, method="GET")
    req.add_header("Authorization", f"Bearer {API_KEY}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())

def download_image(url, filepath):
    req = urllib.request.Request(url)
    req.add_header("User-Agent", "Mozilla/5.0")
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = resp.read()
    with open(filepath, "wb") as f:
        f.write(data)
    return len(data)

tasks = []

# 1. nano-banana-2-lite
try:
    r1 = submit_task("nano-banana-2-lite", {
        "prompt": full_prompt,
        "aspect_ratio": "16:9",
    })
    t1 = r1.get("data", {}).get("taskId")
    print(f"nano-banana-2-lite: taskId={t1}")
    tasks.append(("nano-banana-2-lite", t1))
except Exception as e:
    print(f"nano-banana-2-lite SUBMIT FAILED: {e}")

# 2. seedream 5.0 Lite
try:
    r2 = submit_task("seedream/5-lite-text-to-image", {
        "prompt": full_prompt,
        "aspect_ratio": "16:9",
        "quality": "basic",
        "nsfw_checker": True
    })
    t2 = r2.get("data", {}).get("taskId")
    print(f"seedream-5-lite: taskId={t2}")
    tasks.append(("seedream-5-lite", t2))
except Exception as e:
    print(f"seedream-5-lite SUBMIT FAILED: {e}")

print(f"\nSubmitted {len(tasks)} tasks. Polling for results...")

results = {}
for attempt in range(36):
    time.sleep(5)
    all_done = True
    for name, tid in tasks:
        if name in results:
            continue
        try:
            r = check_task(tid)
            state = r.get("data", {}).get("state", "unknown")
            if state == "success":
                result_json = r.get("data", {}).get("resultJson", "")
                urls = json.loads(result_json).get("resultUrls", [])
                cost = r.get("data", {}).get("creditsConsumed")
                print(f"[{name}] DONE - cost={cost} credits, urls={urls}")
                results[name] = {"urls": urls, "cost": cost}
            elif state == "fail":
                fail_msg = r.get("data", {}).get("failMsg", "unknown")
                print(f"[{name}] FAILED: {fail_msg}")
                results[name] = {"error": fail_msg}
            else:
                print(f"[{name}] attempt {attempt+1}: state={state}")
                all_done = False
        except Exception as e:
            print(f"[{name}] attempt {attempt+1}: error={e}")
            all_done = False

    if all_done and len(results) == len(tasks):
        break

print("\n=== DOWNLOADING IMAGES ===")
for name, info in results.items():
    if "urls" in info and info["urls"]:
        url = info["urls"][0]
        filepath = os.path.join(OUT_DIR, f"{name}.png")
        try:
            size = download_image(url, filepath)
            print(f"[{name}] Downloaded {size} bytes -> {filepath}")
        except Exception as e:
            print(f"[{name}] Download FAILED: {e}")
    else:
        print(f"[{name}] No image to download: {info.get('error', 'unknown')}")

print("\n=== SUMMARY ===")
for name, info in results.items():
    if "urls" in info:
        print(f"  {name}: cost={info['cost']} credits (${info['cost']/200:.4f}), url={info['urls'][0]}")
    else:
        print(f"  {name}: FAILED - {info.get('error')}")