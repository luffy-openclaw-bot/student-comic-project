"""
Phase 0: Story analysis via LLM.

Analyzes a student essay and produces structured data for the comic pipeline:
- Story segments with beats and emotions
- Character list with appearance descriptions (CHARACTER_BLOCK)
- Visual density scores per segment (7 dimensions)
- Visual completion (L1/L2/L3)
- Story classification (action / dialogue / reflective)
- Emotion curve
- Panel plan (which segments become panels, merge, or text-only)
"""
from dataclasses import dataclass, field
from typing import Optional
import json

from comic.llm_client import llm_json


@dataclass
class StorySegment:
    id: int
    text: str
    beat_type: str  # setup / rising / climax / falling / resolution / epilogue
    emotion_level: int  # 1-5
    characters: list[str]
    visual_density: int  # 0-14
    completion_level: str  # L1 / L2 / L3
    completion_text: str  # the visual補完 description for image prompt
    scene_description: str  # extracted/completed scene description


@dataclass
class CharacterInfo:
    name: str
    char_block: str  # full English description for CHARACTER_BLOCK
    appearance_note: str  # Chinese note about source (e.g. "AI推斷")


@dataclass
class StoryAnalysis:
    title: str
    author: str
    classification: str  # action / dialogue / reflective
    segments: list[StorySegment]
    characters: dict[str, CharacterInfo]
    emotion_curve: list[int]  # per segment
    panel_plan: list[dict]  # which segments → panels, merges, text-only
    ending_text: str  # the lesson/感悟 text

    def print_report(self):
        print(f"\n{'='*60}")
        print(f"故事分析報告")
        print(f"{'='*60}")
        print(f"標題: {self.title}")
        print(f"作者: {self.author}")
        print(f"分類: {self.classification}")
        print(f"結尾感悟: {self.ending_text}")
        print(f"\n--- 角色 ---")
        for name, char in self.characters.items():
            print(f"  {name}: {char.char_block[:80]}...")
        print(f"\n--- 分段 ({len(self.segments)} 段) ---")
        for seg in self.segments:
            print(f"  S{seg.id}: beat={seg.beat_type}, emotion={seg.emotion_level}, "
                  f"density={seg.visual_density}/14, completion={seg.completion_level}")
        print(f"\n--- 分鏡規劃 ({len(self.panel_plan)} 格) ---")
        for i, p in enumerate(self.panel_plan):
            print(f"  P{i+1}: segments={p.get('segments')}, "
                  f"type={p.get('type')}, reason={p.get('reason', '')[:50]}")
        print(f"{'='*60}\n")


SYSTEM_PROMPT = """You are a manga storyboard analyst. You analyze student essays and produce structured JSON for a comic generation pipeline.

Your output must be valid JSON (no markdown fences, no explanation outside JSON).

Follow these rules strictly:
1. Extract all characters and write precise English appearance descriptions (age, ethnicity, hair, face, eyes, clothing, build, personality vibe). If the essay doesn't describe appearance, infer from name and context (Chinese names → Chinese appearance).
2. Score each segment's visual density on 7 dimensions (scene, character, action, expression, object, lighting, space), each 0-2, total 0-14.
3. For low-density segments, provide visual completion: L1 (faithful inference from text), L2 (reasonable addition from context), L3 (creative expansion). Include a completed scene description in English.
4. Classify the essay as: "action" (event-driven), "dialogue" (conversation-driven), or "reflective" (emotion/lesson-driven).
5. Plan panels: decide which segments become panels, which merge, and which become text-only (density ≤2). Pure discussion segments should use imagery in the final panel, not standalone.
6. Extract the ending lesson/感悟 text in the original language.
7. Panel count is flexible — let the story content decide naturally."""


def analyze_story(essay_text: str, author: str = "") -> StoryAnalysis:
    """Run full Phase 0 analysis via LLM."""
    user_msg = f"""Analyze this student essay and produce a comic storyboard plan.

Essay:
{essay_text}

Author: {author or 'Unknown'}

Return JSON with this exact structure:
{{
  "title": "story title",
  "author": "author name",
  "classification": "action|dialogue|reflective",
  "ending_text": "the lesson text in original language",
  "characters": {{
    "CharacterName": {{
      "char_block": "Full English description: X is a N-year-old Chinese girl/boy with [hair], [face], [eyes], wearing [clothing], [build]. [personality] appearance.",
      "appearance_note": "來源說明"
    }}
  }},
  "segments": [
    {{
      "id": 1,
      "text": "original text excerpt (first 50 chars)",
      "beat_type": "setup|rising|climax|falling|resolution|epilogue",
      "emotion_level": 1-5,
      "characters": ["Name1", "Name2"],
      "visual_density": 0-14,
      "density_breakdown": {{"scene": 0-2, "character": 0-2, "action": 0-2, "expression": 0-2, "object": 0-2, "lighting": 0-2, "space": 0-2}},
      "completion_level": "L1|L2|L3",
      "completion_text": "English visual補完 description for this segment",
      "scene_description": "Completed English scene description combining original clues + 補完"
    }}
  ],
  "emotion_curve": [1, 2, 5, 3, 2],
  "panel_plan": [
    {{
      "id": 1,
      "segments": [1],
      "type": "text|image|crop",
      "reason": "why this segment(s) becomes this panel",
      "emotion_level": 1-5,
      "is_master": true|false,
      "source_panel": null or panel_id for crop panels
    }}
  ]
}}"""

    data = llm_json([
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_msg},
    ], temperature=0.3)

    # Parse into dataclasses
    segments = []
    for s in data["segments"]:
        segments.append(StorySegment(
            id=s["id"],
            text=s["text"],
            beat_type=s["beat_type"],
            emotion_level=s["emotion_level"],
            characters=s.get("characters", []),
            visual_density=s["visual_density"],
            completion_level=s.get("completion_level", "L2"),
            completion_text=s.get("completion_text", ""),
            scene_description=s.get("scene_description", ""),
        ))

    characters = {}
    for name, info in data["characters"].items():
        characters[name] = CharacterInfo(
            name=name,
            char_block=info["char_block"],
            appearance_note=info.get("appearance_note", ""),
        )

    return StoryAnalysis(
        title=data["title"],
        author=data.get("author", author),
        classification=data["classification"],
        segments=segments,
        characters=characters,
        emotion_curve=data.get("emotion_curve", [s.emotion_level for s in segments]),
        panel_plan=data["panel_plan"],
        ending_text=data["ending_text"],
    )