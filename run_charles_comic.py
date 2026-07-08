#!/usr/bin/env python3
"""
Charles Bucket returns — realistic style comic, 2 master images.
"""
import os
import sys
import time

os.environ["ART_STYLE"] = "realistic"
os.environ["IMAGE_PROVIDER"] = "kie"

from comic.analyze.story_parser import StoryAnalysis, StorySegment, CharacterInfo
from comic.storyboard.panel_planner import PanelSpec, Storyboard
from comic.generate.kie_client import submit_zimage, poll_zimage, download_image
from comic.generate.kie_prompt_builder import build_zimage_prompt
from comic.layout.template_engine import render_comic_html

# ============================================================
# Phase 0: Story analysis
# ============================================================
characters = {
    "Charles": CharacterInfo(
        name="Charles",
        char_block="Charles Bucket is a tall man in his late 30s with dark curly hair, long nose, twirled mustache, tricorn hat, wearing a dusty ornate merchant coat with trinkets and debris in his hair, tired exhausted appearance, proud but disheveled.",
        appearance_note="Rival treasure hunter returning defeated",
    ),
    "Jaguar": CharacterInfo(
        name="Jaguar",
        char_block="A black jaguar with sleek dark fur now matted with dirt and leaves, sharp yellow eyes looking tired, brass bell hanging from neck on purple ribbon now clogged with dirt, sore paws, head hung low.",
        appearance_note="Charles's jaguar companion, worn out",
    ),
}

segments = [
    StorySegment(
        id=1, text="Charles Bucket arrived back at his mansion with debris and muck in his hair that he was yet to notice. His jaguar followed behind, head down, paws sore, bell silenced by dirt.",
        beat_type="aftermath", emotion_level=3,
        characters=["Charles", "Jaguar"], visual_density=10, completion_level="L2",
        completion_text="Grand mansion entrance hall, Charles disheveled with debris in hair, jaguar trailing behind with head down, dirty bell",
        scene_description="Grand mansion entrance, Charles standing with debris and muck in his curly hair unnoticed, jaguar behind him with head down and sore paws, brass bell filled with dirt and leaf specks",
    ),
    StorySegment(
        id=2, text="Charles called for his servant and dropped his hat onto the ground next to the door.",
        beat_type="action", emotion_level=2,
        characters=["Charles"], visual_density=7, completion_level="L2",
        completion_text="Charles dropping tricorn hat onto floor near mansion door, calling out with frustrated expression, ornate interior",
        scene_description="Charles dropping his tricorn hat carelessly onto the ground next to an ornate mansion door, calling out for his servant with an irritated tired expression",
    ),
]

analysis = StoryAnalysis(
    title="Charles Bucket's Return",
    author="Story Author",
    classification="reflective",
    segments=segments,
    characters=characters,
    emotion_curve=[3, 2],
    panel_plan=[
        {"id": 1, "segments": [1], "type": "image", "reason": "Establishing — disheveled return to mansion"},
        {"id": 2, "segments": [1], "type": "crop", "reason": "Close-up of Charles's debris-filled hair"},
        {"id": 3, "segments": [1], "type": "crop", "reason": "Jaguar close-up — tired with dirty bell"},
        {"id": 4, "segments": [2], "type": "image", "reason": "Dropping hat — action beat"},
    ],
    ending_text="",
)

# ============================================================
# Phase 1: Storyboard — 4 panels (2 image + 2 crop)
# ============================================================
panels = [
    PanelSpec(
        id=1, panel_type="image", size="splash", width_pct=100, height_px=320,
        shape="rect", emotion_level=3, visual_density=10,
        camera="wide shot, grand mansion entrance hall, Charles in foreground, jaguar behind",
        characters=["Charles", "Jaguar"],
        scene_prompt="Scene: Charles Bucket arrives back at his grand mansion entrance hall, standing disheveled with debris twigs and muck in his dark curly hair that he has not noticed. His black jaguar follows behind with head hung low and sore paws. A brass bell hangs from the jaguar's neck on a purple ribbon, now clogged with dirt and leaf specks, silent. Grand ornate mansion interior with marble floors and tall columns. Defeated exhausted mood. Wide establishing shot. Warm interior lighting with shadows, grand mansion architecture.",
        aspect_ratio="16:9",
        source_panel=None, crop_object_position="50% 50%",
        narration="Charles Bucket arrived back at his mansion with debris and muck in his hair that he was yet to notice.",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="bam", manpu=None, manpu_pos="top-right",
        caption=None, is_wide=True, layout_group=1, flow_order=1,
    ),
    PanelSpec(
        id=2, panel_type="crop", size="small", width_pct=35, height_px=280,
        shape="tilt-r", emotion_level=3, visual_density=7,
        camera="extreme close-up of Charles's hair from behind",
        characters=["Charles"],
        scene_prompt="",
        aspect_ratio="1:1",
        source_panel=1, crop_object_position="50% 20%",
        narration="Debris and muck in his hair — unnoticed.",
        narration_pos="bottom-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu="😑", manpu_pos="top-right",
        caption=None, is_wide=False, layout_group=1, flow_order=2,
    ),
    PanelSpec(
        id=3, panel_type="crop", size="small", width_pct=35, height_px=280,
        shape="rect", emotion_level=3, visual_density=8,
        camera="close-up of jaguar's head and neck showing dirty bell",
        characters=["Jaguar"],
        scene_prompt="",
        aspect_ratio="1:1",
        source_panel=1, crop_object_position="50% 75%",
        narration="His jaguar followed behind, head down, paws sore. The bell was no longer jingling — filled with dirt and leaf specks.",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="panic", manpu=None, manpu_pos="top-right",
        caption=None, is_wide=False, layout_group=1, flow_order=3,
    ),
    PanelSpec(
        id=4, panel_type="image", size="large", width_pct=100, height_px=300,
        shape="rect", emotion_level=2, visual_density=7,
        camera="medium shot, Charles dropping hat near the door",
        characters=["Charles"],
        scene_prompt="Scene: Charles Bucket stands inside his mansion entrance near an ornate wooden door. He drops his tricorn hat carelessly onto the marble floor. His expression is irritated and exhausted, mouth open calling for his servant. Debris still visible in his curly dark hair. Grand mansion interior with decorative door frame. Frustrated weary mood. Medium shot at door level. Warm interior lighting, marble floor, ornate door.",
        aspect_ratio="16:9",
        source_panel=None, crop_object_position="50% 50%",
        narration="He called for his servant and dropped his hat onto the ground next to the door.",
        narration_pos="top-left",
        speech_bubbles=[{"text": "Servant!", "type": "scream", "position": "right", "style": ""}],
        sfx="啪！", sfx_style="clash", manpu="💢", manpu_pos="top-right",
        caption=None, is_wide=True, layout_group=2, flow_order=4,
    ),
]

storyboard = Storyboard(
    panels=panels,
    master_panel_ids=[p.id for p in panels if p.panel_type == "image"],
    crop_panel_ids=[p.id for p in panels if p.panel_type == "crop"],
    text_panel_ids=[p.id for p in panels if p.panel_type == "text"],
    total_credits=len([p for p in panels if p.panel_type == "image"]),
    ending_text="",
    title="Charles Bucket's Return",
    author="Story Author",
)

storyboard.print_report()

# ============================================================
# Phase 2: Generate images via KIE.AI Z-Image
# ============================================================
output_dir = "/home/node/.openclaw/workspace/student-comic-project/output/charles-return"
os.makedirs(output_dir, exist_ok=True)

panel_images = {}

print(f"\n=== Phase 2: Generating images via KIE.AI Z-Image (realistic style) ===")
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