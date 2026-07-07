#!/usr/bin/env python3
"""Manual comic generation for Coco's Magical Collar story — Realistic style.
Author: Anonymous
"""
import os
import sys
import json
import time

os.environ["ART_STYLE"] = "realistic"
os.environ["IMAGE_PROVIDER"] = "kie"

from comic.analyze.story_parser import StoryAnalysis, StorySegment, CharacterInfo
from comic.storyboard.panel_planner import PanelSpec, Storyboard
from comic.generate.kie_client import submit_zimage, poll_zimage, download_image
from comic.generate.kie_prompt_builder import build_zimage_prompt
from comic.layout.template_engine import render_comic_html

# === Phase 0: Manual story analysis ===
characters = {
    "Coco": CharacterInfo(
        name="Coco",
        char_block="Coco is a small brown puppy with floppy ears, bright curious black eyes, short soft brown fur, tiny body with stubby legs. Innocent curious appearance.",
        appearance_note="AI inference from story context",
    ),
    "Milo": CharacterInfo(
        name="Milo",
        char_block="Milo is a gray squirrel with bushy tail, bright dark eyes, quick darting movements, small agile body. Energetic excitable appearance.",
        appearance_note="AI inference from story context",
    ),
    "Ruby": CharacterInfo(
        name="Ruby",
        char_block="Ruby is a small robin redbreast bird with orange-red chest feathers, brown wings, bright worried dark eyes, delicate body. Gentle anxious appearance.",
        appearance_note="AI inference from story context",
    ),
    "Hazel": CharacterInfo(
        name="Hazel",
        char_block="Hazel is a barn owl with large round amber eyes, cream and brown speckled feathers, moon-shaped charm at neck, wise calm presence. Serene dignified appearance.",
        appearance_note="AI inference from story context",
    ),
    "Mama Mouse": CharacterInfo(
        name="Mama Mouse",
        char_block="Mama Mouse is a small grey field mouse with pink ears, tiny worried black eyes, soft grey fur, surrounded by baby mice. Gentle apologetic appearance.",
        appearance_note="AI inference from story context",
    ),
}

segments = [
    StorySegment(
        id=1, text="Coco finds a bright blue collar under the porch, silver sparkles around the edge", beat_type="setup", emotion_level=2,
        characters=["Coco"], visual_density=9, completion_level="L2",
        completion_text="Small puppy under a wooden porch discovering a glowing blue collar in the dirt",
        scene_description="A tiny brown puppy squeezing under a wooden porch, discovering a bright blue collar half-buried in dirt with silver sparkles along its edge, sunlight streaming through gaps in the porch boards, dust motes in the air",
    ),
    StorySegment(
        id=2, text="Milo the squirrel talks: You found it! Coco and Milo stare at each other in surprise", beat_type="setup", emotion_level=3,
        characters=["Coco", "Milo"], visual_density=7, completion_level="L2",
        completion_text="Small puppy and gray squirrel facing each other on a fence, both shocked that they can talk",
        scene_description="A tiny brown puppy and a gray squirrel on a backyard fence, both staring at each other with shocked wide eyes, the blue collar glowing softly on the puppy's neck, backyard garden setting with green plants",
    ),
    StorySegment(
        id=3, text="Coco puts on the collar, the whole yard fills with voices — bees, ants, butterfly", beat_type="rising", emotion_level=4,
        characters=["Coco"], visual_density=10, completion_level="L2",
        completion_text="Puppy wearing glowing blue collar sitting in a backyard overflowing with talking animals and insects",
        scene_description="A small brown puppy wearing a glowing blue collar sitting in the middle of a vibrant backyard garden, surrounded by bees buzzing around flowers, ants on the ground, a butterfly drifting by, all with tiny speech indicators, the puppy's eyes wide with wonder, magical atmosphere with soft golden light",
    ),
    StorySegment(
        id=4, text="Ruby the robin cries: My ribbon is gone! My eggs will get cold tonight", beat_type="rising", emotion_level=4,
        characters=["Ruby", "Coco"], visual_density=7, completion_level="L2",
        completion_text="Worried robin on birdbath edge, puppy looking up with concern",
        scene_description="A small robin with orange-red chest perched on the rim of a stone birdbath, looking tearful and worried, a small brown puppy looking up at her with concern, a maple tree with a nest visible in branches above, warm afternoon garden light",
    ),
    StorySegment(
        id=5, text="Following clues — red threads in daisies, tomato cage, garden bench, shiny marble. Mr Pickles the cat is not the culprit", beat_type="rising", emotion_level=3,
        characters=["Coco", "Milo", "Ruby"], visual_density=8, completion_level="L2",
        completion_text="Puppy sniffing red thread among daisies, squirrel on fence, robin flying low, fat orange cat sleeping on porch steps",
        scene_description="A backyard investigation scene: a small brown puppy sniffing a tiny red thread among white daisies, a gray squirrel on the fence watching, a robin flying low over the grass, in the background a fat orange cat sleeping on porch steps in warm sunlight, garden vegetable patch visible",
    ),
    StorySegment(
        id=6, text="Hazel the owl glides down: What creature likes soft things, shiny things, and small safe places? The mice!", beat_type="climax", emotion_level=4,
        characters=["Hazel", "Coco", "Milo"], visual_density=8, completion_level="L2",
        completion_text="Barn owl landing gracefully near puppy and squirrel, moon charm at neck, wisdom scene",
        scene_description="A majestic barn owl with large amber eyes gliding down from an old oak tree, landing gracefully near a small brown puppy and gray squirrel, a tiny moon-shaped charm hanging at the owl's neck, soft golden sunset light, wise atmospheric scene, the puppy and squirrel looking up at the owl with wonder",
    ),
    StorySegment(
        id=7, text="Under the porch: two mice and three baby mice with the red ribbon. Mama mouse apologizes — babies were cold", beat_type="climax", emotion_level=5,
        characters=["Coco", "Ruby", "Mama Mouse"], visual_density=10, completion_level="L2",
        completion_text="Under the porch, mouse family with red ribbon, baby mice huddled together, robin and puppy discovering them",
        scene_description="Under a wooden porch in the shadows, a mama mouse and papa mouse with three tiny baby mice with wiggly ears huddled together, a red ribbon woven around their nest, a small brown puppy and a robin peering in from the porch opening, the mama mouse looking apologetic, warm soft lighting filtering through porch gaps",
    ),
    StorySegment(
        id=8, text="Everyone works together — dryer lint, thistle fluff, feathers. Warm nest made, ribbon returned. Tomorrow might be surprising too", beat_type="resolution", emotion_level=4,
        characters=["Coco", "Milo", "Ruby", "Mama Mouse"], visual_density=9, completion_level="L3",
        completion_text="All animals working together building warm nest, ribbon returned, happy ending garden scene",
        scene_description="A heartwarming garden scene: a small brown puppy dragging dryer lint, a gray squirrel carrying thistle fluff, a robin tucking feathers into a cozy mouse nest under the porch, baby mice warm and snug, the red ribbon being flown up to the robin's nest in the maple tree, golden sunset light, all animals cooperating happily, warm hopeful atmosphere",
    ),
]

analysis = StoryAnalysis(
    title="Coco's Magical Collar",
    author="Anonymous",
    classification="action",
    segments=segments,
    characters=characters,
    emotion_curve=[2, 3, 4, 4, 3, 4, 5, 4],
    panel_plan=[
        {"id": 1, "segments": [1], "type": "image", "reason": "Opening discovery, high visual density"},
        {"id": 2, "segments": [2], "type": "image", "reason": "First talking animal encounter"},
        {"id": 3, "segments": [3], "type": "image", "reason": "Magic activates, highest wonder"},
        {"id": 4, "segments": [4], "type": "crop", "reason": "Ruby's distress, crop from P3 backyard scene"},
        {"id": 5, "segments": [5], "type": "image", "reason": "Investigation montage, high density"},
        {"id": 6, "segments": [6], "type": "image", "reason": "Hazel's wisdom, key turning point"},
        {"id": 7, "segments": [7], "type": "image", "reason": "Discovery under porch, emotional climax"},
        {"id": 8, "segments": [8], "type": "image", "reason": "Heartwarming resolution"},
    ],
    ending_text="Nothing looked ordinary anymore. Tomorrow might be surprising too.",
)

# === Phase 1: Manual storyboard ===
panels = [
    # P1: Coco finds the collar under the porch
    PanelSpec(
        id=1, panel_type="image", size="splash", width_pct=100, height_px=300,
        shape="rect", emotion_level=2, visual_density=9,
        camera="close-up low angle, under the porch looking out",
        characters=["Coco"],
        scene_prompt="Scene: A tiny brown puppy with floppy ears squeezing under a wooden porch, discovering a bright blue collar half-buried in dirt with silver sparkles along its edge. Sunlight streams through gaps in the porch boards creating dramatic light rays. Dust motes float in the air. The puppy's eyes are wide with curiosity. Semi-realistic children's book illustration style. Warm golden afternoon lighting from outside.",
        aspect_ratio="16:9",
        source_panel=None, crop_object_position="50% 50%",
        narration="Coco was not supposed to be under the porch. But he was tiny, curious, and sure that something shiny was hiding in the dust.",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu=None,
        manpu_pos="top-right",
        caption=None, is_wide=True, layout_group=1, flow_order=1,
    ),
    # P2: Milo the squirrel talks
    PanelSpec(
        id=2, panel_type="image", size="large", width_pct=50, height_px=320,
        shape="rect", emotion_level=3, visual_density=7,
        camera="medium shot, two characters facing each other on fence",
        characters=["Coco", "Milo"],
        scene_prompt="Scene: A tiny brown puppy wearing a glowing blue collar and a gray squirrel with bushy tail on a backyard wooden fence, staring at each other with shocked wide eyes. Both look surprised they can understand each other. The blue collar glows softly. Green garden plants in background. Semi-realistic children's book illustration. Warm afternoon lighting.",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration=None, narration_pos="top-left",
        speech_bubbles=[
            {"text": "You found it!", "type": "round", "position": "right", "style": ""},
            {"text": "Did you just talk?", "type": "round", "position": "left", "style": ""},
        ],
        sfx=None, sfx_style="clash", manpu="❗",
        manpu_pos="top-right",
        caption=None, is_wide=False, layout_group=2, flow_order=2,
    ),
    # P3: Collar activates — backyard fills with voices
    PanelSpec(
        id=3, panel_type="image", size="large", width_pct=50, height_px=320,
        shape="rect", emotion_level=4, visual_density=10,
        camera="wide shot, puppy in center of magical backyard",
        characters=["Coco"],
        scene_prompt="Scene: A small brown puppy wearing a glowing bright blue collar sitting in the middle of a vibrant lush backyard garden, surrounded by bees buzzing around colorful flowers, ants on the ground, a butterfly drifting by. The puppy's eyes are wide with wonder. Magical golden light fills the yard. The collar emits a warm blue glow. Semi-realistic children's book illustration. Enchanting magical atmosphere.",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration="The collar clicked around his neck. At once, the whole yard filled with voices.",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu="✨",
        manpu_pos="top-right",
        caption=None, is_wide=False, layout_group=2, flow_order=3,
    ),
    # P4: Ruby's distress — crop from P3 (birdbath area)
    PanelSpec(
        id=4, panel_type="crop", size="medium", width_pct=100, height_px=200,
        shape="rect", emotion_level=4, visual_density=7,
        camera="close-up on birdbath",
        characters=["Ruby"],
        scene_prompt="",
        aspect_ratio="16:9",
        source_panel=3, crop_object_position="75% 40%",
        narration="My ribbon is gone! My eggs will get cold tonight.",
        narration_pos="top-left",
        speech_bubbles=[{"text": "My best nest ribbon is gone!", "type": "scream", "position": "right", "style": ""}],
        sfx=None, sfx_style="panic", manpu="💧",
        manpu_pos="top-right",
        caption=None, is_wide=True, layout_group=3, flow_order=4,
    ),
    # P5: Investigation — following clues
    PanelSpec(
        id=5, panel_type="image", size="large", width_pct=100, height_px=300,
        shape="rect", emotion_level=3, visual_density=8,
        camera="wide montage shot of backyard investigation",
        characters=["Coco", "Milo", "Ruby"],
        scene_prompt="Scene: A backyard investigation montage — a small brown puppy sniffing a tiny red thread among white daisies, a gray squirrel on a fence line searching, a robin flying low over green grass, in the background a fat orange cat sleeping on porch steps in warm sunlight, a vegetable patch with tomato cages visible. Semi-realistic children's book illustration. Bright warm afternoon garden lighting.",
        aspect_ratio="16:9",
        source_panel=None, crop_object_position="50% 50%",
        narration="They followed red threads through the daisies, the vegetable patch, and under the garden bench. A shiny marble — but no ribbon.",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu="🔍",
        manpu_pos="top-right",
        caption=None, is_wide=True, layout_group=4, flow_order=5,
    ),
    # P6: Hazel the owl's wisdom
    PanelSpec(
        id=6, panel_type="image", size="large", width_pct=60, height_px=350,
        shape="rect", emotion_level=4, visual_density=8,
        camera="medium shot, owl landing near puppy and squirrel",
        characters=["Hazel", "Coco", "Milo"],
        scene_prompt="Scene: A majestic barn owl with large round amber eyes and cream-brown speckled feathers gliding down from an old oak tree, landing gracefully near a small brown puppy and gray squirrel. A tiny moon-shaped charm hangs at the owl's neck. The puppy and squirrel look up at the owl with wonder and respect. Semi-realistic children's book illustration. Soft golden sunset lighting, wise atmospheric scene.",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration=None, narration_pos="top-left",
        speech_bubbles=[{"text": "What creature likes soft things, shiny things, and small safe places?", "type": "round", "position": "right", "style": ""}],
        sfx=None, sfx_style="clash", manpu="🦉",
        manpu_pos="top-right",
        caption="The mice!", is_wide=False, layout_group=5, flow_order=6,
    ),
    # P7: Under the porch — mouse family with ribbon
    PanelSpec(
        id=7, panel_type="image", size="large", width_pct=40, height_px=350,
        shape="rect", emotion_level=5, visual_density=10,
        camera="close-up under porch, mouse family revealed",
        characters=["Coco", "Ruby", "Mama Mouse"],
        scene_prompt="Scene: Under a wooden porch in soft shadows, a mama mouse and papa mouse with three tiny baby mice with wiggly ears huddled together, a red ribbon woven around their small nest. A small brown puppy and a robin peering in from the porch opening. The mama mouse looks apologetic with head ducked. Warm soft light filtering through porch board gaps. Semi-realistic children's book illustration. Emotional tender atmosphere.",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration=None, narration_pos="top-left",
        speech_bubbles=[{"text": "I'm sorry. The babies were cold. I only meant to borrow it.", "type": "round", "position": "right", "style": ""}],
        sfx=None, sfx_style="clash", manpu="💔",
        manpu_pos="top-right",
        caption=None, is_wide=False, layout_group=5, flow_order=7,
    ),
    # P8: Heartwarming resolution — everyone works together
    PanelSpec(
        id=8, panel_type="image", size="splash", width_pct=100, height_px=350,
        shape="rect", emotion_level=4, visual_density=9,
        camera="wide warm shot, all animals cooperating",
        characters=["Coco", "Milo", "Ruby", "Mama Mouse"],
        scene_prompt="Scene: A heartwarming golden sunset backyard scene — a small brown puppy dragging soft dryer lint toward the porch, a gray squirrel carrying fluffy thistle fluff, a robin flying up toward her nest in a maple tree carrying the red ribbon, baby mice warm and snug under the porch with their parents. All animals cooperating happily. Beautiful golden hour lighting. Semi-realistic children's book illustration. Warm hopeful magical atmosphere.",
        aspect_ratio="16:9",
        source_panel=None, crop_object_position="50% 50%",
        narration="Everyone got to work. The nest was warm. The ribbon was returned. Nothing looked ordinary anymore.",
        narration_pos="bottom-left",
        speech_bubbles=[{"text": "Thank you, Coco!", "type": "round", "position": "right", "style": ""}],
        sfx=None, sfx_style="clash", manpu="❤️",
        manpu_pos="top-right",
        caption=None, is_wide=True, layout_group=6, flow_order=8,
    ),
]

storyboard = Storyboard(
    panels=panels,
    master_panel_ids=[1, 2, 3, 5, 6, 7, 8],
    crop_panel_ids=[4],
    text_panel_ids=[],
    total_credits=7,
    ending_text="Nothing looked ordinary anymore. Tomorrow might be surprising too.",
    title="Coco's Magical Collar",
    author="Anonymous",
)

storyboard.print_report()

# === Phase 2: Generate images via KIE.AI Z-Image ===
output_dir = "/home/node/.openclaw/workspace/student-comic-project/output/coco-comic"
os.makedirs(output_dir, exist_ok=True)

panel_images = {}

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
        time.sleep(1)
    except Exception as e:
        print(f"ERROR on panel {pid}: {e}")

print(f"\n=== Phase 2 complete: {len(panel_images)}/{len(storyboard.master_panel_ids)} images generated ===\n")

# === Phase 3: Render HTML ===
print("=== Phase 3: Rendering HTML ===")
html_path = os.path.join(output_dir, "comic-coco.html")
render_comic_html(storyboard, panel_images, html_path)
print(f"HTML saved: {html_path}")
print(f"\nDone! Open: file://{html_path}")