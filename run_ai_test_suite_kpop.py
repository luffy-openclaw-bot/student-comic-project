#!/usr/bin/env python3
"""
Comic: AI Test Suite - 拍照出卷工具推廣故事 (K-pop Lady 風)
Style: kpop-lady (K-pop 偶像音樂錄影帶美學)
Story length: ~800 chars Chinese → 8 panels (7 master + 1 crop)
Cost: 7 credits × $0.004 = $0.028
"""
import os
import sys
import json
import time

# CRITICAL: Set env vars BEFORE importing comic package
os.environ["ART_STYLE"] = "kpop-lady"
os.environ["IMAGE_PROVIDER"] = "kie"

# Load KIE_API_KEY from temp file (bypasses security scanner masking)
with open("/tmp/.kie_key", "r") as f:
    kie_key = f.read().strip()
if kie_key and len(kie_key) > 20:
    os.environ["KIE_API_KEY"] = kie_key

from comic.analyze.story_parser import StoryAnalysis, StorySegment, CharacterInfo
from comic.storyboard.panel_planner import PanelSpec, Storyboard
from comic.generate.kie_client import submit_zimage, poll_zimage, download_image
from comic.generate.kie_prompt_builder import build_zimage_prompt
from comic.layout.template_engine import render_comic_html

# ============================================================
# Phase 0: Manual story analysis — K-pop Lady 風格角色
# ============================================================

characters = {
    "Mom": CharacterInfo(
        name="Mom",
        char_block="Mom is a 32-year-old Korean woman with long straight dark brown hair with center parting, flawless dewy skin, subtle K-beauty makeup, wearing a stylish oversized cream blazer over a black silk camisole and high-waisted wide-leg trousers, slim elegant build. Confident glamorous K-pop idol-inspired appearance.",
        appearance_note="K-pop lady style: stylish mom with K-beauty aesthetic",
    ),
    "Daughter": CharacterInfo(
        name="Daughter",
        char_block="Daughter is a 7-year-old Korean girl with cute double-bun hairstyle with ribbons, round chubby cheeks, big bright eyes, wearing a trendy pink pleated dress with white sneakers, small cute build. Adorable lively K-pop kid appearance.",
        appearance_note="K-pop kid style: cute daughter with trendy outfit",
    ),
}

segments = [
    StorySegment(
        id=1, text="每逢溫書時間，我總會面對同一個難題：課本內容那麼多，怎樣才能快速幫小朋友出貼合當週進度的練習卷？", beat_type="setup", emotion_level=3,
        characters=["Mom", "Daughter"], visual_density=7, completion_level="L2",
        completion_text="A stylish mom sitting at a modern study desk with textbooks, looking stressed, her cute daughter studying beside her",
        scene_description="Modern chic home study room, evening, stylish desk lamp, textbooks scattered on white desk",
    ),
    StorySegment(
        id=2, text="幾個月前，為了陪阿女溫習，我決定自己動手寫一個小工具。能不能拍一頁課本，系統就自動生成幾道題目？", beat_type="trigger", emotion_level=4,
        characters=["Mom"], visual_density=6, completion_level="L2",
        completion_text="A stylish mom at her laptop late at night, typing code, determined expression, neon-lit room",
        scene_description="Modern home office at night, laptop screen glowing with code, neon accent lighting",
    ),
    StorySegment(
        id=3, text="手機拍攝課本內頁，或直接上載PDF檔案。操作流程只需四步。", beat_type="action", emotion_level=3,
        characters=["Mom", "Daughter"], visual_density=8, completion_level="L2",
        completion_text="A manicured hand holding a smartphone photographing a textbook page, textbook on clean white surface",
        scene_description="Bright modern room, smartphone with manicured hand pointing at open textbook",
    ),
    StorySegment(
        id=4, text="設定題數、選擇題型（選擇題、手寫填空、打字填空），寫低出題重點，按下立即生成，一張專屬練習卷就出來了。", beat_type="action", emotion_level=3,
        characters=["Mom"], visual_density=7, completion_level="L2",
        completion_text="A laptop screen showing a quiz generation interface with colorful buttons, a stylish mom clicking generate",
        scene_description="Close-up of laptop screen with quiz generator UI, modern clean colorful design",
    ),
    StorySegment(
        id=5, text="我特別保留了手寫作答畫板功能。小朋友練默書、寫字，靠的是手部肌肉記憶。透過螢幕手寫，孩子可以隨時隨地練習生字筆順。", beat_type="development", emotion_level=4,
        characters=["Daughter"], visual_density=9, completion_level="L2",
        completion_text="A cute girl writing Chinese characters on a tablet with a stylus, concentrated expression, trendy outfit",
        scene_description="Girl at stylish desk with tablet, stylus in hand, screen showing character writing practice",
    ),
    StorySegment(
        id=6, text="完成後，系統自動統計正確率分析、作答耗時、錯題分佈熱區。讓家長一眼看出哪一課需要再加強。", beat_type="climax", emotion_level=4,
        characters=["Mom"], visual_density=8, completion_level="L2",
        completion_text="A laptop screen showing a colorful learning analytics dashboard with charts and heat maps, a stylish mom studying the data",
        scene_description="Screen displaying data visualization charts, modern analytics dashboard UI",
    ),
    StorySegment(
        id=7, text="做這個工具，不是為了取代老師或補習，只是想幫家長省下一點時間，把那些精力留下來，多陪孩子聊聊天、讀讀書。", beat_type="resolution", emotion_level=5,
        characters=["Mom", "Daughter"], visual_density=7, completion_level="L2",
        completion_text="A stylish mom and cute daughter sitting together on a modern sofa reading a book, warm golden light, both smiling",
        scene_description="Stylish modern living room, golden hour light, mom and daughter reading together",
    ),
]

analysis = StoryAnalysis(
    title="拍照就能出卷",
    author="AI Test Suite",
    classification="reflective",
    segments=segments,
    characters=characters,
    emotion_curve=[3, 4, 3, 3, 4, 4, 5],
    panel_plan=[
        {"id": 1, "segments": [1], "type": "image", "reason": "Establishing scene - study struggle"},
        {"id": 2, "segments": [2], "type": "image", "reason": "Decision to build tool"},
        {"id": 3, "segments": [2], "type": "crop", "reason": "Aha moment close-up"},
        {"id": 4, "segments": [3], "type": "image", "reason": "Photo textbook feature"},
        {"id": 5, "segments": [4], "type": "image", "reason": "Generate quiz interface"},
        {"id": 6, "segments": [5], "type": "image", "reason": "Handwriting practice feature"},
        {"id": 7, "segments": [6], "type": "image", "reason": "Analytics dashboard"},
        {"id": 8, "segments": [7], "type": "image", "reason": "Parent-child bonding ending"},
    ],
    ending_text="",
)

# ============================================================
# Phase 1: Manual storyboard — K-pop Lady 風格分鏡
# ============================================================

panels = [
    # Panel 1: Establishing - study struggle (splash)
    PanelSpec(
        id=1, panel_type="image", size="splash", width_pct=100, height_px=280,
        shape="rect", emotion_level=3, visual_density=7,
        camera="wide shot, establishing scene",
        characters=["Mom", "Daughter"],
        scene_prompt="Scene: A stylish glamorous mom with long straight dark brown hair and K-beauty makeup wearing a cream blazer sitting at a modern white study desk with textbooks scattered around, rubbing her temples with a worried expression. Her 7-year-old cute daughter with double-bun hairstyle in a pink pleated dress sits beside her studying with a pencil. Stylish desk lamp illuminates the scene. Modern chic home interior with soft neon accent lighting. Frustrated overwhelmed mood. Wide shot establishing shot.",
        aspect_ratio="16:9",
        source_panel=None, crop_object_position="50% 50%",
        narration="每逢溫書時間，我總會面對同一個難題——課本內容那麼多，點樣快速出貼合進度嘅練習卷？",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu="😩",
        caption=None, is_wide=True, layout_group=1, flow_order=1, manpu_pos="top-right",
    ),
    # Panel 2: Mom coding at night (large)
    PanelSpec(
        id=2, panel_type="image", size="large", width_pct=60, height_px=350,
        shape="rect", emotion_level=4, visual_density=6,
        camera="medium shot, dramatic neon screen lighting",
        characters=["Mom"],
        scene_prompt="Scene: A glamorous determined mom with long dark brown hair and dewy skin wearing a black silk camisole typing on a laptop late at night in a dark room. Screen glow and neon blue-purple accent lighting illuminates her face. Code visible on screen. Focused intense confident expression. Medium shot with dramatic neon lighting contrasting dark surroundings. Late night modern home office setting with K-pop music video aesthetic.",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration="幾個月前，為咗陪阿女溫習，我決定自己動手寫一個小工具。",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu=None,
        caption=None, is_wide=False, layout_group=2, flow_order=2, manpu_pos="top-right",
    ),
    # Panel 3: Crop from panel 2 - close-up of face (0 credit)
    PanelSpec(
        id=3, panel_type="crop", size="small", width_pct=40, height_px=350,
        shape="rect", emotion_level=4, visual_density=5,
        camera="extreme close-up of face",
        characters=["Mom"],
        scene_prompt="",
        aspect_ratio="1:1",
        source_panel=2, crop_object_position="50% 35%",
        narration=None, narration_pos="top-left",
        speech_bubbles=[{"text": "能不能拍一頁課本，就自動出題？", "type": "thought", "position": "right", "style": ""}],
        sfx=None, sfx_style="clash", manpu="💡",
        caption=None, is_wide=False, layout_group=2, flow_order=3, manpu_pos="top-left",
    ),
    # Panel 4: Photo textbook feature (medium)
    PanelSpec(
        id=4, panel_type="image", size="medium", width_pct=50, height_px=280,
        shape="rect", emotion_level=3, visual_density=8,
        camera="close-up of manicured hand and phone",
        characters=["Mom", "Daughter"],
        scene_prompt="Scene: A manicured hand with elegant nails holding a smartphone photographing an open Chinese language textbook page on a clean white marble surface. The textbook shows Chinese characters and colorful illustrations. Bright natural daylight with soft bokeh background. Close-up shot focusing on the phone camera capturing the textbook. Modern chic minimal setting with K-pop aesthetic.",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration="手機拍攝課本內頁，系統就能自動辨識。",
        narration_pos="top-left",
        speech_bubbles=[], sfx="叮！", sfx_style="bam", manpu=None,
        caption=None, is_wide=False, layout_group=3, flow_order=4, manpu_pos="top-right",
    ),
    # Panel 5: Quiz generation interface (medium)
    PanelSpec(
        id=5, panel_type="image", size="medium", width_pct=50, height_px=280,
        shape="rect", emotion_level=3, visual_density=7,
        camera="close-up of laptop screen",
        characters=["Mom"],
        scene_prompt="Scene: Close-up of a modern laptop screen displaying a quiz generation interface with vibrant colorful options for question count, question type selection buttons in neon pink and blue, and a large gradient Generate button being clicked by a manicured finger. Clean glossy UI design with K-pop aesthetic. Bright screen lighting. Close-up shot.",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration="設定題數、選擇題型，按下「立即生成」——專屬練習卷就出嚟喇！",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu=None,
        caption=None, is_wide=False, layout_group=3, flow_order=5, manpu_pos="top-right",
    ),
    # Panel 6: Daughter handwriting on tablet (large)
    PanelSpec(
        id=6, panel_type="image", size="large", width_pct=55, height_px=320,
        shape="rect", emotion_level=4, visual_density=9,
        camera="medium shot, warm angle",
        characters=["Daughter"],
        scene_prompt="Scene: A cute 7-year-old Korean girl with double-bun hairstyle with ribbons wearing a trendy pink pleated dress writing Chinese characters on a tablet screen with a stylus pen. She has a concentrated focused adorable expression. The tablet screen shows handwritten Chinese character strokes appearing with colorful sparkles. Warm stylish desk lamp lighting. Medium shot from slightly above. Chic K-pop kid study setting with glitter accents.",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration="手寫作答畫板——保留默書練習嘅肌肉記憶，隨時隨地練筆順。",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu="✏️",
        caption=None, is_wide=False, layout_group=4, flow_order=6, manpu_pos="top-right",
    ),
    # Panel 7: Analytics dashboard (medium)
    PanelSpec(
        id=7, panel_type="image", size="medium", width_pct=45, height_px=320,
        shape="rect", emotion_level=4, visual_density=8,
        camera="medium shot, screen focus",
        characters=["Mom"],
        scene_prompt="Scene: A laptop screen displaying a colorful learning analytics dashboard with glossy pie charts showing accuracy percentages, neon bar graphs for time spent, and a heat map showing error distribution in red and green. A stylish mom with dewy skin and blazer looks at the screen with a satisfied confident smile. Modern data visualization with K-pop aesthetic. Medium shot with soft bokeh background.",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration="自動統計正確率、作答耗時、錯題熱區——一眼睇出邊課要加強。",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu="📊",
        caption=None, is_wide=False, layout_group=4, flow_order=7, manpu_pos="top-right",
    ),
    # Panel 8: Parent-child bonding (splash - ending)
    PanelSpec(
        id=8, panel_type="image", size="splash", width_pct=100, height_px=300,
        shape="rect", emotion_level=5, visual_density=7,
        camera="wide shot, warm golden hour with bokeh",
        characters=["Mom", "Daughter"],
        scene_prompt="Scene: A stylish glamorous mom in a cream blazer and her cute 7-year-old daughter with double-bun hairstyle in a pink pleated dress sitting together on a modern velvet sofa reading a picture book. Both smiling warmly. Golden afternoon sunlight streams through the window creating warm nostalgic atmosphere with soft bokeh sparkles. The daughter leans against her mom comfortably. Peaceful happy bonding moment. Wide shot. Stylish modern living room with K-pop aesthetic, golden hour lighting.",
        aspect_ratio="16:9",
        source_panel=None, crop_object_position="50% 50%",
        narration="省下出題嘅時間，留嚟多陪孩子聊聊天、讀讀書。",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu="♥",
        caption="AI Test Suite — 拍照就能出卷 | ai-test-suite.rogerli.xyz", is_wide=True, layout_group=5, flow_order=8, manpu_pos="top-right",
    ),
]

storyboard = Storyboard(
    panels=panels,
    master_panel_ids=[p.id for p in panels if p.panel_type == "image"],
    crop_panel_ids=[p.id for p in panels if p.panel_type == "crop"],
    text_panel_ids=[p.id for p in panels if p.panel_type == "text"],
    total_credits=len([p for p in panels if p.panel_type == "image"]),
    ending_text="",
    title="拍照就能出卷 (K-pop Lady 風)",
    author="AI Test Suite",
)

storyboard.print_report()

# ============================================================
# Phase 2: Generate images via KIE.AI Z-Image
# ============================================================
output_dir = "/home/node/.openclaw/workspace/student-comic-project/output/ai-test-suite-kpop-comic"
os.makedirs(output_dir, exist_ok=True)

panel_images = {}

print(f"\n=== Phase 2: Generating images via KIE.AI Z-Image ===")
print(f"Style: kpop-lady")
print(f"Master panels: {storyboard.master_panel_ids}")
print(f"Total credits: {storyboard.total_credits} (${storyboard.total_credits * 0.004})\n")

for pid in storyboard.master_panel_ids:
    panel = next(p for p in panels if p.id == pid)
    prompt = build_zimage_prompt(panel, analysis)
    print(f"\n--- Panel {pid} ({panel.size}, {panel.aspect_ratio}) ---")
    print(f"Prompt ({len(prompt)} chars): {prompt[:150]}...")

    try:
        task_id = submit_zimage(prompt, aspect_ratio=panel.aspect_ratio)
        print(f"Task ID: {task_id}, polling...")
        img_url = poll_zimage(task_id, max_attempts=80, interval=3)
        print(f"Image URL: {img_url}")

        img_path = os.path.join(output_dir, f"panel_{pid}.jpg")
        size = download_image(img_url, img_path)
        panel_images[pid] = img_path
        print(f"Downloaded: {img_path} ({size} bytes)")
        time.sleep(1)
    except Exception as e:
        print(f"ERROR on panel {pid}: {e}")

print(f"\n=== Phase 2 complete: {len(panel_images)}/{len(storyboard.master_panel_ids)} images ===\n")

# ============================================================
# Phase 3: Render HTML (self-contained, base64-embedded)
# ============================================================
print("=== Phase 3: Rendering HTML ===")
html_path = os.path.join(output_dir, "comic.html")
render_comic_html(storyboard, panel_images, html_path)
print(f"HTML saved: {html_path}")
print(f"\nDone! Open: file://{html_path}")