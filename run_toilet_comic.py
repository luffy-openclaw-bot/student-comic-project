#!/usr/bin/env python3
"""Manual comic generation for the toilet essay — Toriyama style.
Bypasses Phase 1 LLM (which failed JSON parsing) with hand-crafted storyboard.
"""
import os
import sys
import json
import time

# Set env
os.environ["ART_STYLE"] = "toriyama"
os.environ["IMAGE_PROVIDER"] = "kie"

from comic.analyze.story_parser import StoryAnalysis, StorySegment, CharacterInfo
from comic.storyboard.panel_planner import PanelSpec, Storyboard
from comic.generate.kie_client import submit_zimage, poll_zimage, download_image
from comic.generate.kie_prompt_builder import build_zimage_prompt
from comic.layout.template_engine import render_comic_html

# === Phase 0: Manual story analysis ===
# Characters
characters = {
    "Ah Qiang": CharacterInfo(
        name="Ah Qiang",
        char_block="Ah Qiang is a 25-year-old Chinese young man with short spiky black hair, angular face with sharp jawline, large determined eyes, wearing a casual blue t-shirt and jeans, medium athletic build. Desperate frantic appearance.",
        appearance_note="AI inference from story context",
    ),
    "Narrator": CharacterInfo(
        name="Narrator",
        char_block="Narrator is a 25-year-old Chinese young man with messy medium-length black hair, round face with mischievous eyes, wearing a grey hoodie and dark pants, slim build. Sneaky amused appearance.",
        appearance_note="AI inference from story context",
    ),
    "Big Bro": CharacterInfo(
        name="Big Bro",
        char_block="Big Bro is a 40-year-old Chinese man with receding short hair, round heavyset face, tired eyes, wearing a white tank top and brown pants, heavy build. Relieved exhausted appearance.",
        appearance_note="AI inference from story context",
    ),
}

segments = [
    StorySegment(
        id=1, text="公厕满地都是屎", beat_type="setup", emotion_level=2,
        characters=[], visual_density=8, completion_level="L2",
        completion_text="Filthy public restroom with dirty floor, dim fluorescent lighting, row of stall doors",
        scene_description="A dirty public restroom with stained tiled floor, dim flickering fluorescent light, a row of five stall doors with occupied signs",
    ),
    StorySegment(
        id=2, text="阿强憋急了，疯狂想拉开所有隔间的门", beat_type="rising", emotion_level=4,
        characters=["Ah Qiang"], visual_density=10, completion_level="L2",
        completion_text="Ah Qiang frantically pulling at each stall door handle, discovering each one is locked and occupied",
        scene_description="Ah Qiang desperately pulling at stall door handles one by one, each door refusing to open, feet visible under doors indicating occupancy",
    ),
    StorySegment(
        id=3, text="扑街！格格都有人，玩我啊？", beat_type="rising", emotion_level=5,
        characters=["Ah Qiang"], visual_density=6, completion_level="L1",
        completion_text="Extreme close-up of Ah Qiang's furious screaming face",
        scene_description="Ah Qiang screaming in rage and desperation, veins popping, teeth clenched",
    ),
    StorySegment(
        id=4, text="我蹲在最后一格，其实早完事了，但就是憋着坏死活不出去", beat_type="rising", emotion_level=3,
        characters=["Narrator"], visual_density=5, completion_level="L2",
        completion_text="Narrator squatting in the last stall, fully dressed, smirking, refusing to leave",
        scene_description="Narrator squatting inside the last stall, looking smug and mischievous, arms crossed, refusing to come out",
    ),
    StorySegment(
        id=5, text="终于有人顶不住，推门走了出来。阿强眼睛一亮，如饿狼扑食般猛冲进那个刚空出的隔间", beat_type="climax", emotion_level=5,
        characters=["Ah Qiang", "Big Bro"], visual_density=12, completion_level="L2",
        completion_text="Big Bro walking out of a stall looking relieved, Ah Qiang lunging past him into the stall at high speed, door swinging",
        scene_description="Big Bro exits a stall with relieved expression, Ah Qiang diving past him into the now-empty stall like a hungry wolf, motion blur, door swinging open then slamming",
    ),
    StorySegment(
        id=6, text="躲在暗处的我忍不住爆笑出声。他根本不知道，那大哥拉了座屎山根本没冲水", beat_type="resolution", emotion_level=4,
        characters=["Narrator", "Ah Qiang"], visual_density=8, completion_level="L2",
        completion_text="Narrator laughing hysterically in background, Ah Qiang locked inside the stall with horrified expression discovering the mess",
        scene_description="Split scene: Narrator in foreground laughing uncontrollably with tears, Ah Qiang in background inside the stall with door closed, shocked expression visible through gap, unflushed toilet visible",
    ),
]

analysis = StoryAnalysis(
    title="公厕惊魂",
    author="Anonymous",
    classification="action",
    segments=segments,
    characters=characters,
    emotion_curve=[2, 4, 5, 3, 5, 4],
    panel_plan=[
        {"id": 1, "segments": [1], "type": "image", "reason": "Establishing scene"},
        {"id": 2, "segments": [2], "type": "image", "reason": "Rising action, high density"},
        {"id": 3, "segments": [3], "type": "crop", "reason": "Close-up reaction, crop from P2"},
        {"id": 4, "segments": [4], "type": "text", "reason": "Internal monologue, medium density"},
        {"id": 5, "segments": [5], "type": "image", "reason": "Climax, highest density"},
        {"id": 6, "segments": [6], "type": "image", "reason": "Punchline resolution"},
    ],
    ending_text="世事有因必有果，別人的坑未必更好。",
)

# === Phase 1: Manual storyboard ===
panels = [
    # P1: Establishing shot — splash, wide
    PanelSpec(
        id=1, panel_type="image", size="splash", width_pct=100, height_px=280,
        shape="rect", emotion_level=2, visual_density=8,
        camera="wide shot from above angle, establishing the scene",
        characters=[],
        scene_prompt="Scene: A filthy public restroom with stained tiled floor covered in brown mess, dim flickering fluorescent light overhead, a row of five metal stall doors with red occupied signs. Dark grimy atmosphere. Wide establishing shot from elevated angle. Cold harsh fluorescent lighting with greenish tint.",
        aspect_ratio="16:9",
        source_panel=None, crop_object_position="50% 50%",
        narration="公厕满地都是屎",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu=None,
        caption=None, is_wide=True, layout_group=1, flow_order=1,
    ),
    # P2: Ah Qiang pulling doors — large
    PanelSpec(
        id=2, panel_type="image", size="large", width_pct=60, height_px=350,
        shape="rect", emotion_level=4, visual_density=10,
        camera="medium shot from side, dynamic angle showing frantic movement",
        characters=["Ah Qiang"],
        scene_prompt="Scene: Ah Qiang frantically pulling at stall door handles one by one in a row, each door refusing to open. Feet visible under each door. He is in desperate need, sweating profusely, yanking each handle with both hands. Frantic desperate energy. Dynamic medium shot from side angle. Harsh fluorescent restroom lighting.",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration=None, narration_pos="top-left",
        speech_bubbles=[], sfx="砰砰砰！", sfx_style="bam", manpu="💢",
        caption=None, is_wide=False, layout_group=2, flow_order=2,
    ),
    # P3: Ah Qiang screaming — crop from P2
    PanelSpec(
        id=3, panel_type="crop", size="small", width_pct=40, height_px=350,
        shape="tilt-r", emotion_level=5, visual_density=6,
        camera="extreme close-up of face",
        characters=["Ah Qiang"],
        scene_prompt="",
        aspect_ratio="1:1",
        source_panel=2, crop_object_position="30% 30%",
        narration=None, narration_pos="top-left",
        speech_bubbles=[{"text": "扑街！格格都有人，玩我啊？", "type": "scream", "position": "right", "style": ""}],
        sfx=None, sfx_style="panic", manpu="💢",
        caption=None, is_wide=False, layout_group=2, flow_order=3,
    ),
    # P4: Narrator hiding — text panel
    PanelSpec(
        id=4, panel_type="text", size="medium", width_pct=100, height_px=120,
        shape="rect", emotion_level=3, visual_density=5,
        camera="medium shot",
        characters=["Narrator"],
        scene_prompt="",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration="我蹲在最后一格，其实早完事了，但就是憋着坏死活不出去。",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu="😑",
        caption=None, is_wide=True, layout_group=3, flow_order=4,
    ),
    # P5: Climax — Ah Qiang lunging into stall
    PanelSpec(
        id=5, panel_type="image", size="large", width_pct=100, height_px=350,
        shape="rect", emotion_level=5, visual_density=12,
        camera="dynamic action shot, motion blur, dramatic angle",
        characters=["Ah Qiang", "Big Bro"],
        scene_prompt="Scene: Big Bro walks out of a stall looking relieved and tired, while Ah Qiang lunges past him diving into the now-empty stall at full speed like a hungry wolf pouncing on prey. Door swinging from the impact. Speed lines and motion blur on Ah Qiang. Intense frantic energy. Dynamic action shot with dramatic low angle. Bright fluorescent restroom lighting with strong shadows.",
        aspect_ratio="16:9",
        source_panel=None, crop_object_position="50% 50%",
        narration=None, narration_pos="top-left",
        speech_bubbles=[], sfx="砰！！", sfx_style="bam", manpu="❗",
        caption=None, is_wide=True, layout_group=4, flow_order=5,
    ),
    # P6: Punchline — Narrator laughing
    PanelSpec(
        id=6, panel_type="image", size="splash", width_pct=100, height_px=350,
        shape="rect", emotion_level=4, visual_density=8,
        camera="medium shot split composition, narrator foreground, stall background",
        characters=["Narrator", "Ah Qiang"],
        scene_prompt="Scene: Narrator in foreground laughing hysterically with tears streaming down face, holding stomach, barely able to stand. In background through the stall door gap, Ah Qiang visible with utterly horrified shocked expression discovering an unflushed disaster inside the stall. Comedic contrast between laughing narrator and traumatized Ah Qiang. Medium shot with split focus. Warm comedic lighting.",
        aspect_ratio="16:9",
        source_panel=None, crop_object_position="50% 50%",
        narration="他根本不知道，那大哥拉了座屎山根本没冲水。",
        narration_pos="bottom-left",
        speech_bubbles=[{"text": "哈哈哈哈哈！", "type": "scream", "position": "left", "style": ""}],
        sfx=None, sfx_style="clash", manpu="😂",
        caption=None, is_wide=True, layout_group=5, flow_order=6,
    ),
]

storyboard = Storyboard(
    panels=panels,
    master_panel_ids=[1, 2, 5, 6],
    crop_panel_ids=[3],
    text_panel_ids=[4],
    total_credits=4,
    ending_text="世事有因必有果，别人的坑未必更好。",
    title="公厕惊魂",
    author="Anonymous",
)

storyboard.print_report()

# === Phase 2: Generate images via KIE.AI Z-Image ===
output_dir = "/home/node/.openclaw/workspace/student-comic-project/output/toilet-comic"
os.makedirs(output_dir, exist_ok=True)

panel_images = {}  # panel_id -> filepath

print("\n=== Phase 2: Generating images via KIE.AI Z-Image ===")
print(f"Master panels to generate: {storyboard.master_panel_ids}")
print(f"Total credits needed: {storyboard.total_credits} (${storyboard.total_credits * 0.004})\n")

for pid in storyboard.master_panel_ids:
    panel = next(p for p in panels if p.id == pid)
    prompt = build_zimage_prompt(panel, analysis)
    print(f"\n--- Panel {pid} ({panel.size}, {panel.aspect_ratio}) ---")
    print(f"Prompt ({len(prompt)} chars): {prompt[:120]}...")

    try:
        print(f"Submitting to Z-Image...")
        task_id = submit_zimage(prompt, aspect_ratio=panel.aspect_ratio)
        print(f"Task ID: {task_id}, polling...")
        img_url = poll_zimage(task_id, max_attempts=80, interval=3)
        print(f"Image URL: {img_url}")

        img_path = os.path.join(output_dir, f"panel_{pid}.jpg")
        size = download_image(img_url, img_path)
        panel_images[pid] = img_path
        print(f"Downloaded: {img_path} ({size} bytes)")
        time.sleep(1)  # rate limit courtesy
    except Exception as e:
        print(f"ERROR on panel {pid}: {e}")
        # Continue with other panels

print(f"\n=== Phase 2 complete: {len(panel_images)}/{len(storyboard.master_panel_ids)} images generated ===\n")

# === Phase 3: Render HTML ===
print("=== Phase 3: Rendering HTML ===")
html_path = os.path.join(output_dir, "comic-toilet.html")
render_comic_html(storyboard, panel_images, html_path)
print(f"HTML saved: {html_path}")
print(f"\nDone! Open: file://{html_path}")