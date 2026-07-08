#!/usr/bin/env python3
"""
你見過原子未？— Lego 積木比喻原子科普漫畫 (zh-HK)
10 panels: 8 master images + 2 crop panels
Style: Ghibli children's educational manga
"""
import os, sys, time, json, re
sys.path.insert(0, '/home/node/.openclaw/workspace/student-comic-project')

from pathlib import Path
from comic.storyboard.panel_planner import PanelSpec, Storyboard
from comic.analyze.story_parser import StorySegment, CharacterInfo
from comic.generate.kie_client import submit_zimage, poll_zimage, download_image
from comic.layout.template_engine import render_comic_html
from comic.config import OUTPUT_DIR

# ── Output (use project OUTPUT_DIR) ─────────────────────────────────────────
OUT_DIR = OUTPUT_DIR / "atom-lego"
OUT_DIR.mkdir(parents=True, exist_ok=True)
PANELS_DIR = OUT_DIR / "panels"
PANELS_DIR.mkdir(exist_ok=True)

# ── Style: Ghibli educational manga (compact for Z-Image 1000-char limit) ─────
STYLE_COMPACT = (
    "Children's educational manga illustration, Ghibli-inspired, clean cel-shading, "
    "warm pastel colors, large expressive eyes, round faces, soft lighting, "
    "no text, single illustration, digital painting, warm nostalgic tone."
)

# ── Panels ───────────────────────────────────────────────────────────────────
# id=int, emotion_level=int(1-3), characters=list[str], speech_bubbles=list[dict]
# sfx=str|null, sfx_style=str, crop_object_position=str, source_panel=int|null
panels = [

    # ── P1: Title splash (wide) ────────────────────────────────────────────
    PanelSpec(id=1, panel_type="image", size="splash", width_pct=100, height_px=380,
              shape="wide", emotion_level=3, visual_density=8, camera="wide shot",
              characters=[],
              scene_prompt="Scene: A magical wide cosmic playground in deep space filled with giant colorful "
                           "floating Lego-style blocks in soft pastel rainbow colors — pink, mint, lavender, "
                           "peach — glowing gently, with tiny friendly atom characters made of bright glowing "
                           "spheres playing and dancing around the blocks, warm golden stardust everywhere, "
                           "a sense of playful wonder. High angle overview. NO text in image.",
              aspect_ratio="16:9",
              narration="你見過原子未？🧱✨",
              narration_pos="bottom-center",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu="💫", manpu_pos="top-right",
              caption=None, is_wide=True, layout_group=1, flow_order=1,
              crop_zoom=180, crop_region=None, crop_object_position="",
              source_panel=None),

    # ── P2: Lego blocks — everything is made of building blocks ───────────
    PanelSpec(id=2, panel_type="image", size="large", width_pct=65, height_px=340,
              shape="square", emotion_level=3, visual_density=8, camera="medium shot",
              characters=[],
              scene_prompt="Scene: A warm cozy child's bedroom — a smartphone on a wooden desk, "
                           "a glass of water with a straw, a potted leafy green plant, a happy child "
                           "with arms spread wide smiling — all made entirely of colorful bright Lego "
                           "blocks, every object softly glowing with the warm light of imagination, "
                           "pastel colors, Ghibli gentle aesthetic. NO text in image.",
              aspect_ratio="1:1",
              narration="你試下想像吓——\n身邊所有嘢，\n例如部電話、一杯水、一棵樹……\n全部都係由一粒粒\n小小積木砌成！🧱",
              narration_pos="top-left",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu="🤔", manpu_pos="top-right",
              caption=None, is_wide=False, layout_group=2, flow_order=2,
              crop_zoom=180, crop_region=None, crop_object_position="",
              source_panel=None),

    # ── P2c: Crop — child's wonder ────────────────────────────────────────
    PanelSpec(id=3, panel_type="image", size="small", width_pct=30, height_px=340,
              shape="square", emotion_level=3, visual_density=6, camera="close-up",
              characters=[],
              scene_prompt="Scene: Close-up of a happy curious child with large expressive Ghibli eyes "
                           "looking up in wonder, holding a colorful Lego brick in their hands, "
                           "soft warm light illuminating their amazed face, pastel dreamy atmosphere. NO text in image.",
              aspect_ratio="1:1",
              narration="一粒沙入面\n有幾多原子？",
              narration_pos="top-left",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu=None, manpu_pos="top-right",
              caption=None, is_wide=False, layout_group=2, flow_order=3,
              crop_zoom=220, crop_region="right", crop_object_position="82% 50%",
              source_panel=2),

    # ── P3: Cutting into the ultimate tiny building block ────────────────
    PanelSpec(id=4, panel_type="image", size="large", width_pct=65, height_px=340,
              shape="square", emotion_level=4, visual_density=9, camera="macro close-up",
              characters=[],
              scene_prompt="Scene: A magical macro sequence showing a colourful Lego block being "
                           "cut and sliced by invisible cosmic scissors, revealing increasingly tiny "
                           "glowing spheres inside — from big bricks to small particles to tiny dots "
                           "to microscopic glowing atom spheres, each step more magical and wondrous, "
                           "golden light bursting from each layer, pastel rainbow colours, awe-inspiring. NO text in image.",
              aspect_ratio="1:1",
              narration="不斷切開、切開……\n切到極細極細，\n細到放大鏡都睇唔到……\n就會剩低\n一粒粒最細嘅\n「終極小積木」！⚡",
              narration_pos="top-left",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu="⚡", manpu_pos="top-right",
              caption=None, is_wide=False, layout_group=3, flow_order=4,
              crop_zoom=180, crop_region=None, crop_object_position="",
              source_panel=None),

    # ── P4: Inside an atom — the playground ────────────────────────────────
    PanelSpec(id=5, panel_type="image", size="large", width_pct=65, height_px=340,
              shape="square", emotion_level=3, visual_density=9, camera="medium shot",
              characters=[],
              scene_prompt="Scene: A beautiful magical micro playground representing the inside of an atom — "
                           "a giant glowing red cylinder tower in the exact centre (the nucleus, with a warm "
                           "friendly smiling face), three glowing golden orbital rings circling around it at "
                           "different angles, with tiny cute glowing yellow electron characters running fast "
                           "along the rings like children playing tag around the tower, soft pastel purple-blue "
                           "cosmic background with twinkling stars, warm magical lighting, Ghibli aesthetic. NO text in image.",
              aspect_ratio="1:1",
              narration="原子入面係點樣嘅呢？\n"
                        "🌞 中間（原子核）：\n"
                        "    住住啲重嘅「質子」同「中子」\n"
                        "🏃‍♂️ 外面（電子）：\n"
                        "    電子圍住個中心快速度跑～",
              narration_pos="top-left",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu="⚛️", manpu_pos="top-right",
              caption=None, is_wide=False, layout_group=4, flow_order=5,
              crop_zoom=180, crop_region=None, crop_object_position="",
              source_panel=None),

    # ── P4c: Crop — electrons running fast ────────────────────────────────
    PanelSpec(id=6, panel_type="image", size="small", width_pct=30, height_px=340,
              shape="square", emotion_level=3, visual_density=8, camera="close-up",
              characters=[],
              scene_prompt="Scene: Close-up of cute tiny glowing electron characters racing around "
                           "a glowing orbital ring, leaving golden spark trails behind them, big happy "
                           "expressions on their tiny round faces, cosmic playground, dreamy pastel light. NO text in image.",
              aspect_ratio="1:1",
              narration="就好似\n小朋友圍住大圓柱\n玩抓人遊戲！🎠",
              narration_pos="top-left",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu=None, manpu_pos="top-right",
              caption=None, is_wide=False, layout_group=4, flow_order=6,
              crop_zoom=220, crop_region="right", crop_object_position="80% 50%",
              source_panel=5),

    # ── P5: Hydrogen + Oxygen = Water (master) ────────────────────────────
    PanelSpec(id=7, panel_type="image", size="large", width_pct=65, height_px=340,
              shape="square", emotion_level=3, visual_density=8, camera="medium shot",
              characters=[],
              scene_prompt="Scene: A magical friendly science scene — on the left a cute smiling blue "
                           "hydrogen atom character (small, with an H badge) reaching out a hand, on the "
                           "right a cute smiling red oxygen atom character (larger, with an O badge) "
                           "reaching out a hand, both glowing warmly, golden energy connecting their hands "
                           "as they join together, transforming into a beautiful sparkling glass of water "
                           "with sparkles and mist, soft pastel colours, magical transformation, "
                           "Ghibli wonder. NO text in image.",
              aspect_ratio="1:1",
              narration="氫原子 + 氧原子\n手拖手\n就會變成\n我哋飲嘅 💧 水！",
              narration_pos="top-left",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu="💧", manpu_pos="top-right",
              caption=None, is_wide=False, layout_group=5, flow_order=7,
              crop_zoom=180, crop_region=None, crop_object_position="",
              source_panel=None),

    # ── P5c: Crop — water glass sparkle ──────────────────────────────────
    PanelSpec(id=8, panel_type="image", size="small", width_pct=30, height_px=340,
              shape="square", emotion_level=3, visual_density=7, camera="close-up",
              characters=[],
              scene_prompt="Scene: Extreme close-up of a sparkling crystal-clear glass of water with "
                           "magical blue sparkles and tiny stars floating in the water, gentle "
                           "light refracting through the surface creating tiny rainbows, dreamy "
                           "and magical, soft pastel blue tones. NO text in image.",
              aspect_ratio="1:1",
              narration="一杯清清凉凉嘅水\n就係原子做成嘅！",
              narration_pos="top-left",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu=None, manpu_pos="top-right",
              caption=None, is_wide=False, layout_group=5, flow_order=8,
              crop_zoom=220, crop_region="right", crop_object_position="80% 50%",
              source_panel=7),

    # ── P6: Oxygen in air + Iron atoms ───────────────────────────────────
    PanelSpec(id=9, panel_type="image", size="large", width_pct=65, height_px=340,
              shape="square", emotion_level=2, visual_density=7, camera="medium shot",
              characters=[],
              scene_prompt="Scene: A split whimsical scene — LEFT side shows a child breathing in "
                           "soft blue oxygen atom characters floating gently into their mouth and lungs, "
                           "with tiny sparkly air molecules visible in pastel blue; RIGHT side shows "
                           "a row of hard metallic iron nail characters standing side by side, each "
                           "with a friendly face, grey-silver metallic sheen with warm highlights, "
                           "they look solid and heavy but still have cute faces, Ghibli aesthetic. NO text in image.",
              aspect_ratio="1:1",
              narration="🎈 氧原子：\n    我哋每次呼吸\n    吸入去嘅空氣\n🧲 鐵原子：\n    排排坐\n    就變成硬邦邦嘅鐵釘",
              narration_pos="top-left",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu="🌬️", manpu_pos="top-right",
              caption=None, is_wide=False, layout_group=6, flow_order=9,
              crop_zoom=180, crop_region=None, crop_object_position="",
              source_panel=None),

    # ── P7: Closing splash — the great atomic dance ───────────────────────
    PanelSpec(id=10, panel_type="image", size="splash", width_pct=100, height_px=400,
              shape="wide", emotion_level=3, visual_density=9, camera="wide shot",
              characters=[],
              scene_prompt="Scene: A breathtaking magical wide cosmic playground — billions of colorful "
                           "glowing atom characters of all sizes dancing joyfully together in warm golden "
                           "cosmic space, hydrogen atoms and oxygen atoms and carbon atoms all holding "
                           "hands forming a vast cosmic web of light, children below in a field looking "
                           "up at the magical atomic dance above, pastel rainbow colours, firefly-like "
                           "glowing particles everywhere, Ghibli wonder and awe, peaceful harmony. "
                           "Wide establishing view. NO text in image.",
              aspect_ratio="16:9",
              narration=None,
              narration_pos="bottom-center",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu="🌟", manpu_pos="top-right",
              caption="所以，原子就係組成\n呢個大千世界嘅\n最基本小積木！✨",
              is_wide=True, layout_group=7, flow_order=10,
              crop_zoom=180, crop_region=None, crop_object_position="",
              source_panel=None),
]

storyboard = Storyboard(
    title="你見過原子未？",
    author="AI 科普教室",
    panels=panels,
    master_panel_ids=[p.id for p in panels if p.panel_type == "image"],
    crop_panel_ids=[],
    text_panel_ids=[],
    total_credits=8,
    ending_text="萬物皆係原子之舞 ✨",
)

master_panels = [p for p in panels if p.panel_type == "image"]
print(f"Total master panels: {len(master_panels)}")
print(f"Total panels: {len(panels)}")

# ── Build full prompt for each master panel ──────────────────────────────────
def build_prompt(panel: PanelSpec) -> str:
    scene = panel.scene_prompt
    return f"{STYLE_COMPACT}\n\n{scene}"

# ── Submit image generation ───────────────────────────────────────────────────
def main():
    print("\n=== Submitting image generation ===")
    task_ids = {}
    for panel in master_panels:
        prompt = build_prompt(panel)
        print(f"\nPanel {panel.id} ({panel.size}): {prompt[:80]}...")
        task_id = submit_zimage(prompt, aspect_ratio=panel.aspect_ratio)
        task_ids[panel.id] = task_id
        print(f"  task_id={task_id}")
        time.sleep(1.5)  # avoid rate limit

    # ── Poll and download ────────────────────────────────────────────────────
    print("\n=== Polling for results ===")
    results = {}
    failed = []
    for panel_id, task_id in task_ids.items():
        print(f"Polling panel {panel_id} (task={task_id})...")
        try:
            result_url = poll_zimage(task_id, max_attempts=50, interval=4)
            results[panel_id] = result_url
            img_path = PANELS_DIR / f"panel_{panel_id:02d}.jpg"
            download_image(result_url, str(img_path))
            print(f"  Saved: {img_path}")
        except Exception as e:
            print(f"  FAILED: {e}")
            failed.append(panel_id)
        time.sleep(1)

    print(f"\nGenerated {len(results)}/{len(master_panels)} images")
    if failed:
        print(f"Failed panels: {failed}")

    # ── Build HTML ───────────────────────────────────────────────────────────
    html_path = OUT_DIR / "comic-storyboard.html"

    # Build panel image map
    panel_images = {}
    for panel in panels:
        if panel.panel_type == "image":
            src = PANELS_DIR / f"panel_{panel.id:02d}.jpg"
            if src.exists():
                panel_images[panel.id] = str(src)

    # Sanitize speech_bubbles None → []
    for p in panels:
        if p.speech_bubbles is None:
            p.speech_bubbles = []

    # Add crop panels from source images
    crop_panels = [p for p in panels if p.panel_type == "image" and p.source_panel is not None]
    for cp in crop_panels:
        src_id = cp.source_panel
        src_path = PANELS_DIR / f"panel_{src_id:02d}.jpg"
        dst_path = PANELS_DIR / f"panel_{cp.id:02d}.jpg"
        if src_path.exists():
            import shutil
            shutil.copy(src_path, dst_path)
            panel_images[cp.id] = str(dst_path)
            print(f"  Crop P{cp.id} copied from P{src_id}")

    # Update master_panel_ids to include crop panels for display
    storyboard_panels_for_html = list(panels)
    storyboard_for_html = Storyboard(
        title=storyboard.title,
        author=storyboard.author,
        panels=storyboard_panels_for_html,
        master_panel_ids=[p.id for p in panels if p.panel_type == "image" and p.source_panel is None],
        crop_panel_ids=[p.id for p in panels if p.panel_type == "image" and p.source_panel is not None],
        text_panel_ids=[],
        total_credits=storyboard.total_credits,
        ending_text=storyboard.ending_text,
    )

    html_content = render_comic_html(
        storyboard=storyboard_for_html,
        panel_images=panel_images,
        output_path=str(html_path),
        meta_base_url="https://comic.apihubs.dev/atom-lego",
    )

    print(f"\nHTML written: {html_path}")
    print(f"Done! {len(panel_images)} images used.")


if __name__ == "__main__":
    main()
