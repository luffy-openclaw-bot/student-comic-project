#!/usr/bin/env python3
"""Manual comic generation for Kelly Criterion essay — Realistic style.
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
    "Gambler": CharacterInfo(
        name="Gambler",
        char_block="A 35-year-old Chinese man with neat combed black hair, sharp intelligent eyes behind rectangular glasses, wearing a dark navy suit with white shirt, medium build. Professional analytical appearance.",
        appearance_note="AI inference — represents the investor/gambler archetype",
    ),
    "Trader": CharacterInfo(
        name="Trader",
        char_block="A 30-year-old Chinese woman with shoulder-length black hair, confident expression, wearing a business casual blouse, slim build. Sharp focused appearance.",
        appearance_note="AI inference — represents the professional trader",
    ),
}

segments = [
    StorySegment(
        id=1, text="凯利公式系投资同博彩界嘅神级工具", beat_type="setup", emotion_level=2,
        characters=["Gambler"], visual_density=6, completion_level="L2",
        completion_text="Professional setting with stock charts, casino elements, golden Kelly formula glowing",
        scene_description="A split scene: on one side a stock market trading screen with green and red candles, on the other side a roulette table, a glowing golden formula f=(bp-q)/b floating in the center connecting both worlds",
    ),
    StorySegment(
        id=2, text="公式嘅真面目 f=(bp-q)/b，逐个字母翻译", beat_type="setup", emotion_level=2,
        characters=[], visual_density=3, completion_level="L1",
        completion_text="Formula breakdown with annotations",
        scene_description="The Kelly formula displayed prominently with each variable annotated: f=fraction, b=odds, p=probability, q=1-p",
    ),
    StorySegment(
        id=3, text="举个栗子：抛硬币60%赢面，1赔1，代入公式f=0.2", beat_type="rising", emotion_level=3,
        characters=["Gambler"], visual_density=8, completion_level="L2",
        completion_text="Coin flip scenario with calculation visualization",
        scene_description="A man flipping a coin, surrounded by floating calculation elements showing p=0.6, b=1, q=0.4, the formula f=(1x0.6-0.4)/1=0.2, and 20% appearing as the result, semi-realistic educational illustration style",
    ),
    StorySegment(
        id=4, text="铁律一：唔着数唔好玩，f系负数就唔好落注", beat_type="rising", emotion_level=3,
        characters=["Gambler"], visual_density=5, completion_level="L2",
        completion_text="Warning scene with negative result and red X",
        scene_description="A man looking at a calculation showing f<0 with a red warning symbol, shaking his head and walking away from a betting table, cautionary atmosphere",
    ),
    StorySegment(
        id=5, text="铁律二：绝对唔好All-in，99%赢面f都唔系100%", beat_type="rising", emotion_level=4,
        characters=["Gambler"], visual_density=7, completion_level="L2",
        completion_text="All-in disaster scene, everything on one bet",
        scene_description="A dramatic scene of a man pushing all his chips to the center of the table, but a shadowy figure of failure looming behind him, a 1% crack in the foundation visible, tension and risk visualized",
    ),
    StorySegment(
        id=6, text="铁律三：动态调整，赢加注输减注", beat_type="climax", emotion_level=4,
        characters=["Gambler"], visual_density=7, completion_level="L2",
        completion_text="Dynamic adjustment visualization with growing and shrinking stacks",
        scene_description="A sequence showing a stack of money growing after a win (increasing the next bet proportionally) and shrinking after a loss (decreasing the next bet), arrows showing the dynamic adjustment, a balance scale metaphor",
    ),
    StorySegment(
        id=7, text="现实中嘅坑：胜率难估+Full Kelly太激", beat_type="falling", emotion_level=3,
        characters=["Gambler", "Trader"], visual_density=8, completion_level="L2",
        completion_text="Chart showing terrifying drawdown with stressed trader",
        scene_description="A stock chart showing a terrifying 50% drawdown plunge, a trader holding her head in stress in front of the screen, the chart line plunging dramatically, red numbers everywhere, atmosphere of panic and pressure",
    ),
    StorySegment(
        id=8, text="半凯利Half Kelly：专业选手嘅选择，f除以2", beat_type="resolution", emotion_level=3,
        characters=["Trader"], visual_density=7, completion_level="L2",
        completion_text="Calm professional trader with smoother chart, half kelly comparison",
        scene_description="A calm confident professional trader sitting at her desk with a smoother, less volatile equity curve on screen, the formula f/2 visible, a balanced scale beside her, serene professional atmosphere, warm lighting",
    ),
]

analysis = StoryAnalysis(
    title="凯利公式",
    author="Anonymous",
    classification="reflective",
    segments=segments,
    characters=characters,
    emotion_curve=[2, 2, 3, 3, 4, 4, 3, 3],
    panel_plan=[
        {"id": 1, "segments": [1], "type": "image", "reason": "Opening hook, establish dual world of investing and gambling"},
        {"id": 2, "segments": [2], "type": "text", "reason": "Formula breakdown, text-only for clarity"},
        {"id": 3, "segments": [3], "type": "image", "reason": "Coin flip example, high visual density"},
        {"id": 4, "segments": [4, 5], "type": "text", "reason": "Iron rules 1 and 2, text panels for readability"},
        {"id": 5, "segments": [6], "type": "image", "reason": "Dynamic adjustment, visual concept"},
        {"id": 6, "segments": [7], "type": "image", "reason": "Pitfalls, dramatic drawdown scene"},
        {"id": 7, "segments": [8], "type": "image", "reason": "Half Kelly resolution, calm professional"},
    ],
    ending_text="留得青山在，哪怕没柴烧。控制好每次落注嘅比例，先系长胜之道。",
)

# === Phase 1: Manual storyboard ===
panels = [
    # P1: Opening — dual world of investing + gambling
    PanelSpec(
        id=1, panel_type="image", size="splash", width_pct=100, height_px=300,
        shape="rect", emotion_level=2, visual_density=6,
        camera="wide cinematic shot, split composition",
        characters=["Gambler"],
        scene_prompt="Scene: A dramatic split composition — on the left side a stock market trading screen with green and red candlestick charts glowing, on the right side a casino roulette table with chips, in the center a golden glowing mathematical formula f=(bp-q)/b floating in the air connecting both worlds. Professional serious atmosphere. Cinematic wide shot with dramatic lighting, golden warm tones on left, cool blue casino tones on right.",
        aspect_ratio="16:9",
        source_panel=None, crop_object_position="50% 50%",
        narration="凯利公式 — 投资同博彩界嘅神级工具。帮你计算每次应该落几多注，令资金长期增长最快，同时保证唔会爆仓。",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu=None,
        caption=None, is_wide=True, layout_group=1, flow_order=1,
    ),
    # P2: Formula breakdown — text panel
    PanelSpec(
        id=2, panel_type="text", size="medium", width_pct=100, height_px=160,
        shape="rect", emotion_level=2, visual_density=3,
        camera="text layout",
        characters=[],
        scene_prompt="",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration="公式：f = (bp - q) / b\n\nf = 落注比例（0.2 = 用 20% 本金）\nb = 赔率（1赔1 → b=1，1赔2 → b=2）\np = 胜率（60% → 0.6）\nq = 败率 = 1 - p",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu=None,
        caption="凯利公式嘅真面目", is_wide=True, layout_group=2, flow_order=2,
    ),
    # P3: Coin flip example
    PanelSpec(
        id=3, panel_type="image", size="large", width_pct=60, height_px=350,
        shape="rect", emotion_level=3, visual_density=8,
        camera="medium shot with floating calculation elements",
        characters=["Gambler"],
        scene_prompt="Scene: A man in a suit flipping a coin in the air, surrounded by semi-transparent floating calculation elements: p=0.6, b=1, q=0.4, and the formula f=(1x0.6-0.4)/1=0.2 displayed clearly, with the number 20% highlighted in gold. Educational semi-realistic illustration style. The man looks confident and analytical. Clean professional background. Warm focused lighting.",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration="举个栗子：抛硬币赢面 60%，赔率 1赔1",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu="💡",
        caption="代入公式：f = (1×0.6 - 0.4) / 1 = 0.2 → 每次 20%", is_wide=False, layout_group=3, flow_order=3,
    ),
    # P4: Iron rules 1 & 2 — text panel
    PanelSpec(
        id=4, panel_type="text", size="medium", width_pct=40, height_px=350,
        shape="rect", emotion_level=3, visual_density=5,
        camera="text layout",
        characters=[],
        scene_prompt="",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration="铁律一：f 系负数 → 唔好落注！\n铁律二：99% 赢面都唔好 All-in\n\n一次意外 = 即刻归零\n永远翻唔到身",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="bam", manpu="⚠️",
        caption="三大铁律（之一二）", is_wide=False, layout_group=3, flow_order=4,
    ),
    # P5: Iron rule 3 — dynamic adjustment
    PanelSpec(
        id=5, panel_type="image", size="large", width_pct=100, height_px=320,
        shape="rect", emotion_level=4, visual_density=7,
        camera="sequential composition showing growth and shrinkage",
        characters=["Gambler"],
        scene_prompt="Scene: A visual sequence showing dynamic position sizing — on the left a stack of money that grows taller after a win with an upward arrow and a larger next bet, on the right a stack that shrinks after a loss with a downward arrow and a smaller next bet. The concept of proportional adjustment visualized clearly. A golden balance scale in the center. Professional trading desk background. Clean educational semi-realistic illustration. Warm professional lighting.",
        aspect_ratio="16:9",
        source_panel=None, crop_object_position="50% 50%",
        narration="铁律三：动态调整。赢加注，输减注 — f 系比例，唔系固定金额。10,000 嘅 20% = 2,000；赢到 12,000，下次就 12,000 嘅 20% = 2,400。",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu="⚖️",
        caption="凯利公式嘅灵魂", is_wide=True, layout_group=4, flow_order=5,
    ),
    # P6: Pitfalls — terrifying drawdown
    PanelSpec(
        id=6, panel_type="image", size="large", width_pct=60, height_px=350,
        shape="tilt-l", emotion_level=3, visual_density=8,
        camera="dramatic shot with plunging chart behind stressed trader",
        characters=["Trader"],
        scene_prompt="Scene: A female trader at her desk holding her head in stress, behind her a massive stock chart showing a terrifying 50% drawdown plunge with the line plummeting sharply downward in red, numbers in red showing heavy losses, multiple screens displaying red downward arrows. Atmosphere of panic, pressure and despair. Dramatic tilted angle. Cold harsh red-tinted lighting with strong shadows.",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration="现实嘅坑：你点知准确胜率？高估自己 = 输到裤穿窿。Full Kelly 太激，中途可能跌 50%。",
        narration_pos="bottom-left",
        speech_bubbles=[], sfx=None, sfx_style="panic", manpu="😰",
        caption=None, is_wide=False, layout_group=5, flow_order=6,
    ),
    # P7: Half Kelly resolution — calm professional
    PanelSpec(
        id=7, panel_type="image", size="large", width_pct=40, height_px=350,
        shape="rect", emotion_level=3, visual_density=7,
        camera="medium shot, calm professional atmosphere",
        characters=["Trader"],
        scene_prompt="Scene: A calm confident professional female trader sitting peacefully at her desk, on her screen a smooth gently upward-sloping equity curve with minimal volatility, the formula f/2 displayed in soft gold, a balanced scale symbol beside her. Serene professional atmosphere, soft warm lighting, sense of control and wisdom. Semi-realistic illustration style.",
        aspect_ratio="1:1",
        source_panel=None, crop_object_position="50% 50%",
        narration=None, narration_pos="top-left",
        speech_bubbles=[{"text": "半凯利 = f ÷ 2\n稳阵好多", "type": "thought", "position": "right", "style": ""}],
        sfx=None, sfx_style="clash", manpu="✅",
        caption="实战高手嘅选择：Half Kelly", is_wide=False, layout_group=5, flow_order=7,
    ),
    # P8: Ending text
    PanelSpec(
        id=8, panel_type="text", size="splash", width_pct=100, height_px=180,
        shape="rect", emotion_level=3, visual_density=4,
        camera="text layout",
        characters=[],
        scene_prompt="",
        aspect_ratio="16:9",
        source_panel=None, crop_object_position="50% 50%",
        narration="凯利公式唔系教你点样去赢，而系教你点样喺赢嘅时候赚得最多，喺输嘅时候唔会死。\n\n留得青山在，哪怕没柴烧。控制好每次落注嘅比例，先系长胜之道。",
        narration_pos="top-left",
        speech_bubbles=[], sfx=None, sfx_style="clash", manpu=None,
        caption=None, is_wide=True, layout_group=6, flow_order=8,
    ),
]

storyboard = Storyboard(
    panels=panels,
    master_panel_ids=[1, 3, 5, 6, 7],
    crop_panel_ids=[],
    text_panel_ids=[2, 4, 8],
    total_credits=5,
    ending_text="留得青山在，哪怕没柴烧。控制好每次落注嘅比例，先系长胜之道。",
    title="凯利公式",
    author="Anonymous",
)

storyboard.print_report()

# === Phase 2: Generate images via KIE.AI Z-Image ===
output_dir = "/home/node/.openclaw/workspace/student-comic-project/output/kelly-comic"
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
html_path = os.path.join(output_dir, "comic-kelly.html")
render_comic_html(storyboard, panel_images, html_path)
print(f"HTML saved: {html_path}")
print(f"\nDone! Open: file://{html_path}")