"""
Compact prompt builder for Z-Image — fits within 1000 character limit.

Z-Image has a 1000 char prompt limit. We use a compressed STYLE_LOCK
and condensed character/scene descriptions to fit.
"""
from comic.config import STYLE_LOCK
from comic.storyboard.panel_planner import PanelSpec
from comic.analyze.story_parser import StoryAnalysis


# Compressed style lock (shorter but retains key style anchors)
STYLE_LOCK_COMPACT = (
    "Children's manga illustration, Ghibli-inspired, clean cel-shading, "
    "warm pastel colors, large expressive eyes, round faces, soft lighting, "
    "no text, single illustration, digital painting, warm nostalgic tone."
)


def build_zimage_prompt(panel: PanelSpec, analysis: StoryAnalysis) -> str:
    """Build a compact prompt for Z-Image within 1000 chars."""
    # Character block — compressed (only present characters)
    char_parts = []
    for name in panel.characters:
        if name in analysis.characters:
            # Truncate char_block to essential parts
            full = analysis.characters[name].char_block
            # Keep first 120 chars (age, ethnicity, hair, face, clothing)
            char_parts.append(full[:120])
    char_block = " ".join(char_parts)

    # Scene block from panel
    scene_block = panel.scene_prompt

    # Combine and truncate if needed
    prompt = f"{STYLE_LOCK_COMPACT}\n{char_block}\n{scene_block}"

    if len(prompt) > 1000:
        # Priority: scene > char > style
        # Reduce style lock first
        style = STYLE_LOCK_COMPACT[:80]
        prompt = f"{style}\n{char_block}\n{scene_block}"
        
        if len(prompt) > 1000:
            # Reduce char block
            available = 1000 - len(scene_block) - len(style) - 4
            char_block = char_block[:available]
            prompt = f"{style}\n{char_block}\n{scene_block}"
            
        if len(prompt) > 1000:
            # Last resort: hard truncate
            prompt = prompt[:997] + "..."

    return prompt