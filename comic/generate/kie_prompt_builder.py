"""
Compact prompt builder for Z-Image — fits within 1000 character limit.

Uses the selected art style preset's compact version.
Truncates at sentence boundaries to avoid cutting character descriptions mid-sentence.
"""
import os
import re
from comic.config.styles import get_style
from comic.config import ART_STYLE
from comic.storyboard.panel_planner import PanelSpec
from comic.analyze.story_parser import StoryAnalysis


def _truncate_at_boundary(text: str, max_len: int) -> str:
    """Truncate text to max_len, preferring to cut at a sentence boundary.

    Looks for the last sentence-ending punctuation (. ! ?) or comma within
    the last 30% of the allowed length. If none found, falls back to the
    last space. If still none, hard truncates.
    """
    if len(text) <= max_len:
        return text
    # Look for sentence boundary in the last 30% of allowed length
    search_start = int(max_len * 0.7)
    search_zone = text[search_start:max_len]
    # Try sentence-ending punctuation first
    for pattern in [r'[.!?]\s', r'[.!?]', r',\s', r',', r'\s']:
        matches = list(re.finditer(pattern, search_zone))
        if matches:
            cut = search_start + matches[-1].end()
            return text[:cut].rstrip()
    # Hard fallback
    return text[:max_len].rstrip()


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
        # First compress style_lock at sentence boundary
        style_lock = _truncate_at_boundary(style_lock, 80)
        prompt = f"{style_lock}\n{char_block}\n{scene_block}"

        if len(prompt) > 1000:
            available = 1000 - len(scene_block) - len(style_lock) - 4
            if available > 0:
                char_block = _truncate_at_boundary(char_block, available)
            else:
                char_block = ""
            prompt = f"{style_lock}\n{char_block}\n{scene_block}"

        if len(prompt) > 1000:
            prompt = _truncate_at_boundary(prompt, 997) + "..."

    return prompt