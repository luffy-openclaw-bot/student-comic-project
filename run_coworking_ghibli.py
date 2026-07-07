#!/usr/bin/env python3
"""Manual comic generation for the coworking toilet essay — Toriyama style.
Author: Chi
"""
import os
import sys
import json
import time

os.environ["ART_STYLE"] = "ghibli"
os.environ["IMAGE_PROVIDER"] = "kie"

from comic.analyze.story_parser import StoryAnalysis, StorySegment, CharacterInfo
from comic.storyboard.panel_planner import PanelSpec, Storyboard
from comic.generate.kie_client import submit_zimage, poll_zimage, download_image
from comic.generate.kie_prompt_builder import build_zimage_prompt
from comic.layout.template_engine import render_comic_html

# === Phase 0: Manual story analysis ===
characters = {
    "Chi": CharacterInfo(
        name="Chi",
        char_block="Chi is a 28-year-old Chinese young man with short neat black hair, glasses, round friendly face, wearing a smart casual grey sweater and dark trousers, slim build. Quiet observant appearance.",
        appearance_note="AI inference from story context",
    ),
    "Angry Guy": CharacterInfo(
        name="Angry Guy",
        char_block="Angry Guy is a 30-year-old Chinese man with short cropped hair, square jaw, thick eyebrows, wearing a black hoodie and jeans, stocky muscular build. Aggressive impatient appearance.",
        appearance_note="AI inference from story context",
    ),
    "Phone Guy": CharacterInfo(
        name="Phone Guy",
        char_block="Phone Guy is a 25-year-old Chinese young man with messy brown hair, thin face, wearing a white t-shirt and shorts, slim build. Absorbed distracted appearance, always looking at phone.",
        appearance_note="AI inference from story context",
    ),
}

segments = [
    StorySegment(
        id=1, text="返coworking space工作嘅時候洗手間只有三格座廁，不同時候都很多人使用", beat_type="setup", emotion_level=2,
        characters=[], visual_density=7, completion_level="L2",
        completion_text="Modern coworking space restroom with three stall doors, clean but worn, people waiting outside",
        scene_description="A modern coworking space restroom hallway with three toilet stall doors, clean tiled walls but doors look slightly worn and fragile, a few people waiting outside looking at their phones",
    ),
    StorySegment(
        id=2, text="有時候喺門外面見到啲人揸住部手機好似有打機", beat_type="setup", emotion_level=1,
        characters=["Phone Guy"], visual_density=5, completion_level="L2",
        completion_text="People waiting outside restroom stalls, absorbed in mobile games on their phones",
        scene_description="Two people standing outside the restroom stalls, each holding a smartphone, thumbs tapping furiously, absorbed in mobile gaming, bored waiting expressions",
    ),
    StorySegment(
        id=3, text="有一日肚痛，剛好還有一格可以用嘅洗手間度", beat_type="rising", emotion_level=3,
        characters=["Chi"], visual_density=6, completion_level="L2",
        completion_text="Chi clutching stomach, rushing into the one available stall",
        scene_description="Chi holding his stomach with a pained expression, quickly entering the one available stall door, relieved to find it empty",
    ),
    StorySegment(
        id=4, text="好大力咁樣開啲已經鎖咗嘅門，差一點似畀佢開到到門咁，洗手間門好似好化學", beat_type="rising", emotion_level=4,
        characters=["Angry Guy"], visual_density=10, completion_level="L2",
        completion_text="Angry Guy violently pulling at a locked stall door, door bending and creaking under the force, looking like it might break off its hinges",
        scene_description="Angry Guy aggressively yanking at a locked stall door handle with both hands, the flimsy door bending and warping under the force, hinges straining, door about to break, intense frustrated expression, the door looks cheap and fragile",
    ),
    StorySegment(
        id=5, text="去再開其他門，當佢開到第三屆嘅時候就好大聲講咗佢粗口Fxxk", beat_type="climax", emotion_level=5,
        characters=["Angry Guy"], visual_density=8, completion_level="L2",
        completion_text="Angry Guy at the third stall door, all also locked, screaming profanity with extreme rage, veins popping",
        scene_description="Extreme close-up of Angry Guy screaming Fxxk with explosive rage, all three stall doors visible behind him all locked and occupied, face contorted in fury, sweat flying, dramatic Toriyama-style rage expression with bulging veins",
    ),
    StorySegment(
        id=6, text="隔離洗手間嘅人出去，嗰個人即刻入咗去，聽到放炮仗嘅聲", beat_type="climax", emotion_level=5,
        characters=["Angry Guy", "Chi"], visual_density=9, completion_level="L2",
        completion_text="Angry Guy barging into the vacated stall next to Chi, explosive sounds coming through the thin wall, Chi's eyes wide in horror",
        scene_description="Split scene: Angry Guy bursting into the newly vacated stall with triumphant expression, Chi in the adjacent stall looking horrified with wide eyes as explosive booming sounds reverberate through the thin partition wall, SFX explosion imagery",
    ),
    StorySegment(
        id=7, text="我嘅腦海就出現咗尼亞瓜拉大瀑布同埋黃河炒埋一碟咁", beat_type="resolution", emotion_level=4,
        characters=["Chi"], visual_density=11, completion_level="L3",
        completion_text="Chi's surreal imagination: Niagara Falls merged with the Yellow River in one epic chaotic scene, water and mud swirling together in a massive waterfall, surreal comedic imagery",
        scene_description="Chi's surreal imaginative vision: a massive epic waterfall scene combining Niagara Falls and the Yellow River, thundering cascades of water and golden-brown river current merging together in one fantastical chaotic panorama, Chi's face in foreground with mind-blown expression, surreal comedic exaggeration, epic scale",
    ),
]

analysis = StoryAnalysis(
    title="廁所驚魂",
    author="Chi",
    classification="action",
    segments=segments,
    characters=characters,
    emotion_curve=[2, 1, 3, 4, 5, 5, 4],
    panel_plan=[
        {"id": 1, "segments": [1, 2], "type": "image", "reason": "Establishing scene + waiting people"},
        {"id": 2, "segments": [3], "type": "text", "reason": "Chi enters, low-medium density"},
        {"id": 3, "segments": [4], "type": "image", "reason": "Rising action, high density door violence"},
        {"id": 4, "segments": [5], "type": "crop", "reason": "Rage close-up, crop from P3"},
        {"id": 5, "segments": [6], "type": "image", "reason": "Climax, explosion sounds"},
        {"id": 6, "segments": [7], "type": "image", "reason": "Surreal punchline, highest visual density"},
    ],
    ending_text="有時候，最震撼嘅風景，就喺最意想不到嘅地方。",
)

# === Phase 1: Manual storyboard ===
panels = [
    # P1: Establishing — coworking restroom + phone people
    PanelSpec(
        id=1, panel_type="image", size="splash", width_pct=100, height_px=280,
        shape="rect", emotion_level=2, visual_density=7,
        camera="wide shot, establishing the coworking restroom hallway",
        characters=["Phone Guy"],
        scene_prompt="Scene: A modern coworking space restroom hallway with three toilet stall doors side by side, clean white tiled walls but the stall doors look slightly worn and flimsy. Two people standing outside waiting, each absorbed in their smartphone playing mobile games, thumbs tapping. Bored waiting atmosphere. Wide establishing shot. Bright office fluorescent lighting.",
        aspect_ratio="16:9",
        source_panel=None, crop_object_position="50% 50%",
        narration="返coworking space工作，洗手間只有三格座廁，不同時候都很多人使用。有時候喺門外面見到啲人揸住部手機好似有打機。",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu="📱",
        caption=None, is_wide=True, layout_group=1, flow_order=1,
    ),
    # P2: Chi enters — text panel
    PanelSpec(
        id=2, panel_type="text", size="medium", width_pct=100, height_px=100,
        shape="rect", emotion_level=3, visual_density=6,
        camera="medium shot",
        characters=["Chi"],
        scene_prompt="",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration="有一日肚痛，剛好還有一格可以用嘅洗手間度。",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu="😱",
        caption=None, is_wide=True, layout_group=2, flow_order=2,
    ),
    # P3: Angry Guy pulling door — large, high density
    PanelSpec(
        id=3, panel_type="image", size="large", width_pct=60, height_px=350,
        shape="rect", emotion_level=4, visual_density=10,
        camera="dynamic medium shot, dramatic angle showing door bending",
        characters=["Angry Guy"],
        scene_prompt="Scene: Angry Guy aggressively yanking at a locked stall door handle with both hands, the cheap flimsy door bending and warping under the force, hinges straining and about to break. Intense frustrated expression, sweat on forehead, muscles tensed. The door looks fragile and cheap. Dynamic medium shot from low angle. Harsh restroom lighting with dramatic shadows.",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration=None, narration_pos="top-left",
        speech_bubbles=[], sfx="嘭！", sfx_style="bam", manpu="💢",
        caption=None, is_wide=False, layout_group=3, flow_order=3,
    ),
    # P4: Rage close-up — crop from P3
    PanelSpec(
        id=4, panel_type="crop", size="small", width_pct=40, height_px=350,
        shape="tilt-r", emotion_level=5, visual_density=8,
        camera="extreme close-up of enraged face",
        characters=["Angry Guy"],
        scene_prompt="",
        aspect_ratio="1:1",
        source_panel=3, crop_object_position="35% 25%",
        narration=None, narration_pos="top-left",
        speech_bubbles=[{"text": "FXXK！！", "type": "scream", "position": "right", "style": ""}],
        sfx=None, sfx_style="panic", manpu="💢",
        caption=None, is_wide=False, layout_group=3, flow_order=4,
    ),
    # P5: Climax — Angry Guy barges in, Chi horrified, explosion sounds
    PanelSpec(
        id=5, panel_type="image", size="large", width_pct=100, height_px=350,
        shape="rect", emotion_level=5, visual_density=9,
        camera="split composition, dynamic action shot",
        characters=["Angry Guy", "Chi"],
        scene_prompt="Scene: Split composition — on the left side, Angry Guy bursting triumphantly into a newly vacated toilet stall, door flying open. On the right side, Chi in the adjacent stall visible through the thin partition, eyes wide in shock and horror as massive explosive booming sounds reverberate through the wall. Visible sound waves radiating from the next stall. Intense comedic horror. Dynamic split shot. Bright fluorescent lighting with dramatic shadows.",
        aspect_ratio="16:9",
        source_panel=None, crop_object_position="50% 50%",
        narration=None, narration_pos="top-left",
        speech_bubbles=[], sfx="霹靂啪啦！！", sfx_style="bam", manpu="❗",
        caption=None, is_wide=True, layout_group=4, flow_order=5,
    ),
    # P6: Surreal punchline — Niagara Falls + Yellow River
    PanelSpec(
        id=6, panel_type="image", size="splash", width_pct=100, height_px=380,
        shape="rect", emotion_level=4, visual_density=11,
        camera="epic wide shot, surreal fantastical landscape",
        characters=["Chi"],
        scene_prompt="Scene: Chi's surreal imagination — a massive epic waterfall landscape combining Niagara Falls and the Yellow River, thundering cascades of turquoise water merging with golden-brown muddy river currents in one fantastical chaotic panorama. Epic scale, mist and spray everywhere, rainbow appearing through the mist. Chi's face in the foreground corner with a mind-blown stunned expression, jaw dropped. Surreal comedic exaggeration, epic cinematic scope. Dramatic lighting with rainbow and mist.",
        aspect_ratio="16:9",
        source_panel=None, crop_object_position="50% 50%",
        narration="我嘅腦海就出現咗尼亞瓜拉大瀑布同埋黃河炒埋一碟咁。",
        narration_pos="bottom-left",
        speech_bubbles=[{"text": "嘩…", "type": "thought", "position": "right", "style": ""}],
        sfx=None, sfx_style="clash", manpu="🤯",
        caption=None, is_wide=True, layout_group=5, flow_order=6,
    ),
]

storyboard = Storyboard(
    panels=panels,
    master_panel_ids=[1, 3, 5, 6],
    crop_panel_ids=[4],
    text_panel_ids=[2],
    total_credits=4,
    ending_text="有時候，最震撼嘅風景，就喺最意想不到嘅地方。",
    title="廁所驚魂",
    author="Chi",
)

storyboard.print_report()

# === Phase 2: Generate images via KIE.AI Z-Image ===
output_dir = "/home/node/.openclaw/workspace/student-comic-project/output/coworking-comic-ghibli"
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
html_path = os.path.join(output_dir, "comic-coworking-ghibli.html")
render_comic_html(storyboard, panel_images, html_path)
print(f"HTML saved: {html_path}")
print(f"\nDone! Open: file://{html_path}")