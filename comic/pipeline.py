"""
Comic pipeline — orchestrates Phase 0→4 for the full comic generation flow.

Phase 0: Story analysis (LLM) → StoryAnalysis
Phase 1: Storyboard design (LLM) → Storyboard
Phase 2: Image generation (Flux API) → downloaded images
Phase 3: HTML layout (Jinja2) → final HTML file
Phase 4: Audit (optional, future)
"""
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from comic.analyze.story_parser import analyze_story, StoryAnalysis
from comic.storyboard.panel_planner import design_storyboard, Storyboard
from comic.generate.prompt_builder import build_panel_prompt, get_master_panels
from comic.generate.flux_client import generate_image, download_image
from comic.layout.template_engine import render_comic_html
from comic.config import FLUXAPI_KEY, OUTPUT_DIR


@dataclass
class PipelineResult:
    success: bool
    analysis: Optional[StoryAnalysis] = None
    storyboard: Optional[Storyboard] = None
    output_html: Optional[str] = None
    panel_images: dict = field(default_factory=dict)
    summary: str = ""
    credits_used: int = 0

    def print_report(self):
        if self.analysis:
            self.analysis.print_report()
        if self.storyboard:
            self.storyboard.print_report()
        if self.output_html:
            print(f"Output: {self.output_html}")
        if self.summary:
            print(f"Summary: {self.summary}")


class ComicPipeline:
    """Full comic generation pipeline: essay → analysis → storyboard → images → HTML."""

    def __init__(
        self,
        essay_text: str,
        author: str = "",
        output_dir: str = str(OUTPUT_DIR),
        max_panels: int = 0,
    ):
        self.essay_text = essay_text
        self.author = author
        self.output_dir = Path(output_dir)
        self.max_panels = max_panels

    def run_analyze_only(self) -> PipelineResult:
        """Run Phase 0 only — story analysis."""
        print("📝 Phase 0: 故事分析中...")
        analysis = analyze_story(self.essay_text, self.author)
        print(f"✅ 故事分析完成: {analysis.title} ({len(analysis.segments)} 段, {len(analysis.characters)} 角色)")
        return PipelineResult(success=True, analysis=analysis)

    def run_preview(self) -> PipelineResult:
        """Run Phase 0 + 1 only — no image generation (no credits)."""
        result = self.run_analyze_only()
        if not result.success:
            return result

        print("\n🎬 Phase 1: 分鏡設計中...")
        if result.analysis is None:
            return PipelineResult(success=False, summary="Analysis is None")
        storyboard = design_storyboard(result.analysis, self.max_panels)
        print(f"✅ 分鏡設計完成: {len(storyboard.panels)} 格 ({storyboard.total_credits} credits needed)")

        # Print prompts for master panels
        print("\n=== Master Panel Prompts ===")
        for panel in get_master_panels(storyboard):
            prompt = build_panel_prompt(panel, result.analysis)
            print(f"\n--- P{panel.id} ({panel.size}) ---")
            print(prompt[:300] + "..." if len(prompt) > 300 else prompt)

        return PipelineResult(
            success=True,
            analysis=result.analysis,
            storyboard=storyboard,
            summary=f"Preview complete. {storyboard.total_credits} credits needed for generation.",
        )

    def run(self, skip_generation: bool = False) -> PipelineResult:
        """Run the full pipeline: Phase 0 → 1 → 2 → 3."""
        # Phase 0: Analyze
        result = self.run_analyze_only()
        if not result.success or result.analysis is None:
            return result
        analysis = result.analysis

        # Phase 1: Storyboard
        print("\n🎬 Phase 1: 分鏡設計中...")
        storyboard = design_storyboard(analysis, self.max_panels)
        print(f"✅ 分鏡設計完成: {len(storyboard.panels)} 格 ({storyboard.total_credits} credits)")

        # Create output directory
        story_slug = "".join(c for c in storyboard.title if c.isalnum() or c in " _-").strip().replace(" ", "_")[:30]
        out_dir = self.output_dir / story_slug
        panels_dir = out_dir / "panels"
        panels_dir.mkdir(parents=True, exist_ok=True)

        # Phase 2: Image generation
        panel_images = {}  # panel_id → filepath
        credits_used = 0

        # Determine provider
        import os as _os
        provider = _os.environ.get("IMAGE_PROVIDER", "kie")

        if skip_generation:
            print("\n⏭️ Phase 2: 跳過圖片生成（--skip-generation）")
        elif provider == "kie":
            from comic.generate.kie_client import generate_zimage, download_image as kie_download
            from comic.generate.kie_prompt_builder import build_zimage_prompt
            print(f"\n🎨 Phase 2: KIE.AI Z-Image 生成 {storyboard.total_credits} 張圖片...")
            master_panels = get_master_panels(storyboard)

            for i, panel in enumerate(master_panels):
                prompt = build_zimage_prompt(panel, analysis)
                print(f"  [{i+1}/{len(master_panels)}] P{panel.id}: {panel.size} ({len(prompt)} chars)...")
                try:
                    image_url = generate_zimage(prompt, panel.aspect_ratio)
                    filepath = str(panels_dir / f"panel_{panel.id}.jpg")
                    kie_download(image_url, filepath)
                    panel_images[panel.id] = filepath
                    credits_used += 1
                    print(f"  ✅ 已下載")
                except Exception as e:
                    print(f"  ❌ 失敗: {e}")
                time.sleep(1)

        elif provider == "flux" and FLUXAPI_KEY:
            from comic.generate.flux_client import generate_image, download_image as flux_download
            print(f"\n🎨 Phase 2: FluxAPI 生成 {storyboard.total_credits} 張圖片...")
            master_panels = get_master_panels(storyboard)

            for i, panel in enumerate(master_panels):
                prompt = build_panel_prompt(panel, analysis)
                print(f"  [{i+1}/{len(master_panels)}] P{panel.id}: {panel.size}...")
                try:
                    image_url = generate_image(prompt, panel.aspect_ratio)
                    filepath = str(panels_dir / f"panel_{panel.id}.jpg")
                    flux_download(image_url, filepath)
                    panel_images[panel.id] = filepath
                    credits_used += 1
                    print(f"  ✅ 已下載 ({credits_used} credits)")
                except Exception as e:
                    print(f"  ❌ 失敗: {e}")
                time.sleep(1)
        else:
            print("\n⏭️ Phase 2: 跳過圖片生成（無 API key）")

        if credits_used > 0:
            print(f"\n✅ 圖片生成完成: {len(panel_images)} 張成功 ({credits_used} credits)")

        # Phase 3: HTML layout
        print("\n📐 Phase 3: 排版組裝中...")
        output_html = str(out_dir / "comic-storyboard.html")

        # For crop panels, map source panel images
        for panel in storyboard.panels:
            if panel.panel_type == "crop" and panel.source_panel in panel_images:
                panel_images[panel.id] = panel_images[panel.source_panel]

        try:
            render_comic_html(storyboard, panel_images, output_html)
            print(f"✅ 漫畫完成: {output_html}")
        except Exception as e:
            print(f"❌ 排版失敗: {e}")
            return PipelineResult(
                success=False,
                analysis=result.analysis,
                storyboard=storyboard,
                panel_images=panel_images,
                credits_used=credits_used,
                summary=f"Layout failed: {e}",
            )

        return PipelineResult(
            success=True,
            analysis=result.analysis,
            storyboard=storyboard,
            output_html=output_html,
            panel_images=panel_images,
            credits_used=credits_used,
            summary=f"Generated {len(panel_images)} images, {credits_used} credits used.",
        )