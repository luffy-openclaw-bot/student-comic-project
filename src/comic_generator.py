#!/usr/bin/env python3
"""
漫畫分鏡自動生成腳本
Comic Storyboard Auto-Generator

用法：
  1. 準備 story config（角色 + 分鏡）
  2. 執行本腳本
  3. 自動生成所有漫畫格 + HTML 排版

Credit 用量 = 分鏡數量（通常 4-6 credits/篇）
"""

import httpx
import json
import time
import os
import base64
import sys

# ═══════════════════════════════════════════════
# CONFIG — 修改這裡
# ═══════════════════════════════════════════════

API_KEY = os.environ.get("FLUXAPI_KEY", "")
if not API_KEY:
    print("ERROR: Set FLUXAPI_KEY environment variable first!")
    print('  export FLUXAPI_KEY="your-api-key-here"')
    sys.exit(1)
BASE_URL = "https://api.fluxapi.ai/api/v1"
OUTPUT_DIR = "output"

# STYLE_LOCK — 風格鎖定層（不要修改）
STYLE_LOCK = (
    "Children's educational manga illustration. "
    "Clean line art with soft cel-shading. "
    "Warm gentle color palette with soft pastels and warm golden undertones. "
    "Ghibli-inspired children's book illustration aesthetic. "
    "Simplified friendly character proportions: large expressive eyes, round soft faces, small bodies. "
    "Soft diffused lighting with gentle shadows. "
    "Moderate background detail that sets the scene without overpowering characters. "
    "NO text, NO speech bubbles, NO comic panels, NO words in the image. "
    "Single standalone illustration only, not a grid. "
    "Digital painting with smooth gradients, no harsh edges. "
    "Warm nostalgic color grading throughout."
)

# ═══════════════════════════════════════════════
# STORY CONFIG — 每篇作文修改這裡
# ═══════════════════════════════════════════════

STORY_CONFIG = {
    "title": "一件與好友鬧翻的小事",
    "author": "5A 蔡雯雯",
    "ending_text": "朋友之間應該互相包容",
    # 角色描述（CHARACTER_BLOCK）— 精確描述，每格重複使用
    "characters": {
        "Wenwen": (
            "Wenwen is a 10-year-old Chinese girl with short black bob hair "
            "with straight bangs, round soft face, large bright brown eyes, "
            "wearing a white short-sleeve shirt with blue collar trim and "
            "a blue pleated skirt, small slim build. Gentle quiet appearance."
        ),
        "Xiaoling": (
            "Xiaoling is a 10-year-old Chinese girl with medium-length brown "
            "hair tied in two small ponytails with red hair ties, oval face, "
            "large black eyes, wearing a green polo shirt and navy blue shorts, "
            "slightly taller than Wenwen. Cheerful lively appearance."
        ),
        "Mother": (
            "Mother is a 40-year-old Chinese woman with long black hair tied "
            "in a ponytail, wearing a pink apron over casual home clothes."
        ),
    },
    # 分鏡列表（SCENE_BLOCK）— 每格不同
    "panels": [
        {
            "id": 1,
            "image_ref": "panel1_kitchen",
            "characters": ["Wenwen", "Mother"],
            "scene": (
                "Scene: A girl stands in a cozy kitchen watching her mother "
                "stir red bean soup on the stove. Wenwen is standing still "
                "with a nostalgic daydreaming expression, looking toward the "
                "steaming pot. Mother is stirring the pot from behind. "
                "Warm and nostalgic. Medium shot from the side. "
                "Cozy kitchen interior with warm yellow lighting, a stove "
                "with a steaming pot, afternoon sunlight through a window."
            ),
            "narration": "媽媽煮的紅豆沙，\n讓我回憶起四年級…",
            "caption": "紅豆沙的香氣，喚起了回憶",
        },
        {
            "id": 2,
            "image_ref": "panel2_walking",
            "characters": ["Wenwen"],
            "scene": (
                "Scene: A girl walks to school on a sunny morning carefully "
                "carrying a small clear plastic bag of red beans with both "
                "hands. Wenwen is walking carefully with a concentrated "
                "expression, cupping the bag gently. Bright and cheerful. "
                "Medium shot. Sunny morning street with blue sky, fluffy "
                "clouds, a school building visible in the background."
            ),
            "narration": "那天，我帶了紅豆回校\n做濾水器實驗…",
            "caption": "小心翼翼捧著紅豆上學去",
        },
        {
            "id": 3,
            "image_ref": "panel3_spill",
            "characters": ["Wenwen", "Xiaoling"],
            "scene": (
                "Scene: A girl gets bumped from behind at a classroom doorway "
                "and red beans scatter everywhere. Wenwen is shocked, her "
                "plastic bag slipping from her hands, red beans flying through "
                "the air. Xiaoling stands behind with a surprised expression, "
                "hands raised apologetically. Dramatic and shocking. Dynamic "
                "medium shot from slightly below. School classroom doorway, "
                "red beans scattered all over the floor in mid-air."
            ),
            "narration": "小玲突然從背後碰了我一下——\n紅豆倒了一地！",
            "caption": "紅豆散落一地！",
            "sfx": "啪！",
        },
        {
            "id": 4,
            "image_ref": "panel4_argument",
            "characters": ["Wenwen", "Xiaoling"],
            "scene": (
                "Scene: Two girls face each other angrily in a classroom. "
                "Wenwen is pointing her finger with an angry expression and "
                "furrowed brows. Xiaoling is raising both hands defensively "
                "with a worried expression. Red beans scattered on the floor "
                "between them. Tense and confrontational. Medium wide shot. "
                "Classroom interior with a blackboard in the background."
            ),
            "narration": None,
            "caption": "你一句，我一句，吵得可厲害了",
            "sfx": "爭吵！",
            "wide": True,
            "speech_bubbles": [
                {"text": "你是故意的！", "position": "left"},
                {"text": "對不起，我不是故意的！", "position": "right"},
            ],
        },
        {
            "id": 5,
            "image_ref": "panel5_apology",
            "characters": ["Wenwen", "Xiaoling"],
            "scene": (
                "Scene: A girl apologizes to her friend in a school garden. "
                "Wenwen is bowing slightly with hands clasped together, "
                "looking sincere and regretful. Xiaoling is standing with "
                "a touched surprised expression, reaching out her hand. "
                "Emotional and warm. Medium shot. School garden with trees, "
                "a bench, warm soft sunlight filtering through leaves."
            ),
            "narration": "過了幾天，我鼓起勇氣\n向小玲道歉了…",
            "caption": "鼓起勇氣，打破沉默",
            "speech_bubbles": [
                {"text": "小玲，對不起…\n我不應該那樣說你", "position": "left", "style": "apology"},
            ],
        },
        {
            "id": 6,
            "image_ref": "panel6_reconciliation",
            "characters": ["Wenwen", "Xiaoling"],
            "scene": (
                "Scene: Two girls walk together happily with arms linked. "
                "Wenwen and Xiaoling are smiling brightly, walking side by "
                "side, arms linked together. Joyful and heartwarming. "
                "Medium wide shot. Bright sunny school garden with flowers, "
                "butterflies, and warm golden sunlight."
            ),
            "narration": "最後，我們互相原諒了對方。\n朋友之間，應該互相包容。",
            "caption": "互相包容，友誼長存 ♥",
        },
    ],
}

# ═══════════════════════════════════════════════
# CORE LOGIC — 不需要修改
# ═══════════════════════════════════════════════

def build_prompt(panel, characters_dict):
    """組合完整 prompt = STYLE_LOCK + CHARACTER_BLOCK + SCENE_BLOCK"""
    # 角色描述（只包含出場角色，順序固定）
    char_descs = []
    for name in panel["characters"]:
        if name in characters_dict:
            char_descs.append(characters_dict[name])
    char_block = " ".join(char_descs)

    # 場景描述
    scene_block = panel["scene"]

    # 組合
    return f"{STYLE_LOCK}\n\n{char_block}\n\n{scene_block}"


def submit_generation(prompt):
    """提交圖像生成任務，返回 taskId"""
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    r = httpx.post(
        f"{BASE_URL}/flux/kontext/generate",
        headers=headers,
        json={
            "prompt": prompt,
            "enableTranslation": False,
            "aspectRatio": "1:1",
            "outputFormat": "jpeg",
            "promptUpsampling": False,
            "model": "flux-kontext-pro",
            "safetyTolerance": 2,
        },
        timeout=30,
    )
    data = r.json()
    if data.get("code") == 200:
        return data["data"]["taskId"]
    else:
        raise Exception(f"Submit failed: {data}")


def poll_result(task_id, max_attempts=20, interval=5):
    """輪詢任務結果，返回圖片 URL"""
    headers = {"Authorization": f"Bearer {API_KEY}"}
    for attempt in range(max_attempts):
        time.sleep(interval)
        r = httpx.get(
            f"{BASE_URL}/flux/kontext/record-info",
            headers=headers,
            params={"taskId": task_id},
            timeout=15,
        )
        data = r.json()
        flag = data.get("data", {}).get("successFlag")
        if flag == 1:
            return data["data"]["response"]["resultImageUrl"]
        elif flag in [2, 3]:
            err = data.get("data", {}).get("errorMessage", "unknown")
            raise Exception(f"Generation failed: {err}")
    raise Exception(f"Timeout after {max_attempts} attempts")


def download_image(url, filepath):
    """下載圖片到本地"""
    r = httpx.get(url, timeout=30, follow_redirects=True)
    if r.status_code == 200:
        with open(filepath, "wb") as f:
            f.write(r.content)
        return len(r.content)
    raise Exception(f"Download failed: HTTP {r.status_code}")


def generate_comic(config, output_dir=OUTPUT_DIR):
    """完整生成流程"""
    os.makedirs(output_dir, exist_ok=True)

    panels = config["panels"]
    chars = config["characters"]
    total = len(panels)

    print(f"=== 漫畫生成開始 ===")
    print(f"故事: {config['title']}")
    print(f"作者: {config['author']}")
    print(f"分鏡數: {total} 格")
    print(f"預計 Credit 用量: {total}")
    print()

    # Phase 1: 組合 prompts 並提交
    task_ids = {}
    for panel in panels:
        prompt = build_prompt(panel, chars)
        ref = panel["image_ref"]
        print(f"[{panel['id']}/{total}] 提交: {ref}")
        try:
            task_id = submit_generation(prompt)
            task_ids[ref] = task_id
            print(f"  -> taskId: {task_id}")
        except Exception as e:
            print(f"  -> ERROR: {e}")
        time.sleep(1)  # rate limit

    # Phase 2: 輪詢 + 下載
    print(f"\n=== 等待生成結果 ===")
    images = {}
    for ref, task_id in task_ids.items():
        print(f"  輪詢 {ref}...")
        try:
            url = poll_result(task_id)
            filepath = os.path.join(output_dir, f"{ref}.jpg")
            size = download_image(url, filepath)
            images[ref] = filepath
            print(f"  ✅ {ref}: {size/1024:.1f}KB -> {filepath}")
        except Exception as e:
            print(f"  ❌ {ref}: {e}")

    print(f"\n=== 完成: {len(images)}/{total} 格成功 ===")
    return images


# ═══════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════

if __name__ == "__main__":
    # 預覽 prompts（不消耗 credit）
    if "--preview" in sys.argv:
        print("=== PROMPT 預覽（不消耗 credit）===\n")
        for panel in STORY_CONFIG["panels"]:
            prompt = build_prompt(panel, STORY_CONFIG["characters"])
            print(f"--- Panel {panel['id']}: {panel['image_ref']} ---")
            print(prompt[:300] + "..." if len(prompt) > 300 else prompt)
            print()
        print(f"總共 {len(STORY_CONFIG['panels'])} 格，將消耗 {len(STORY_CONFIG['panels'])} credits")
    else:
        generate_comic(STORY_CONFIG)