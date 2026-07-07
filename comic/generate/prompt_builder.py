"""
Prompt builder — combines STYLE_LOCK + CHARACTER_BLOCK + SCENE_BLOCK
for each panel that needs image generation.
"""
from comic.config import STYLE_LOCK
from comic.storyboard.panel_planner import PanelSpec
from comic.analyze.story_parser import StoryAnalysis


def build_panel_prompt(panel: PanelSpec, analysis: StoryAnalysis) -> str:
    """Build the full Flux API prompt for a master panel."""
    # Character block — only characters present in this panel
    char_parts = []
    for name in panel.characters:
        if name in analysis.characters:
            char_parts.append(analysis.characters[name].char_block)
    char_block = " ".join(char_parts)

    # Scene block from panel spec
    scene_block = panel.scene_prompt

    return f"{STYLE_LOCK}\n\n{char_block}\n\n{scene_block}"


def get_master_panels(storyboard) -> list[PanelSpec]:
    """Return only panels that need image generation (master panels)."""
    return [p for p in storyboard.panels if p.panel_type == "image"]