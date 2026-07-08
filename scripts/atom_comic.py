#!/usr/bin/env python3
"""
What is an Atom? — 教育科普漫畫 (zh-HK)
12 panels: 9 master images + 3 crop (free)
Style: Ghibli-inspired children's educational manga
"""
import os, sys, time, json, re
sys.path.insert(0, '/home/node/.openclaw/workspace/student-comic-project')

from pathlib import Path
from comic.storyboard.panel_planner import PanelSpec, Storyboard
from comic.analyze.story_parser import StorySegment, CharacterInfo
from comic.generate.kie_client import submit_zimage, poll_zimage, download_image

# ── Output ────────────────────────────────────────────────────────────────────
OUT_DIR = Path("/home/node/.openclaw/workspace/student-comic-project/comic/output/atom-what-is-atom")
OUT_DIR.mkdir(parents=True, exist_ok=True)
PANELS_DIR = OUT_DIR / "panels"
PANELS_DIR.mkdir(exist_ok=True)

# ── Style: Ghibli educational manga (compact for Z-Image 1000-char limit) ─────
STYLE_COMPACT = (
    "Children's educational manga illustration. Clean line art with soft cel-shading. "
    "Warm gentle pastel colors. Ghibli-inspired children's book aesthetic. "
    "Simplified friendly proportions: large expressive eyes, round soft faces. "
    "Soft diffused lighting. NO text, NO speech bubbles, NO comic panels in the image. "
    "Single standalone illustration only."
)
# No characters needed — this is a science education comic about atoms
CHARACTER_BLOCK = "A soft glowing atom character with a friendly round face, large expressive eyes, tiny electron friends orbiting around it, pastel colors."

# ── Story segments ─────────────────────────────────────────────────────────────
segments = [
    StorySegment(id=1, text="原子係乜嘢？世界是由原子組成，但我哋睇唔到佢哋。",
                 beat_type="setup", emotion_level=2, characters=[],
                 visual_density=6, completion_level="L1",
                 completion_text="一粒沙入面有幾多原子？",
                 scene_description="微觀世界一粒沙嘅比喻"),
    StorySegment(id=2, text="一粒沙入面有幾多原子？比喻：10 億粒沙先等於一粒沙入面嘅原子數量。",
                 beat_type="buildup", emotion_level=3, characters=[],
                 visual_density=7, completion_level="L1",
                 completion_text="一粒沙入面有億萬個原子",
                 scene_description="沙粒比喻"),
    StorySegment(id=3, text="原子內部結構：原子核（質子帶正電 + 中子）喺中間，電子（帶負電）喺外圍軌道圍住原子核轉。",
                 beat_type="development", emotion_level=3, characters=[],
                 visual_density=8, completion_level="L2",
                 completion_text="原子核同電子",
                 scene_description="原子內部結構"),
    StorySegment(id=4, text="原子有幾細？電子軌道直徑約 0.0000000001 米。",
                 beat_type="development", emotion_level=2, characters=[],
                 visual_density=5, completion_level="L1",
                 completion_text="原子非常細",
                 scene_description="原子大小比例"),
    StorySegment(id=5, text="所有嘢都係原子整成——99% 係空嘅空間！",
                 beat_type="development", emotion_level=3, characters=[],
                 visual_density=7, completion_level="L2",
                 completion_text="萬物皆原子",
                 scene_description="萬物由原子組成"),
    StorySegment(id=6, text="元素周期表：118 種元素，每種元素原子構造唔同。",
                 beat_type="development", emotion_level=2, characters=[],
                 visual_density=6, completion_level="L1",
                 completion_text="元素周期表",
                 scene_description="元素周期表"),
    StorySegment(id=7, text="化學反應：原子世紀重新排列組合，唔會憑空消失或出現。",
                 beat_type="development", emotion_level=2, characters=[],
                 visual_density=7, completion_level="L1",
                 completion_text="原子重組",
                 scene_description="化學反應"),
    StorySegment(id=8, text="身體入面嘅原子：我哋身體有碳、氫、氧、氮等原子。",
                 beat_type="development", emotion_level=3, characters=[],
                 visual_density=7, completion_level="L2",
                 completion_text="身體由原子組成",
                 scene_description="人體原子"),
    StorySegment(id=9, text="感悟：原來我哋身體入面嘅原子，係遠古星辰爆炸時製造出嚟嘅！",
                 beat_type="reflection", emotion_level=3, characters=[],
                 visual_density=8, completion_level="L3",
                 completion_text="星辰碎片",
                 scene_description="星辰製造原子"),
    StorySegment(id=10, text="結語：世界由原子組成，原子不斷運動，萬物皆係原子之舞。",
                 beat_type="closure", emotion_level=2, characters=[],
                 visual_density=6, completion_level="L1",
                 completion_text="原子之舞",
                 scene_description="萬物之舞"),
]

# ── Panels ───────────────────────────────────────────────────────────────────
# id=int, emotion_level=int(1-3), characters=list[str], speech_bubbles=list[dict]
# sfx=str|null, sfx_style=str, crop_object_position=str, source_panel=int|null
panels = [
    # ── P1: Title splash (wide) ────────────────────────────────────────────
    PanelSpec(id=1, panel_type="image", size="splash", width_pct=100, height_px=380,
              shape="wide", emotion_level=3, visual_density=8, camera="wide shot",
              characters=[],
              scene_prompt="Scene: A wide cosmic view of colorful glowing atoms and electrons floating "
                           "in warm golden deep space, soft pastel purple and pink stars twinkling gently, "
                           "a magical sense of wonder. High angle overview. NO text in image.",
              aspect_ratio="16:9",
              narration="原子係乜嘢？", narration_pos="bottom-center",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu="💫", manpu_pos="top-right",
              caption=None, is_wide=True, layout_group=1, flow_order=1,
              crop_zoom=180, crop_region=None, crop_object_position="",
              source_panel=None),

    # ── P2: Grain of sand — billions of atoms ──────────────────────────────
    PanelSpec(id=2, panel_type="image", size="large", width_pct=100, height_px=360,
              shape="square", emotion_level=3, visual_density=7, camera="macro close-up",
              characters=[],
              scene_prompt="Scene: A single grain of sand glowing brightly, magnified like a planet, "
                           "with billions of tiny glowing atoms visible inside, each atom a tiny glowing sphere, "
                           "soft golden light shining from within. Magical macro view. NO text in image.",
              aspect_ratio="1:1",
              narration="一粒沙入面，有幾多原子？\n10億粒沙先等於一粒沙入面嘅原子數量！",
              narration_pos="top-left",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu="😲", manpu_pos="top-right",
              caption=None, is_wide=False, layout_group=2, flow_order=2,
              crop_zoom=180, crop_region=None, crop_object_position="",
              source_panel=None),

    # ── P3: Atom structure — nucleus + electrons (master) ──────────────────
    PanelSpec(id=3, panel_type="image", size="large", width_pct=65, height_px=340,
              shape="square", emotion_level=3, visual_density=9, camera="medium shot",
              characters=[],
              scene_prompt="Scene: A beautiful atom with a glowing dense nucleus in the center "
                           "(red glowing protons clustered together, blue glowing neutrons), "
                           "and three rings of glowing yellow electron clouds orbiting around it, "
                           "soft pastel science illustration, magical cosmic feel. NO text in image.",
              aspect_ratio="1:1",
              narration="原子結構：\n原子核（紅色=質子帶正電、藍色=中子）喺中間，\n電子（黃色）喺外圍軌道轉！",
              narration_pos="top-left",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu="⚛️", manpu_pos="top-right",
              caption=None, is_wide=False, layout_group=3, flow_order=3,
              crop_zoom=180, crop_region=None, crop_object_position="",
              source_panel=None),

    # ── P3c: Crop — electron orbit detail ──────────────────────────────────
    PanelSpec(id=4, panel_type="image", size="small", width_pct=30, height_px=340,
              shape="square", emotion_level=2, visual_density=7, camera="close-up",
              characters=[],
              scene_prompt="Scene: Close-up of electrons leaving glowing trails as they orbit an atomic nucleus, "
                           "three orbital paths at different angles with energy trails, golden sparks flying, "
                           "magical particle effects. NO text in image.",
              aspect_ratio="1:1",
              narration="電子不斷圍住原子核轉～",
              narration_pos="top-left",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu=None, manpu_pos="top-right",
              caption=None, is_wide=False, layout_group=3, flow_order=4,
              crop_zoom=220, crop_region="right", crop_object_position="82% 50%",
              source_panel=3),

    # ── P4: Atom scale comparison ──────────────────────────────────────────
    PanelSpec(id=5, panel_type="image", size="medium", width_pct=50, height_px=300,
              shape="square", emotion_level=3, visual_density=7, camera="extreme close-up",
              characters=[],
              scene_prompt="Scene: A tiny glowing green atom dot labeled '0.1nm' shown next to "
                           "a human hair cross-section which is 100 micrometers wide, dramatic size difference, "
                           "educational diagram style with warm pastel colors. NO text in image.",
              aspect_ratio="1:1",
              narration="原子有幾細？\n電子軌道直徑只有\n0.0000000001 米！",
              narration_pos="top-left",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu="🔬", manpu_pos="top-right",
              caption=None, is_wide=False, layout_group=4, flow_order=5,
              crop_zoom=180, crop_region=None, crop_object_position="",
              source_panel=None),

    # ── P5: Everything is made of atoms ────────────────────────────────────
    PanelSpec(id=6, panel_type="image", size="medium", width_pct=45, height_px=300,
              shape="square", emotion_level=2, visual_density=6, camera="medium shot",
              characters=[],
              scene_prompt="Scene: A cozy warm room scene — a wooden table, a glass of water, "
                           "a soft pillow, a glowing candle flame — all gently glowing with invisible atoms "
                           "represented as tiny floating colorful dots inside each object. "
                           "Warm gentle light, peaceful cozy atmosphere. NO text in image.",
              aspect_ratio="1:1",
              narration="所有嘢都係原子整成！\n書枱、水、空氣……全部都係。",
              narration_pos="top-left",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu="✨", manpu_pos="top-right",
              caption=None, is_wide=False, layout_group=4, flow_order=6,
              crop_zoom=180, crop_region=None, crop_object_position="",
              source_panel=None),

    # ── P6: Periodic table ────────────────────────────────────────────────
    PanelSpec(id=7, panel_type="image", size="large", width_pct=100, height_px=340,
              shape="square", emotion_level=2, visual_density=7, camera="medium shot",
              characters=[],
              scene_prompt="Scene: A colorful friendly periodic table of elements displayed like a big mosaic wall, "
                           "each element box glowing softly in pastel colors — hydrogen pink, helium lavender, "
                           "carbon mint green, oxygen sky blue — arranged neatly in rows and columns, "
                           "cheerful science classroom atmosphere. NO text in image.",
              aspect_ratio="1:1",
              narration="元素周期表 —\n118 種元素，每種原子結構都唔同！",
              narration_pos="top-left",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu="📋", manpu_pos="top-right",
              caption=None, is_wide=False, layout_group=5, flow_order=7,
              crop_zoom=180, crop_region=None, crop_object_position="",
              source_panel=None),

    # ── P7: Chemical reaction (master) ────────────────────────────────────
    PanelSpec(id=8, panel_type="image", size="large", width_pct=60, height_px=320,
              shape="square", emotion_level=3, visual_density=8, camera="medium shot",
              characters=[],
              scene_prompt="Scene: Magical science scene showing two different molecules approaching, "
                           "colorful atoms detaching and rearranging to form new molecules, "
                           "glowing spheres connecting with golden energy light trails, "
                           "transformation magic, warm pastel colors. NO text in image.",
              aspect_ratio="1:1",
              narration="化學反應：\n原子世紀重新排列，\n變成新嘅嘢！",
              narration_pos="top-left",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu="⚡", manpu_pos="top-right",
              caption=None, is_wide=False, layout_group=6, flow_order=8,
              crop_zoom=180, crop_region=None, crop_object_position="",
              source_panel=None),

    # ── P7c: Crop — atom bonding detail ───────────────────────────────────
    PanelSpec(id=9, panel_type="image", size="small", width_pct=35, height_px=320,
              shape="square", emotion_level=3, visual_density=7, camera="close-up",
              characters=[],
              scene_prompt="Scene: Extreme close-up of two glowing atoms snapping together with a burst "
                           "of golden light, colorful spheres connecting with bright sparks and energy, "
                           "magical transformation moment, warm glow effects. NO text in image.",
              aspect_ratio="1:1",
              narration="原子結合，好神奇！",
              narration_pos="top-left",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu="💥", manpu_pos="top-right",
              caption=None, is_wide=False, layout_group=6, flow_order=9,
              crop_zoom=220, crop_region="right", crop_object_position="80% 50%",
              source_panel=8),

    # ── P8: Atoms in our body ──────────────────────────────────────────────
    PanelSpec(id=10, panel_type="image", size="medium", width_pct=50, height_px=300,
              shape="square", emotion_level=3, visual_density=7, camera="medium shot",
              characters=[],
              scene_prompt="Scene: A warm happy child standing with arms slightly open, "
                           "glowing colorful atom icons floating around the child's silhouette — "
                           "carbon green, oxygen blue, nitrogen purple, hydrogen white — "
                           "soft warm sunshine light, gentle happy atmosphere. NO text in image.",
              aspect_ratio="1:1",
              narration="我哋身體入面：\n碳、氫、氧、氮原子！",
              narration_pos="top-left",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu="🧬", manpu_pos="top-right",
              caption=None, is_wide=False, layout_group=7, flow_order=10,
              crop_zoom=180, crop_region=None, crop_object_position="",
              source_panel=None),

    # ── P9: Supernova creates atoms (master) ──────────────────────────────
    PanelSpec(id=11, panel_type="image", size="large", width_pct=65, height_px=340,
              shape="square", emotion_level=3, visual_density=9, camera="wide shot",
              characters=[],
              scene_prompt="Scene: A breathtaking ancient star going supernova, brilliant warm orange "
                           "and gold explosion sending colorful atoms and particles across cosmic space, "
                           "contrast with modern Earth glowing softly blue in the corner, "
                           "dramatic beautiful cosmic wonder, sense of ancient magic. NO text in image.",
              aspect_ratio="1:1",
              narration="我哋身體嘅原子，\n係遠古星辰爆炸時\n製造嘅！",
              narration_pos="top-left",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu="🌟", manpu_pos="top-right",
              caption=None, is_wide=False, layout_group=8, flow_order=11,
              crop_zoom=180, crop_region=None, crop_object_position="",
              source_panel=None),

    # ── P10: Text-only reflection panel ───────────────────────────────────
    PanelSpec(id=12, panel_type="text", size="medium", width_pct=35, height_px=340,
              shape="square", emotion_level=3, visual_density=0, camera="none",
              characters=[],
              scene_prompt="",
              aspect_ratio="1:1",
              narration="感悟：\n\n我哋身體入面\n碳原子、氫原子、氧原子……\n\n全部都係幾十億年前\n某粒恒星爆炸時\n製造出嚟嘅！\n\n我哋每一個人\n都係星辰嘅碎片。",
              narration_pos="top-left",
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu=None, manpu_pos="top-right",
              caption=None, is_wide=False, layout_group=8, flow_order=12,
              crop_zoom=180, crop_region=None, crop_object_position="",
              source_panel=None),

    # ── P11: Ending splash — dancing atoms ────────────────────────────────
    PanelSpec(id=13, panel_type="image", size="splash", width_pct=100, height_px=400,
              shape="wide", emotion_level=3, visual_density=9, camera="wide shot",
              characters=[],
              narration_pos="bottom-center",
              scene_prompt="Scene: A magical dreamy scene of billions of colorful glowing atoms floating "
                           "and dancing through warm golden cosmic space like gentle fireflies, "
                           "forming a vast cosmic web of light, soft warm golden light everywhere, "
                           "children's book illustration aesthetic, sense of peaceful wonder. "
                           "Wide establishing view. NO text in image.",
              aspect_ratio="16:9",
              narration=None,
              speech_bubbles=[], sfx=None, sfx_style="",
              manpu="💫", manpu_pos="top-right",
              caption="萬物皆係原子之舞 ✨",
              is_wide=True, layout_group=9, flow_order=13,
              crop_zoom=180, crop_region=None, crop_object_position="",
              source_panel=None),
]

storyboard = Storyboard(
    title="原子係乜嘢？",
    author="AI 科普教室",
    panels=panels,
    master_panel_ids=[p.id for p in panels if p.panel_type == "image" and p.source_panel is None],
    crop_panel_ids=[p.id for p in panels if p.panel_type == "image" and p.source_panel is not None],
    text_panel_ids=[p.id for p in panels if p.panel_type == "text"],
    total_credits=9,
    ending_text="萬物皆係原子之舞 ✨",
)

master_panels = [p for p in panels if p.panel_type == "image" and p.source_panel is None]
crop_panels   = [p for p in panels if p.panel_type == "image" and p.source_panel is not None]
text_panels  = [p for p in panels if p.panel_type == "text"]

print(f"Master: {len(master_panels)}, Crop: {len(crop_panels)}, Text: {len(text_panels)}")
print(f"Total panels: {len(panels)}")
print(f"Cost: ${len(master_panels) * 0.004:.3f}")

# ── Build full prompt for each master panel ──────────────────────────────────
def build_prompt(panel: PanelSpec) -> str:
    scene = panel.scene_prompt
    return f"{STYLE_COMPACT}\n\n{CHARACTER_BLOCK}\n\n{scene}"

# ── Submit image generation ───────────────────────────────────────────────────
print("\n=== Submitting image generation ===")
task_ids = {}
for panel in master_panels:
    prompt = build_prompt(panel)
    print(f"\nPanel {panel.id} ({panel.size}): {prompt[:80]}...")
    task_id = submit_zimage(prompt, aspect_ratio=panel.aspect_ratio)
    task_ids[panel.id] = task_id
    print(f"  task_id={task_id}")
    time.sleep(1.2)  # avoid rate limit

# ── Poll and download ────────────────────────────────────────────────────────
print("\n=== Polling for results ===")
results = {}
for panel_id, task_id in task_ids.items():
    print(f"Polling panel {panel_id} (task={task_id})...")
    result = poll_zimage(task_id, max_attempts=40, interval=10)
    results[panel_id] = result_url
    img_path = PANELS_DIR / f"panel_{panel_id:02d}.jpg"
    download_image(result["resultUrls"][0], str(img_path))
    print(f"  Saved: {img_path}")
    time.sleep(1)

print(f"\nGenerated {len(results)} images")

# ── Build HTML ───────────────────────────────────────────────────────────────
from comic.layout.template_engine import render_comic_html

html_path = OUT_DIR / "comic-storyboard.html"

# Build panel image map
panel_images = {}
for panel in panels:
    if panel.panel_type == "image":
        src = PANELS_DIR / f"panel_{panel.id:02d}.jpg"
        panel_images[panel.id] = str(src)

# Crop panels — copy from source
for cp in crop_panels:
    src_id = cp.source_panel
    src_path = PANELS_DIR / f"panel_{src_id:02d}.jpg"
    dst_path = PANELS_DIR / f"panel_{cp.id:02d}.jpg"
    if src_path.exists():
        import shutil
        shutil.copy(src_path, dst_path)
    panel_images[cp.id] = str(dst_path)

# Sanitize speech_bubbles None → []
for p in panels:
    if p.speech_bubbles is None:
        p.speech_bubbles = []

html_content = render_comic_html(
    storyboard=storyboard,
    panel_images=panel_images,
    output_path=str(html_path),
)

print(f"\nHTML written: {html_path}")
print("Done!")
