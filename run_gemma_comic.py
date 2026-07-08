#!/usr/bin/env python3
"""
Manual comic generation script for Gemma's adventure story.
Chibi (Q版可愛風) style, 8 master images via KIE.AI Z-Image.
"""
import os
import sys
import time

os.environ["ART_STYLE"] = "chibi"
os.environ["IMAGE_PROVIDER"] = "kie"

from comic.analyze.story_parser import StoryAnalysis, StorySegment, CharacterInfo
from comic.storyboard.panel_planner import PanelSpec, Storyboard
from comic.generate.kie_client import submit_zimage, poll_zimage, download_image
from comic.generate.kie_prompt_builder import build_zimage_prompt
from comic.layout.template_engine import render_comic_html

# ============================================================
# Phase 0: Story analysis — Gemma's adventure
# ============================================================
characters = {
    "Gemma_Young": CharacterInfo(
        name="Gemma_Young",
        char_block="Young Gemma is an 8-year-old adventurous girl with sandy blonde pigtails, round glasses, round chubby face, large sparkly eyes, wearing a brown leather satchel and simple green jungle clothes, small build. Curious brave cheerful appearance.",
        appearance_note="Young version — jungle adventure",
    ),
    "Gemma_Adult": CharacterInfo(
        name="Gemma_Adult",
        char_block="Gemma is a 23-year-old young woman explorer with sandy blonde hair in a single braid, round glasses, determined face, large bright eyes, wearing a blue sailor jacket with brown satchel and purple ribbon, slim athletic build. Confident adventurous appearance.",
        appearance_note="Adult version — sea explorer captain",
    ),
    "Milo": CharacterInfo(
        name="Milo",
        char_block="Milo is a small ring-tailed lemur with grey-white fur, big round yellow eyes, long bushy striped black-and-white tail, tiny expressive paws. Mischievous adorable cute appearance.",
        appearance_note="Gemma's loyal lemur companion",
    ),
    "Jaguar": CharacterInfo(
        name="Jaguar",
        char_block="A black jaguar with sleek dark fur, sharp yellow eyes, powerful build, brass bell tied to tail with purple ribbon. Fierce intimidating appearance.",
        appearance_note="Recurring antagonist",
    ),
    "Charles": CharacterInfo(
        name="Charles",
        char_block="Charles Bucket is a tall man with dark curly hair, long nose, twirled mustache, tricorn hat, wearing colorful merchant coat with trinkets. Charming cunning suspicious appearance.",
        appearance_note="Sea merchant / rival treasure hunter",
    ),
    "Willow": CharacterInfo(
        name="Willow",
        char_block="Willow is a small elderly woman with pink pigtails, wrinkled round face, sharp narrow eyes, wearing a paint-stained artist jacket. Eccentric artistic mysterious appearance.",
        appearance_note="Tree guardian who paints dreams",
    ),
}

segments = [
    StorySegment(
        id=1, text="Young Gemma sneaks through dense tropical jungle, finding adventure.",
        beat_type="setup", emotion_level=3,
        characters=["Gemma_Young"], visual_density=9, completion_level="L2",
        completion_text="Dense tropical rainforest with tall trees, red ti plants, thick vines, dappled morning light",
        scene_description="Dense tropical jungle with tall trees, red ti plants, thick liana vines, morning light filtering through canopy",
    ),
    StorySegment(
        id=2, text="Gemma discovers a black jaguar pinning a golden mole in a small clearing.",
        beat_type="trigger", emotion_level=5,
        characters=["Gemma_Young", "Jaguar"], visual_density=10, completion_level="L2",
        completion_text="Small jungle clearing, jaguar with paw on golden mole, Gemma hiding behind leaves watching",
        scene_description="Small clearing in jungle, black jaguar standing over tiny golden mole, Gemma peeking through leaves",
    ),
    StorySegment(
        id=3, text="Gemma ties her brass bell to the jaguar's tail to create a distraction and rescue the mole.",
        beat_type="conflict", emotion_level=6,
        characters=["Gemma_Young", "Jaguar"], visual_density=11, completion_level="L2",
        completion_text="Gemma stealthily tying purple ribbon and brass bell to jaguar's tail, jaguar distracted by rock throw",
        scene_description="Gemma sneaking behind jaguar, tying brass bell with purple ribbon to its tail, jungle setting",
    ),
    StorySegment(
        id=4, text="Fifteen years later, adult Gemma sails the open ocean on the Mystic Reed with Milo.",
        beat_type="setup", emotion_level=3,
        characters=["Gemma_Adult", "Milo"], visual_density=9, completion_level="L2",
        completion_text="Small sailboat on bright blue ocean, saltwater spray, clear sky, Gemma at helm, Milo on shoulder",
        scene_description="Sailboat on open blue ocean under bright sky, Gemma at steering wheel, Milo on her shoulder, saltwater spray",
    ),
    StorySegment(
        id=5, text="Inside a red stone cave on Forgotten Island, Gemma and Milo discover a wooden chest.",
        beat_type="discovery", emotion_level=5,
        characters=["Gemma_Adult", "Milo"], visual_density=10, completion_level="L2",
        completion_text="Dark cave with deep red stone walls, torch light, wooden chest with gold trim and lock in center, compass glowing",
        scene_description="Dark red stone cave lit by torchlight, ornate wooden chest with gold lock in center, compass vibrating on Gemma's neck",
    ),
    StorySegment(
        id=6, text="The jaguar attacks in the cave. Milo grabs its tail, snapping off the bell. They escape with a tiny ship.",
        beat_type="climax", emotion_level=7,
        characters=["Gemma_Adult", "Milo", "Jaguar"], visual_density=12, completion_level="L2",
        completion_text="Jaguar leaping toward Gemma in torchlit cave, Milo grabbing jaguar tail, water splashing from chest, action scene",
        scene_description="Jaguar pouncing in torchlit cave, Milo grabbing its tail, bell flying off, water splashing from chest, dynamic action",
    ),
    StorySegment(
        id=7, text="At sea, Gemma meets Charles Bucket, a mysterious merchant with a cluttered boat.",
        beat_type="encounter", emotion_level=4,
        characters=["Gemma_Adult", "Milo", "Charles"], visual_density=9, completion_level="L2",
        completion_text="Two boats side by side on open ocean, Gemma on clean sailboat, Charles on cluttered trinket-filled boat, talking across rails",
        scene_description="Two boats alongside each other on blue ocean, Gemma on Mystic Reed, Charles on cluttered Dusty Rust Busket with trinkets",
    ),
    StorySegment(
        id=8, text="In the Forest of Misfortune, Gemma finds an enormous glowing orange tree with two mysterious doors.",
        beat_type="discovery", emotion_level=5,
        characters=["Gemma_Adult", "Milo"], visual_density=11, completion_level="L2",
        completion_text="Giant tree with orange glow in dark forest clearing, two small doors at base (one blue, one not), circular grass clearing",
        scene_description="Enormous tree with warm orange glow in forest clearing, two small doors at base, mossy roots, twilight atmosphere",
    ),
    StorySegment(
        id=9, text="Gemma discovers a secret observatory inside a silver dome by a lake, with a giant telescope pointing to the stars.",
        beat_type="climax", emotion_level=6,
        characters=["Gemma_Adult", "Milo"], visual_density=12, completion_level="L2",
        completion_text="Circular observatory interior with giant telescope, starry sky through dome hole, glowing constellation book, silver dome",
        scene_description="Inside silver dome observatory, large telescope pointing up through open dome hole to starry night sky, glowing book with constellations",
    ),
]

analysis = StoryAnalysis(
    title="Gemma and the Most Greatest Treasure in the World",
    author="Story Author",
    classification="action",
    segments=segments,
    characters=characters,
    emotion_curve=[3, 5, 6, 3, 5, 7, 4, 5, 6],
    panel_plan=[
        {"id": 1, "segments": [1], "type": "image", "reason": "Opening — jungle establishing"},
        {"id": 2, "segments": [2], "type": "text", "reason": "Milo decoy narration"},
        {"id": 3, "segments": [2], "type": "image", "reason": "Jaguar discovery — key visual"},
        {"id": 4, "segments": [2], "type": "crop", "reason": "Jaguar close-up reaction"},
        {"id": 5, "segments": [3], "type": "image", "reason": "Bell rescue — action climax of Ch1"},
        {"id": 6, "segments": [4], "type": "text", "reason": "Time skip narration"},
        {"id": 7, "segments": [4], "type": "image", "reason": "Adult Gemma sailing — establishing"},
        {"id": 8, "segments": [5], "type": "image", "reason": "Cave chest discovery"},
        {"id": 9, "segments": [5], "type": "crop", "reason": "Compass needle close-up"},
        {"id": 10, "segments": [6], "type": "image", "reason": "Jaguar attack — climax action"},
        {"id": 11, "segments": [7], "type": "image", "reason": "Meeting Charles Bucket"},
        {"id": 12, "segments": [8], "type": "image", "reason": "Giant glowing tree discovery"},
        {"id": 13, "segments": [8], "type": "crop", "reason": "Willow window close-up"},
        {"id": 14, "segments": [9], "type": "image", "reason": "Observatory climax — splash"},
        {"id": 15, "segments": [9], "type": "text", "reason": "Flood escape + scroll recovery"},
        {"id": 16, "segments": [9], "type": "text", "reason": "Ending — unicorns discovered"},
    ],
    ending_text="And we're going to find them. — Captain Gemma",
)

# ============================================================
# Phase 1: Storyboard — 16 panels (8 image + 3 crop + 5 text)
# ============================================================
panels = [
    # Panel 1: Opening — young Gemma in jungle (splash, master image)
    PanelSpec(
        id=1, panel_type="image", size="splash", width_pct=100, height_px=300,
        shape="rect", emotion_level=3, visual_density=9,
        camera="wide shot, establishing the jungle scene from a low angle",
        characters=["Gemma_Young"],
        scene_prompt="Scene: Young Gemma sneaking through dense tropical jungle with tall trees, red ti plants, and thick hanging vines. She is pushing through large green leaves with an excited expression, brown satchel at her waist. Morning sunlight filters through the thick canopy creating dappled light. Curious adventurous mood. Wide establishing shot, low angle. Deep tropical rainforest with vibrant greens and red ti plants.",
        aspect_ratio="16:9",
        source_panel=None, crop_object_position="50% 50%",
        narration="Gemma loved the jungle. Every morning, she sneaked out for adventure.",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="bam", manpu=None,
        caption="Chapter 1: Golden", is_wide=True, layout_group=1, flow_order=1, manpu_pos="top-right",
    ),
    # Panel 2: Text — Milo decoy
    PanelSpec(
        id=2, panel_type="text", size="medium", width_pct=100, height_px=80,
        shape="rect", emotion_level=2, visual_density=2,
        camera="medium shot",
        characters=["Milo"],
        scene_prompt="",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration="Milo, her ring-tailed lemur, lay in her bed wearing a straw wig with pigtails. Dad said: \"Her snoring is getting worse. It doesn't even sound human!\"",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="bam", manpu="🤭",
        caption=None, is_wide=True, layout_group=2, flow_order=2, manpu_pos="top-right",
    ),
    # Panel 3: Jaguar discovers golden mole (large, master image)
    PanelSpec(
        id=3, panel_type="image", size="large", width_pct=65, height_px=350,
        shape="rect", emotion_level=5, visual_density=10,
        camera="medium shot, slightly low angle showing jaguar dominance",
        characters=["Gemma_Young", "Jaguar"],
        scene_prompt="Scene: In a small jungle clearing, a black jaguar stands with one paw pinning a tiny golden mole to the ground. Young Gemma peeks through leaves at the edge, eyes wide with shock behind round glasses. Dramatic jungle clearing with dappled light. Tense suspenseful mood. Medium shot, low angle. Lush green clearing with filtered sunlight.",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration="In a small clearing, a black jaguar trapped a golden mole. Gemma froze.",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="bam", manpu="❗",
        caption=None, is_wide=False, layout_group=3, flow_order=3, manpu_pos="top-right",
    ),
    # Panel 4: Crop — jaguar face close-up
    PanelSpec(
        id=4, panel_type="crop", size="small", width_pct=35, height_px=350,
        shape="tilt-r", emotion_level=6, visual_density=7,
        camera="extreme close-up of jaguar face",
        characters=["Jaguar"],
        scene_prompt="",
        aspect_ratio="1:1",
        source_panel=3, crop_object_position="70% 25%",
        narration=None, narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="bam", manpu="💢",
        caption=None, is_wide=False, layout_group=3, flow_order=4, manpu_pos="top-right",
    ),
    # Panel 5: Bell rescue — action (large, master image)
    PanelSpec(
        id=5, panel_type="image", size="large", width_pct=100, height_px=320,
        shape="rect", emotion_level=6, visual_density=11,
        camera="dynamic medium shot, side angle showing stealth action",
        characters=["Gemma_Young", "Jaguar"],
        scene_prompt="Scene: Young Gemma stealthily tying a purple ribbon around a brass bell onto the jaguar's tail from behind. The jaguar is looking the other way, distracted. Gemma has one pigtail undone, concentrating hard with tongue out. Jungle foliage around them. Tense stealthy mood. Dynamic medium shot from the side. Dense jungle background with vines and leaves.",
        aspect_ratio="16:9",
        source_panel=None, crop_object_position="50% 50%",
        narration="She tied her favorite brass bell to the jaguar's tail. When the bell jingled, the jaguar chased the sound — and the mole was free!",
        narration_pos="top-left",
        speech_bubbles=[], sfx="叮！叮！", sfx_style="clash", manpu="💡",
        caption=None, is_wide=True, layout_group=4, flow_order=5, manpu_pos="top-right",
    ),
    # Panel 6: Text — time skip
    PanelSpec(
        id=6, panel_type="text", size="medium", width_pct=100, height_px=80,
        shape="rect", emotion_level=3, visual_density=2,
        camera="medium shot",
        characters=["Gemma_Adult"],
        scene_prompt="",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration="Fifteen years later, Captain Gemma sailed the Eight Seas with Milo. The golden mole had given her a compass — old, broken, but destined for something greater.",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="bam", manpu="⏳",
        caption="Chapter 2: Crooked", is_wide=True, layout_group=5, flow_order=6, manpu_pos="top-right",
    ),
    # Panel 7: Adult Gemma sailing (splash, master image)
    PanelSpec(
        id=7, panel_type="image", size="splash", width_pct=100, height_px=300,
        shape="rect", emotion_level=3, visual_density=9,
        camera="wide shot from the bow of the boat, showing ocean and sky",
        characters=["Gemma_Adult", "Milo"],
        scene_prompt="Scene: Adult Gemma stands at the helm of a small wooden sailboat, the Mystic Reed, on a bright blue ocean. Milo the ring-tailed lemur sits on her shoulder squinting from saltwater spray. Wind in her hair, glasses speckled with sea spray. Bright midday sun, blue sky, white waves. Adventurous hopeful mood. Wide shot from the bow. Open ocean with horizon line, clear blue sky.",
        aspect_ratio="16:9",
        source_panel=None, crop_object_position="50% 50%",
        narration="Captain Gemma searched for the Forgotten Island — where the most greatest treasure in the world was hidden.",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="bam", manpu=None,
        caption=None, is_wide=True, layout_group=6, flow_order=7, manpu_pos="top-right",
    ),
    # Panel 8: Cave chest discovery (medium, master image)
    PanelSpec(
        id=8, panel_type="image", size="large", width_pct=60, height_px=340,
        shape="rect", emotion_level=5, visual_density=10,
        camera="medium shot, torchlit atmosphere with dramatic shadows",
        characters=["Gemma_Adult", "Milo"],
        scene_prompt="Scene: Inside a dark cave with deep red stone walls, Gemma holds a flaming torch. In the center sits an ornate wooden chest with gold trim and a gold lock. Milo points excitedly at the lock. The compass around Gemma's neck glows and vibrates. Dramatic torchlit cave with dancing shadows. Mysterious discovery mood. Medium shot with warm torch glow. Red stone cave walls, dark atmosphere, treasure chest glowing.",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration="Inside a cave on the Forgotten Island, they found a locked chest. The broken compass needle began to shake.",
        narration_pos="top-left",
        speech_bubbles=[], sfx="咔噠！", sfx_style="clash", manpu="❗",
        caption=None, is_wide=False, layout_group=7, flow_order=8, manpu_pos="top-right",
    ),
    # Panel 9: Crop — compass needle close-up
    PanelSpec(
        id=9, panel_type="crop", size="small", width_pct=40, height_px=340,
        shape="tilt-l", emotion_level=5, visual_density=6,
        camera="extreme close-up of compass needle",
        characters=["Gemma_Adult"],
        scene_prompt="",
        aspect_ratio="1:1",
        source_panel=8, crop_object_position="50% 80%",
        narration="The jagged silver needle was the key.",
        narration_pos="top-left",
        speech_bubbles=[], sfx="嗡嗡嗡", sfx_style="panic", manpu="❗",
        caption=None, is_wide=False, layout_group=7, flow_order=9, manpu_pos="top-right",
    ),
    # Panel 10: Jaguar attack in cave (large, master image)
    PanelSpec(
        id=10, panel_type="image", size="large", width_pct=100, height_px=340,
        shape="rect", emotion_level=7, visual_density=12,
        camera="dynamic action shot, dramatic angle with motion blur feel",
        characters=["Gemma_Adult", "Milo", "Jaguar"],
        scene_prompt="Scene: Inside the torchlit cave, the black jaguar leaps toward Gemma with teeth bared. Milo the lemur swings from the shadows grabbing the jaguar's tail. The brass bell flies off. Water splashes from the open chest. Dynamic chaotic action. Intense dangerous mood. Dynamic action shot with dramatic angle. Dark red cave lit by wild torchlight, water splashing, action chaos.",
        aspect_ratio="16:9",
        source_panel=None, crop_object_position="50% 50%",
        narration="The jaguar returned! But Milo grabbed its tail, snapping off the bell. They grabbed the tiny ship and escaped!",
        narration_pos="top-left",
        speech_bubbles=[], sfx="嘩啦！", sfx_style="bam", manpu="💢",
        caption="Chapter 3: Freed", is_wide=True, layout_group=8, flow_order=10, manpu_pos="top-right",
    ),
    # Panel 11: Meeting Charles Bucket (medium, master image)
    PanelSpec(
        id=11, panel_type="image", size="medium", width_pct=55, height_px=300,
        shape="rect", emotion_level=4, visual_density=9,
        camera="medium shot, two-shot composition across boat rails",
        characters=["Gemma_Adult", "Milo", "Charles"],
        scene_prompt="Scene: Two boats side by side on the open blue ocean. Gemma stands on the rail of her clean sailboat. Charles Bucket, a tall man with curly dark hair, mustache, and tricorn hat, stands on his cluttered trinket-filled boat. Milo hides a scroll behind his back. Curious cautious meeting mood. Medium two-shot across rails. Bright ocean, two contrasting boats — clean vs cluttered with trinkets.",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration="A mysterious merchant named Charles Bucket appeared. He traded riddles for a purple ribbon.",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu="🤔",
        caption=None, is_wide=False, layout_group=9, flow_order=11, manpu_pos="top-right",
    ),
    # Panel 12: Giant glowing tree (large, master image)
    PanelSpec(
        id=12, panel_type="image", size="large", width_pct=60, height_px=360,
        shape="rect", emotion_level=5, visual_density=11,
        camera="low angle wide shot, looking up at the massive tree",
        characters=["Gemma_Adult", "Milo"],
        scene_prompt="Scene: In a dark forest clearing at twilight, an enormous tree with a warm orange glow towers above. Two small doors are at its base — one painted blue, the other a different color. Mossy roots surround the base. Gemma and Milo stand tiny at the base looking up in awe. Magical mysterious mood. Low angle wide shot looking up. Dark forest with glowing orange tree as focal point, twilight atmosphere.",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration="In the Forest of Misfortune, they found a colossal glowing tree with two doors. Willow, the tree guardian, gave them a riddle.",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu="❗",
        caption="Chapter 8: Wooded", is_wide=False, layout_group=10, flow_order=12, manpu_pos="top-right",
    ),
    # Panel 13: Crop — Willow at window
    PanelSpec(
        id=13, panel_type="crop", size="small", width_pct=40, height_px=360,
        shape="rect", emotion_level=4, visual_density=6,
        camera="close-up of Willow at her window",
        characters=["Willow"],
        scene_prompt="",
        aspect_ratio="1:1",
        source_panel=12, crop_object_position="50% 15%",
        narration="\"Extraordinary is not easy,\" said Willow.",
        narration_pos="bottom-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu=None,
        caption=None, is_wide=False, layout_group=10, flow_order=13, manpu_pos="top-right",
    ),
    # Panel 14: Observatory with telescope (splash, master image)
    PanelSpec(
        id=14, panel_type="image", size="splash", width_pct=100, height_px=340,
        shape="rect", emotion_level=6, visual_density=12,
        camera="wide shot inside dome looking up at the open hole with stars",
        characters=["Gemma_Adult", "Milo"],
        scene_prompt="Scene: Inside a silver dome observatory, a giant brass telescope points up through an open hole in the dome to a brilliant starry night sky. Gemma looks through the eyepiece with wonder. Milo holds a glowing book showing constellations. The dome interior is circular with curved metal walls. Awe-inspiring cosmic mood. Wide shot looking up through the dome opening. Silver dome interior, giant telescope, starry sky visible through opening, glowing constellation book.",
        aspect_ratio="16:9",
        source_panel=None, crop_object_position="50% 50%",
        narration="Inside a secret observatory, Gemma found the constellation Pyxis — the mariner's compass. A silver scroll fell from the telescope.",
        narration_pos="top-left",
        speech_bubbles=[], sfx="✨", sfx_style="clash", manpu="🤩",
        caption="Chapter 12-13: Hidden & Blurry", is_wide=True, layout_group=11, flow_order=14, manpu_pos="top-right",
    ),
    # Panel 15: Text — climax escape + scroll recovery
    PanelSpec(
        id=15, panel_type="text", size="large", width_pct=100, height_px=100,
        shape="rect", emotion_level=7, visual_density=3,
        camera="medium shot",
        characters=["Gemma_Adult", "Milo", "Charles"],
        scene_prompt="",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration="Charles Bucket appeared with the jaguar! He wanted the scroll. But Gemma pulled a hidden switch — water flooded the dome. In the chaos, Milo secretly grabbed the scroll with his tail. They escaped on the Dusty Rust Busket!",
        narration_pos="top-left",
        speech_bubbles=[], sfx="嘩啦！", sfx_style="bam", manpu="💢",
        caption="Chapter 14-15: Combative & Sneaky", is_wide=True, layout_group=12, flow_order=15, manpu_pos="top-right",
    ),
    # Panel 16: Text — ending with unicorns
    PanelSpec(
        id=16, panel_type="text", size="large", width_pct=100, height_px=120,
        shape="rect", emotion_level=5, visual_density=4,
        camera="wide shot",
        characters=["Gemma_Adult", "Milo"],
        scene_prompt="",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration="The scroll was a map — to magical creatures! Unicorns, sea monsters, phoenixes... real, all of them. Gemma looked down at a green valley and saw twelve unicorns grazing. \"Everyone's looking for them,\" she said. \"And we're going to find them.\"",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu="✨",
        caption="Chapter 17: Open — The End", is_wide=True, layout_group=13, flow_order=16, manpu_pos="top-right",
    ),
]

storyboard = Storyboard(
    panels=panels,
    master_panel_ids=[p.id for p in panels if p.panel_type == "image"],
    crop_panel_ids=[p.id for p in panels if p.panel_type == "crop"],
    text_panel_ids=[p.id for p in panels if p.panel_type == "text"],
    total_credits=len([p for p in panels if p.panel_type == "image"]),
    ending_text="And we're going to find them. — Captain Gemma",
    title="Gemma and the Most Greatest Treasure in the World",
    author="Story Author",
)

storyboard.print_report()

# ============================================================
# Phase 2: Generate images via KIE.AI Z-Image
# ============================================================
output_dir = "/home/node/.openclaw/workspace/student-comic-project/output/gemma-chibi"
os.makedirs(output_dir, exist_ok=True)

panel_images = {}

print(f"\n=== Phase 2: Generating images via KIE.AI Z-Image (chibi style) ===")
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