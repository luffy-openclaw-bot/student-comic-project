#!/usr/bin/env python3
"""Coco's Magical Collar — Realistic style, expanded 16-panel storyboard.
One panel per distinct scene. Uses crop strategy to keep credits reasonable.
"""
import os, time

os.environ["ART_STYLE"] = "realistic"
os.environ["IMAGE_PROVIDER"] = "kie"

from comic.analyze.story_parser import StoryAnalysis, StorySegment, CharacterInfo
from comic.storyboard.panel_planner import PanelSpec, Storyboard
from comic.generate.kie_client import submit_zimage, poll_zimage, download_image
from comic.generate.kie_prompt_builder import build_zimage_prompt
from comic.layout.template_engine import render_comic_html

characters = {
    "Coco": CharacterInfo("Coco",
        "Coco is a small brown puppy with floppy ears, bright curious black eyes, short soft brown fur, tiny body with stubby legs. Innocent curious appearance.",
        "AI inference"),
    "Milo": CharacterInfo("Milo",
        "Milo is a gray squirrel with bushy tail, bright dark eyes, quick darting movements, small agile body. Energetic excitable appearance.",
        "AI inference"),
    "Ruby": CharacterInfo("Ruby",
        "Ruby is a small robin redbreast bird with orange-red chest feathers, brown wings, bright worried dark eyes, delicate body. Gentle anxious appearance.",
        "AI inference"),
    "Hazel": CharacterInfo("Hazel",
        "Hazel is a barn owl with large round amber eyes, cream and brown speckled feathers, moon-shaped charm at neck, wise calm presence. Serene dignified appearance.",
        "AI inference"),
    "Mama Mouse": CharacterInfo("Mama Mouse",
        "Mama Mouse is a small grey field mouse with pink ears, tiny worried black eyes, soft grey fur. Gentle apologetic appearance.",
        "AI inference"),
    "Mr Pickles": CharacterInfo("Mr Pickles",
        "Mr Pickles is a fat orange tabby cat with sleepy half-closed green eyes, round belly, sleek orange fur. Lazy contented appearance.",
        "AI inference"),
}

segments = [
    StorySegment(1, "Coco sneaks under the porch despite being told not to", "setup", 2, ["Coco"], 8, "L2",
        "Puppy squeezing under a wooden porch", "A tiny brown puppy squeezing under a wooden porch into dusty shadows"),
    StorySegment(2, "Finds bright blue collar with silver sparkles in the dirt", "setup", 2, ["Coco"], 9, "L2",
        "Blue collar discovery in dirt under porch", "A bright blue collar half-buried in dirt with silver sparkles along its edge, found under a wooden porch"),
    StorySegment(3, "Milo the squirrel appears on fence: You found it!", "rising", 3, ["Coco","Milo"], 7, "L2",
        "Squirrel on fence greeting puppy", "A gray squirrel rushing along a backyard fence, skidding to a stop in front of a puppy"),
    StorySegment(4, "Coco and Milo introduce themselves, both amazed", "rising", 2, ["Coco","Milo"], 5, "L2",
        "Puppy and squirrel talking on fence", "A puppy and squirrel having a conversation on a backyard fence, both looking amazed"),
    StorySegment(5, "Milo says put it on — magic things are never boring", "rising", 3, ["Coco","Milo"], 5, "L2",
        "Squirrel urging puppy to wear collar", "A gray squirrel pointing excitedly at a blue collar, urging a puppy to put it on"),
    StorySegment(6, "Collar clicks on — whole yard fills with voices: bees, ants, butterfly", "climax", 4, ["Coco"], 10, "L2",
        "Magical backyard full of talking creatures", "A puppy wearing a glowing blue collar in a vibrant backyard surrounded by bees, ants, and a butterfly, all audible"),
    StorySegment(7, "Ruby the robin lands on birdbath crying about missing ribbon", "rising", 4, ["Ruby","Coco"], 7, "L2",
        "Distressed robin on birdbath", "A robin with orange-red chest perched on a stone birdbath looking tearful, a puppy watching below"),
    StorySegment(8, "Ruby explains eggs will get cold, Coco says we'll help", "rising", 3, ["Ruby","Coco"], 6, "L2",
        "Robin and puppy determination scene", "A robin looking worried about her nest, a small puppy looking up with determined eyes, collar glowing warmly"),
    StorySegment(9, "Following clues: red thread in daisies, tomato cage, garden bench, shiny marble", "rising", 3, ["Coco","Milo","Ruby"], 9, "L2",
        "Backyard investigation montage", "A puppy sniffing red thread among daisies, a squirrel on fence, a robin flying low, a shiny marble under a garden bench"),
    StorySegment(10, "Mr Pickles the orange cat sleeping on porch steps — not the culprit", "rising", 2, ["Coco","Mr Pickles"], 6, "L2",
        "Orange cat sleeping in sunshine on porch", "A fat orange cat sleeping on porch steps in warm sunlight, a puppy sniffing nearby finding no ribbon scent"),
    StorySegment(11, "Searching shed, hose reel, flowerpots, wheelbarrow — no ribbon. Ruby despairs", "falling", 3, ["Ruby","Coco"], 5, "L2",
        "Exhausted search, sad robin", "A robin looking small and defeated, a puppy searching flowerpots and a wheelbarrow with no success"),
    StorySegment(12, "Hazel the owl glides down with moon charm — the collar listens for needs", "turning", 4, ["Hazel","Coco","Milo"], 8, "L2",
        "Barn owl descending from oak tree", "A majestic barn owl gliding down from an old oak tree with a moon-shaped charm at her neck, landing near a puppy and squirrel"),
    StorySegment(13, "Hazel asks: what creature likes soft, shiny, safe? Milo: The mice!", "climax", 4, ["Hazel","Milo","Coco"], 6, "L2",
        "Owl's riddle, squirrel's realization", "A barn owl looking wise, a gray squirrel with tail twitching in sudden realization, a puppy perking up"),
    StorySegment(14, "Under the porch: mouse family with baby mice and the red ribbon", "climax", 5, ["Coco","Ruby","Mama Mouse"], 10, "L2",
        "Mouse family discovered with ribbon", "Under the porch, a mama mouse and baby mice huddled with a red ribbon woven around their nest"),
    StorySegment(15, "Mama mouse apologizes — babies were cold, only meant to borrow", "climax", 5, ["Mama Mouse","Ruby","Coco"], 7, "L2",
        "Mouse apology scene", "A mama mouse ducking her head apologetically, baby mice huddled together, a robin and puppy looking with empathy"),
    StorySegment(16, "Coco's plan: dryer lint + thistle fluff + feathers. Everyone works together", "resolution", 4, ["Coco","Milo","Ruby","Mama Mouse"], 8, "L3",
        "All animals cooperating to build warm nest", "A puppy dragging dryer lint, a squirrel carrying thistle fluff, a robin tucking feathers into a mouse nest, everyone cooperating"),
    StorySegment(17, "Ribbon returned to Ruby's nest. Milo tells forest guardian legend, Hazel's wisdom", "resolution", 3, ["Coco","Milo","Hazel"], 7, "L2",
        "Ribbon returned and legend shared", "A robin flying up to her nest with the red ribbon, a squirrel on a fence telling a story, an owl circling overhead"),
    StorySegment(18, "Nothing looked ordinary anymore. Tomorrow might be surprising too", "epilogue", 3, ["Coco","Milo"], 6, "L3",
        "Peaceful magical backyard at sunset", "A puppy and squirrel sitting together in a backyard at golden sunset, everything feeling magical and new"),
]

analysis = StoryAnalysis(
    title="Coco's Magical Collar", author="Anonymous", classification="action",
    segments=segments, characters=characters,
    emotion_curve=[2,2,3,2,3,4,4,3,3,2,3,4,4,5,5,4,3,3],
    panel_plan=[{"id":i+1,"segments":[s.id],"type":"image" if s.visual_density>=7 else "text","reason":""} for i,s in enumerate(segments)],
    ending_text="Nothing looked ordinary anymore. Tomorrow might be surprising too.",
)

# === 16-PANEL STORYBOARD ===
# Master images: 10, Crop panels: 3, Text panels: 3 = 10 credits ($0.040)

panels = [
    # P1: Coco sneaks under porch — splash
    PanelSpec(1, "image", "splash", 100, 280, "rect", 2, 8,
        "close-up low angle under porch", ["Coco"],
        "Scene: A tiny brown puppy with floppy ears squeezing under a wooden porch into dusty shadows. Sunlight streams through gaps in the boards creating dramatic light rays. The puppy looks curious and determined. Semi-realistic children's book illustration. Warm golden afternoon light.",
        "16:9", None, "50% 50%", "Coco was not supposed to be under the porch. But he was tiny, curious, and sure that something shiny was hiding in the dust.",
        "top-left", [], None, "clash", None, "top-right", None, True, 1, 1),

    # P2: Finds blue collar — large
    PanelSpec(2, "image", "large", 50, 320, "rect", 2, 9,
        "close-up on collar in dirt", ["Coco"],
        "Scene: A bright blue collar half-buried in dirt under a wooden porch, silver sparkles running around its edge. A tiny brown puppy's paw reaching toward it. Sunlight catches the collar making it glow. Semi-realistic children's book illustration. Warm dust-filled light rays.",
        "1:1", None, "50% 50%", None, "top-left", [], None, "clash", "✨", "top-right", None, False, 2, 2),

    # P3: Milo appears on fence — large
    PanelSpec(3, "image", "large", 50, 320, "rect", 3, 7,
        "medium shot, squirrel on fence facing puppy", ["Coco","Milo"],
        "Scene: A gray squirrel with bushy tail rushing along a backyard wooden fence, skidding to a stop in front of a tiny brown puppy. Both look surprised. Green garden background. Semi-realistic children's book illustration. Bright afternoon light.",
        "1:1", None, "50% 50%", None, "top-left",
        [{"text":"You found it!","type":"round","position":"right","style":""}], None, "clash", "❗", "top-right", None, False, 2, 3),

    # P4: Introduction — text panel
    PanelSpec(4, "text", "small", 50, 200, "rect", 2, 5,
        "text layout", ["Coco","Milo"], "", "1:1", None, "50% 50%",
        "\"I'm Milo,\" said the squirrel. \"This is the most exciting thing that has happened to me all week.\"\n\n\"I'm Coco,\" said Coco. \"This is the most exciting thing that has happened to me ever.\"",
        "top-left", [], None, "clash", None, "top-right", None, False, 2, 4),

    # P5: Put it on — crop from P3 (Milo pointing)
    PanelSpec(5, "crop", "small", 50, 200, "rect", 3, 5,
        "close-up squirrel", ["Milo"], "", "1:1", 3, "70% 30%",
        None, "top-left",
        [{"text":"Put it on. Magic things are never boring.","type":"round","position":"right","style":""}],
        None, "clash", None, "top-right", None, False, 2, 5),

    # P6: Collar clicks on — backyard fills with voices — splash (MASTER)
    PanelSpec(6, "image", "splash", 100, 300, "rect", 4, 10,
        "wide shot, puppy in center of magical backyard", ["Coco"],
        "Scene: A small brown puppy wearing a glowing bright blue collar sitting in the middle of a vibrant lush backyard garden. Bees buzz around colorful flowers, ants march on the ground, a butterfly drifts by. The puppy's eyes are wide with wonder. Magical golden light fills the yard. The collar emits a warm blue glow. Semi-realistic children's book illustration. Enchanting atmosphere.",
        "16:9", None, "50% 50%", "The collar clicked around his neck. At once, the whole yard filled with voices — bees buzzed, ants argued, a butterfly muttered.",
        "top-left", [], None, "clash", "✨", "top-right", None, True, 3, 6),

    # P7: Ruby on birdbath — crop from P6 (birdbath area)
    PanelSpec(7, "crop", "medium", 50, 250, "rect", 4, 7,
        "close-up on birdbath", ["Ruby"], "", "1:1", 6, "75% 35%",
        None, "top-left",
        [{"text":"My best nest ribbon is gone! My eggs will get cold!","type":"scream","position":"right","style":""}],
        None, "panic", "💧", "top-right", None, False, 3, 7),

    # P8: Coco says we'll help — text panel
    PanelSpec(8, "text", "small", 50, 200, "rect", 3, 5,
        "text layout", ["Coco","Ruby"], "", "1:1", None, "50% 50%",
        "Coco looked up at Ruby's nest in the maple tree, then at her worried face. His collar gave a tiny warm glow.\n\n\"We'll help,\" he said.",
        "top-left", [], None, "clash", None, "top-right", None, False, 3, 8),

    # P9: Following clues — large (MASTER)
    PanelSpec(9, "image", "large", 100, 300, "rect", 3, 9,
        "wide montage backyard investigation", ["Coco","Milo","Ruby"],
        "Scene: A backyard investigation — a small brown puppy sniffing a tiny red thread among white daisies, a gray squirrel searching along a fence line, a robin flying low over green grass. A vegetable patch with tomato cages visible. Semi-realistic children's book illustration. Bright warm afternoon light.",
        "16:9", None, "50% 50%", "They followed red threads through daisies, the vegetable patch, and under the garden bench. A shiny marble — but no ribbon.",
        "top-left", [], None, "clash", "🔍", "top-right", None, True, 4, 9),

    # P10: Mr Pickles sleeping — crop from P9 (porch steps area)
    PanelSpec(10, "crop", "small", 50, 200, "rect", 2, 6,
        "close-up on sleeping cat", ["Mr Pickles"], "", "1:1", 9, "20% 80%",
        None, "top-left",
        [{"text":"No ribbon smell. Just cat and sunshine.","type":"round","position":"left","style":""}],
        None, "clash", None, "top-right", None, False, 4, 10),

    # P11: Search continues, Ruby despairs — text panel
    PanelSpec(11, "text", "small", 50, 180, "rect", 3, 5,
        "text layout", ["Ruby","Coco"], "", "1:1", None, "50% 50%",
        "They searched the shed, the hose reel, the flowerpots, the wheelbarrow. No ribbon.\n\nRuby's voice grew small. \"Maybe I should just use dry grass.\"",
        "top-left", [], None, "clash", "💧", "top-right", None, False, 4, 11),

    # P12: Hazel the owl descends — large (MASTER)
    PanelSpec(12, "image", "large", 60, 350, "rect", 4, 8,
        "medium shot owl landing near puppy and squirrel", ["Hazel","Coco","Milo"],
        "Scene: A majestic barn owl with large round amber eyes and cream-brown speckled feathers gliding down from an old oak tree, landing gracefully near a small brown puppy and gray squirrel. A tiny moon-shaped charm hangs at the owl's neck. The puppy and squirrel look up with wonder. Semi-realistic children's book illustration. Soft golden sunset light.",
        "1:1", None, "50% 50%", None, "top-left",
        [{"text":"The collar listens for needs.","type":"round","position":"right","style":""}],
        None, "clash", "🦉", "top-right", None, False, 5, 12),

    # P13: The riddle — crop from P12 (Milo's reaction)
    PanelSpec(13, "crop", "small", 40, 350, "tilt-r", 4, 6,
        "close-up squirrel realization", ["Milo","Hazel"], "", "1:1", 12, "30% 70%",
        None, "top-left",
        [{"text":"What creature likes soft things, shiny things, and small safe places?","type":"round","position":"right","style":""},
         {"text":"The mice!","type":"scream","position":"left","style":""}],
        None, "clash", "💡", "top-right", "The mice!", False, 5, 13),

    # P14: Under the porch — mouse family — large (MASTER)
    PanelSpec(14, "image", "large", 60, 350, "rect", 5, 10,
        "close-up under porch, mouse family revealed", ["Coco","Ruby","Mama Mouse"],
        "Scene: Under a wooden porch in soft shadows, a mama mouse with three tiny baby mice with wiggly ears huddled together, a red ribbon woven around their small nest. A small brown puppy and a robin peering in from the porch opening. Warm soft light filtering through porch board gaps. Semi-realistic children's book illustration. Emotional tender atmosphere.",
        "1:1", None, "50% 50%", None, "top-left",
        [{"text":"I'm sorry. The babies were cold. I only meant to borrow it.","type":"round","position":"right","style":""}],
        None, "clash", "💔", "top-right", None, False, 5, 14),

    # P15: Mama mouse apology — crop from P14
    PanelSpec(15, "crop", "small", 40, 350, "rect", 5, 7,
        "close-up baby mice and mama", ["Mama Mouse"], "", "1:1", 14, "60% 60%",
        None, "top-left",
        [{"text":"You should have asked.","type":"round","position":"right","style":""},
         {"text":"I will. I just panicked.","type":"round","position":"left","style":""}],
        None, "clash", None, "top-right", None, False, 5, 15),

    # P16: Everyone works together — splash (MASTER)
    PanelSpec(16, "image", "splash", 100, 320, "rect", 4, 8,
        "wide warm shot, all animals cooperating", ["Coco","Milo","Ruby","Mama Mouse"],
        "Scene: A heartwarming backyard scene — a small brown puppy dragging soft dryer lint, a gray squirrel carrying fluffy thistle fluff, a robin tucking feathers into a cozy mouse nest under the porch. Baby mice warm and snug. All animals cooperating happily. Semi-realistic children's book illustration. Warm golden afternoon lighting.",
        "16:9", None, "50% 50%", "Coco dragged dryer lint. Milo brought thistle fluff. Ruby tucked in feathers. The nest was warm. The ribbon was returned.",
        "top-left", [], None, "clash", "❤️", "top-right", None, True, 6, 16),

    # P17: Legend and wisdom — text panel
    PanelSpec(17, "text", "medium", 100, 160, "rect", 3, 6,
        "text layout", ["Milo","Hazel"], "", "16:9", None, "50% 50%",
        "Milo whispered: \"That collar belonged to a forest guardian.\"\n\nHazel said: \"Old stories often keep one true piece inside them. The collar appears when someone is ready to help.\"",
        "top-left", [], None, "clash", None, "top-right", None, True, 6, 17),

    # P18: Nothing ordinary anymore — splash (MASTER)
    PanelSpec(18, "image", "splash", 100, 300, "rect", 3, 6,
        "wide peaceful golden sunset shot", ["Coco","Milo"],
        "Scene: A small brown puppy and a gray squirrel sitting together on a backyard fence at golden sunset. Everything looks magical and warm. The puppy's blue collar glows softly. Ruby humming in her nest in the maple tree. Baby mice warm under the porch. Peaceful hopeful atmosphere. Semi-realistic children's book illustration. Beautiful golden hour lighting.",
        "16:9", None, "50% 50%", "Nothing looked ordinary anymore.",
        "bottom-left",
        [{"text":"Tomorrow might be surprising too.","type":"thought","position":"right","style":""}],
        None, "clash", None, "top-right", None, True, 7, 18),
]

storyboard = Storyboard(
    panels=panels,
    master_panel_ids=[1,2,3,6,9,12,14,16,18],
    crop_panel_ids=[5,7,10,13,15],
    text_panel_ids=[4,8,11,17],
    total_credits=9,
    ending_text="Nothing looked ordinary anymore. Tomorrow might be surprising too.",
    title="Coco's Magical Collar",
    author="Anonymous",
)

storyboard.print_report()

# === Phase 2: Generate images ===
output_dir = "/home/node/.openclaw/workspace/student-comic-project/output/coco-comic-v2"
os.makedirs(output_dir, exist_ok=True)
panel_images = {}

print(f"\n=== Phase 2: Generating {storyboard.total_credits} images via KIE.AI Z-Image (${storyboard.total_credits * 0.004}) ===\n")

for pid in storyboard.master_panel_ids:
    panel = next(p for p in panels if p.id == pid)
    prompt = build_zimage_prompt(panel, analysis)
    print(f"--- Panel {pid} ({panel.size}, {panel.aspect_ratio}) | {len(prompt)} chars ---")
    try:
        task_id = submit_zimage(prompt, aspect_ratio=panel.aspect_ratio)
        print(f"  Task: {task_id}")
        img_url = poll_zimage(task_id, max_attempts=80, interval=3)
        img_path = os.path.join(output_dir, f"panel_{pid}.jpg")
        size = download_image(img_url, img_path)
        panel_images[pid] = img_path
        print(f"  OK: {size} bytes")
        time.sleep(1)
    except Exception as e:
        print(f"  ERROR: {e}")

print(f"\n=== Phase 2 complete: {len(panel_images)}/{len(storyboard.master_panel_ids)} ===\n")

# === Phase 3: Render HTML ===
html_path = os.path.join(output_dir, "comic-coco-v2.html")
render_comic_html(storyboard, panel_images, html_path)
print(f"HTML: {html_path}")
print(f"Link: https://comic.apihubs.dev/coco-comic-v2/comic-coco-v2.html")