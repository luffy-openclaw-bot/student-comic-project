"""
Phase 1: Storyboard design via LLM.

Takes the StoryAnalysis from Phase 0 and produces a detailed storyboard:
- Panel sizes (splash/large/medium/small) based on emotion + visual density
- Camera angles for each panel
- Scene prompts (SCENE_BLOCK) for image generation
- Overlay specs (narration, speech bubbles, SFX, manpu)
- Crop planning (master panels + crop panels)
- Reading flow (left-to-right)
"""
from dataclasses import dataclass, field
from typing import Any
import json

from comic.llm_client import llm_json
from comic.analyze.story_parser import StoryAnalysis
from comic.config import STYLE_LOCK


@dataclass
class PanelSpec:
    id: int
    panel_type: str  # "image" | "text" | "crop"
    size: str  # "splash" | "large" | "medium" | "small"
    width_pct: int  # percentage of page width
    height_px: int
    shape: str  # "rect" | "tilt-l" | "tilt-r"
    emotion_level: int
    visual_density: int
    # Image spec
    camera: str
    characters: list[str]
    scene_prompt: str  # SCENE_BLOCK for Flux API
    aspect_ratio: str  # for API: "1:1" | "16:9" etc.
    # Crop spec
    source_panel: int | None  # which panel to crop from (for crop type)
    crop_object_position: str  # CSS object-position value (fallback when no PIL crop)
    crop_zoom: int  # zoom percentage for crop (e.g. 180 = 1.8x zoom)
    crop_region: str | None  # PIL crop hint: "left" | "right" | "center" | "top-left" etc.
    # Overlay spec
    narration: str | None
    narration_pos: str  # "top-left" | "top-right" | "bottom-left" | "bottom-right"
    speech_bubbles: list[dict]  # [{text, type, position, style}]
    sfx: str | None
    sfx_style: str  # "bam" | "clash" | "panic"
    manpu: str | None  # emoji symbol
    manpu_pos: str  # "top-left" | "top-right" | "center" | "bottom-left" | "bottom-right"
    caption: str | None
    # Layout
    is_wide: bool  # spans full width
    layout_group: int  # group ID for panels in same row
    flow_order: int  # reading order


@dataclass
class Storyboard:
    panels: list[PanelSpec]
    master_panel_ids: list[int]  # panels that need image generation
    crop_panel_ids: list[int]  # panels that crop from masters
    text_panel_ids: list[int]  # panels with no image (text-only)
    total_credits: int  # = number of master panels
    ending_text: str
    title: str
    author: str

    def print_report(self):
        print(f"\n{'='*60}")
        print(f"分鏡設計報告")
        print(f"{'='*60}")
        print(f"總格數: {len(self.panels)}")
        print(f"主圖格: {len(self.master_panel_ids)} (消耗 {self.total_credits} credits)")
        print(f"裁切格: {len(self.crop_panel_ids)} (0 credits)")
        print(f"排版格: {len(self.text_panel_ids)} (0 credits)")
        print()
        for p in self.panels:
            tag = "🖼️" if p.panel_type == "image" else "✂️" if p.panel_type == "crop" else "📝"
            print(f"  {tag} P{p.id}: size={p.size}, emotion={p.emotion_level}, "
                  f"density={p.visual_density}, camera={p.camera[:30]}")
            if p.narration:
                print(f"       narration: {p.narration[:40]}...")
            if p.speech_bubbles:
                for b in p.speech_bubbles:
                    print(f"       bubble: {b.get('text', '')[:30]}...")
            if p.sfx:
                print(f"       SFX: {p.sfx}")
        print(f"{'='*60}\n")


SYSTEM_PROMPT = """You are a manga storyboard designer. You take a story analysis and produce a detailed panel-by-panel storyboard for a comic page.

Design rules:
1. Panel size = emotion × visual density: high emotion + high density = splash (largest); low density = text-only or small.
2. Reading direction: LEFT TO RIGHT (Western/children's book style, NOT Japanese right-to-left).
3. Camera angles must serve the story: close-up for emotions, wide for scenes, dynamic for action.
4. Crop panels reuse master panel images — zero credits. Only same-scene panels can share.
   - Use crop_zoom (120-250, default 180) to control how tight the crop is.
   - Use crop_region ("left", "right", "center", "top-left", "top-right", "bottom-left", "bottom-right", "top", "bottom") to specify WHICH part of the master to crop. Choose the region that best shows the relevant character/action.
5. Grid composition: when 2+ adjacent master panels share the same layout_group (same row), compose them into ONE wide image (16:9) and crop per-panel slices. This saves credits: N panels in a row = 1 credit instead of N.
   - Mark these panels with aspect_ratio "16:9" and add "grid_role": "left"/"right"/"center" to scene_prompt description.
   - For grid panels, describe the LEFT half / RIGHT half scene clearly so the image can be split.
6. Scene prompts must be in English, combining the analysis's scene_description with camera/action/emotion.
6. Narration: horizontal text, extracted from essay (keep student's original words).
7. Speech bubbles: type = "round" (normal) | "scream" (jagged, angry) | "thought" (dashed cloud) | "apology" (warm yellow).
8. SFX in Chinese (啪！/ 糟了！/ 爭吵！). Style: "bam" (big red), "clash" (medium), "panic" (medium tilted).
9. Manpu (manga symbols): 💢 anger, 💧 tears, ❗ shock, 😑 bored, ♥ love. Position manpu away from narration and speech bubbles — use manpu_pos field.
10. Low-density segments (≤2/14) use text-only panels (no image generation).
11. Pure discussion/感悟 uses imagery in the final panel, not standalone.
12. Master images should be composed for crop-friendliness: characters slightly larger, well-spaced.
13. Aspect ratio "1:1" for most; "16:9" for wide splash panels AND grid-composed row panels.
14. Panel count is flexible — let the story decide naturally.
15. Ending text page: black background, white vertical text (handled by template, just provide the text).
16. Maximize credit savings: prefer crop panels over new master images when the scene is shared. Prefer grid composition when 2+ panels are in the same row with different scenes.
"""


def design_storyboard(analysis: StoryAnalysis, max_panels: int = 0) -> Storyboard:
    """Run Phase 1: LLM designs the full storyboard from the story analysis."""

    # Build context from analysis
    segments_json = json.dumps([
        {
            "id": s.id, "text": s.text, "beat_type": s.beat_type,
            "emotion_level": s.emotion_level, "characters": s.characters,
            "visual_density": s.visual_density, "completion_level": s.completion_level,
            "scene_description": s.scene_description,
        }
        for s in analysis.segments
    ], ensure_ascii=False, indent=2)

    characters_json = json.dumps({
        name: {"char_block": c.char_block}
        for name, c in analysis.characters.items()
    }, ensure_ascii=False, indent=2)

    panel_plan_json = json.dumps(analysis.panel_plan, ensure_ascii=False, indent=2)

    max_panels_note = f"\nMaximum panels: {max_panels}. Adjust if needed." if max_panels > 0 else ""

    user_msg = f"""Design a detailed manga storyboard for this story analysis.

Title: {analysis.title}
Author: {analysis.author}
Classification: {analysis.classification}
Ending text: {analysis.ending_text}

Segments:
{segments_json}

Characters:
{characters_json}

Panel plan from analysis:
{panel_plan_json}
{max_panels_note}

Return JSON with this exact structure:
{{
  "panels": [
    {{
      "id": 1,
      "panel_type": "image|text|crop",
      "size": "splash|large|medium|small",
      "width_pct": 100,
      "height_px": 300,
      "shape": "rect|tilt-l|tilt-r",
      "emotion_level": 1-5,
      "visual_density": 0-14,
      "camera": "medium shot from side",
      "characters": ["Name1"],
      "scene_prompt": "Scene: [full English scene description]. [Characters] are [doing what]. [Emotion]. [Camera]. [Setting + lighting].",
      "aspect_ratio": "1:1",
      "source_panel": null,
      "crop_object_position": "50% 50%",
      "crop_zoom": 180,
      "crop_region": "center",
      "narration": "中文旁白 or null",
      "narration_pos": "top-left",
      "speech_bubbles": [{{"text": "中文對白", "type": "round|scream|thought|apology", "position": "left|right", "style": ""}}],
      "sfx": "中文音效 or null",
      "sfx_style": "bam|clash|panic",
      "manpu": "💢 or null",
      "manpu_pos": "top-right|top-left|center|bottom-left|bottom-right (avoid overlapping narration/bubbles)",
      "caption": "中文caption or null",
      "is_wide": false,
      "layout_group": 1,
      "flow_order": 1
    }}
  ],
  "master_panel_ids": [1, 3, 5],
  "ending_text": "感悟金句"
}}"""

    data = llm_json([
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_msg},
    ], temperature=0.4)

    # Parse into PanelSpec dataclasses
    panels = []
    for p in data["panels"]:
        panels.append(PanelSpec(
            id=p["id"],
            panel_type=p["panel_type"],
            size=p["size"],
            width_pct=p["width_pct"],
            height_px=p["height_px"],
            shape=p.get("shape", "rect"),
            emotion_level=p["emotion_level"],
            visual_density=p.get("visual_density", 0),
            camera=p.get("camera", "medium shot"),
            characters=p.get("characters", []),
            scene_prompt=p.get("scene_prompt", ""),
            aspect_ratio=p.get("aspect_ratio", "1:1"),
            source_panel=p.get("source_panel"),
            crop_object_position=p.get("crop_object_position", "50% 50%"),
            crop_zoom=p.get("crop_zoom", 180),
            crop_region=p.get("crop_region"),
            narration=p.get("narration"),
            narration_pos=p.get("narration_pos", "top-left"),
            speech_bubbles=p.get("speech_bubbles", []),
            sfx=p.get("sfx"),
            sfx_style=p.get("sfx_style", "clash"),
            manpu=p.get("manpu"),
            manpu_pos=p.get("manpu_pos", "top-right"),
            caption=p.get("caption"),
            is_wide=p.get("is_wide", False),
            layout_group=p.get("layout_group", 1),
            flow_order=p.get("flow_order", p["id"]),
        ))

    master_ids = data.get("master_panel_ids", [p.id for p in panels if p.panel_type == "image"])
    crop_ids = [p.id for p in panels if p.panel_type == "crop"]
    text_ids = [p.id for p in panels if p.panel_type == "text"]

    return Storyboard(
        panels=panels,
        master_panel_ids=master_ids,
        crop_panel_ids=crop_ids,
        text_panel_ids=text_ids,
        total_credits=len(master_ids),
        ending_text=data.get("ending_text", analysis.ending_text),
        title=analysis.title,
        author=analysis.author,
    )