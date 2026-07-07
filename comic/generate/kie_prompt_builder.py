"""
Compact prompt builder for Z-Image — fits within 1000 character limit.

Uses the selected art style preset's compact version.
"""
import os
from comic.config.styles import get_style
from comic.config import ART_STYLE
from comic.storyboard.panel_planner import PanelSpec
from comic.analyze.story_parser import StoryAnalysis


def build_zimage_prompt(panel: PanelSpec, analysis: StoryAnalysis) -> str:
    """Build a compact prompt for Z-Image within 1000 chars."""
    style_name = os.environ.get("ART_STYLE", ART_STYLE)
    style = get_style(style_name)
    style_lock = style["compact"]

    # Character block — compressed (only present characters)
    char_parts = []
    for name in panel.characters:
        if name in analysis.characters:
            full = analysis.characters[name].char_block
            # Keep first 120 chars (age, ethnicity, hair, face, clothing)
            char_parts.append(full[:120])
    char_block = " ".join(char_parts)

    # Scene block from panel
    scene_block = panel.scene_prompt

    # Combine and truncate if needed
    prompt = f"{style_lock}\n{char_block}\n{scene_block}"

    if len(prompt) > 1000:
        # Priority: scene > char > style
        style_lock = style_lock[:80]
        prompt = f"{style_lock}\n{char_block}\n{scene_block}"

        if len(prompt) > 1000:
            available = 1000 - len(scene_block) - len(style_lock) - 4
            char_block = char_block[:available]
            prompt = f"{style_lock}\n{char_block}\n{scene_block}"

        if len(prompt) > 1000:
            prompt = prompt[:997] + "..."

    return prompt