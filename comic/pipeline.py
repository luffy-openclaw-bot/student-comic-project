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
    meta_base_url: Optional[str] = None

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
        meta_base_url: str | None = None,
    ):
        self.essay_text = essay_text
        self.author = author
        self.output_dir = Path(output_dir)
        self.max_panels = max_panels
        self.meta_base_url = meta_base_url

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

        # Phase 2: Image generation (credit-optimized)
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
            from comic.generate.grid_generator import (
                build_generation_plan, slice_grid_image, crop_panel_image,
                print_plan_summary, REGION_MAP,
            )
            print(f"\n🎨 Phase 2: KIE.AI Z-Image 生成 (credit optimization)...")

            master_panels = get_master_panels(storyboard)

            # Build prompts for all master panels
            prompts = {}
            for panel in master_panels:
                prompts[panel.id] = build_zimage_prompt(panel, analysis)

            # Build optimized generation plan
            plan = build_generation_plan(storyboard, prompts)
            print_plan_summary(plan)

            # Execute generation tasks
            for i, task in enumerate(plan.tasks):
                print(f"  [{i+1}/{len(plan.tasks)}] {task.task_type.upper()} "
                      f"panels={task.panel_ids} ({len(task.prompt)} chars)...")

                # Check for dedup: if this task's prompt is identical to a
                # previously generated task, skip generation
                dedup_task_idx = None
                for prev_idx, prev_task in enumerate(plan.tasks[:i]):
                    if prev_task.prompt == task.prompt:
                        dedup_task_idx = prev_idx
                        break

                if dedup_task_idx is not None:
                    # Reuse previous task's image
                    prev_task = plan.tasks[dedup_task_idx]
                    for pid in task.panel_ids:
                        if prev_task.panel_ids[0] in panel_images:
                            panel_images[pid] = panel_images[prev_task.panel_ids[0]]
                            print(f"  ♻️ P{pid} dedup from P{prev_task.panel_ids[0]}")
                    continue

                try:
                    image_url = generate_zimage(task.prompt, task.aspect_ratio)
                    raw_path = str(panels_dir / f"raw_task_{i}.jpg")
                    kie_download(image_url, raw_path)
                    credits_used += 1

                    if task.task_type == "grid":
                        # Slice the wide image into per-panel sub-images
                        sliced = slice_grid_image(
                            raw_path, task.panel_ids,
                            task.slice_positions, str(panels_dir),
                        )
                        panel_images.update(sliced)
                        print(f"  ✅ Grid: {len(sliced)} panels sliced from 1 image")
                        # Clean up raw image to save disk
                        try:
                            _os.remove(raw_path)
                        except OSError:
                            pass
                    else:
                        # Single panel
                        pid = task.panel_ids[0]
                        filepath = str(panels_dir / f"panel_{pid}.jpg")
                        _os.rename(raw_path, filepath)
                        panel_images[pid] = filepath
                        print(f"  ✅ P{pid} downloaded")

                except Exception as e:
                    print(f"  ❌ Generation failed: {e}")

                time.sleep(1)

            # Handle dedup: panels that reuse another panel's image
            for pid, src_pid in plan.dedup_map.items():
                if src_pid in panel_images and pid not in panel_images:
                    panel_images[pid] = panel_images[src_pid]
                    print(f"  ♻️ P{pid} reuses P{src_pid}'s image")

            # Generate PIL-based crops for crop panels
            crop_count = 0
            for panel in storyboard.panels:
                if panel.panel_type != "crop":
                    continue
                src = panel.source_panel
                if src not in panel_images:
                    continue
                src_path = panel_images[src]
                crop_path = str(panels_dir / f"panel_{panel.id}.jpg")
                region = panel.crop_region or "center"
                if region not in REGION_MAP:
                    region = "center"
                try:
                    crop_panel_image(
                        src_path, crop_path,
                        region=region,
                        zoom_pct=panel.crop_zoom,
                        target_aspect=panel.aspect_ratio,
                    )
                    panel_images[panel.id] = crop_path
                    crop_count += 1
                except Exception as e:
                    print(f"  ⚠️ Crop P{panel.id} failed: {e}, using CSS fallback")
                    panel_images[panel.id] = src_path  # fallback to CSS crop

            if crop_count > 0:
                print(f"  ✂️ {crop_count} crop panels generated via PIL")

        elif provider == "flux" and FLUXAPI_KEY:
            from comic.generate.flux_client import generate_image, download_image as flux_download
            from comic.generate.grid_generator import (
                build_generation_plan, slice_grid_image, crop_panel_image,
                print_plan_summary, REGION_MAP,
            )
            print(f"\n🎨 Phase 2: FluxAPI 生成 (credit optimization)...")

            master_panels = get_master_panels(storyboard)

            # Build prompts for all master panels
            prompts = {}
            for panel in master_panels:
                prompts[panel.id] = build_panel_prompt(panel, analysis)

            # Build optimized generation plan
            plan = build_generation_plan(storyboard, prompts)
            print_plan_summary(plan)

            # Execute generation tasks
            for i, task in enumerate(plan.tasks):
                print(f"  [{i+1}/{len(plan.tasks)}] {task.task_type.upper()} "
                      f"panels={task.panel_ids}...")

                try:
                    image_url = generate_image(task.prompt, task.aspect_ratio)
                    raw_path = str(panels_dir / f"raw_task_{i}.jpg")
                    flux_download(image_url, raw_path)
                    credits_used += 1

                    if task.task_type == "grid":
                        sliced = slice_grid_image(
                            raw_path, task.panel_ids,
                            task.slice_positions, str(panels_dir),
                        )
                        panel_images.update(sliced)
                        print(f"  ✅ Grid: {len(sliced)} panels from 1 image ({credits_used} credits)")
                        try:
                            _os.remove(raw_path)
                        except OSError:
                            pass
                    else:
                        pid = task.panel_ids[0]
                        filepath = str(panels_dir / f"panel_{pid}.jpg")
                        _os.rename(raw_path, filepath)
                        panel_images[pid] = filepath
                        print(f"  ✅ P{pid} ({credits_used} credits)")

                except Exception as e:
                    print(f"  ❌ Failed: {e}")

                time.sleep(1)

            # Handle dedup
            for pid, src_pid in plan.dedup_map.items():
                if src_pid in panel_images and pid not in panel_images:
                    panel_images[pid] = panel_images[src_pid]
                    print(f"  ♻️ P{pid} reuses P{src_pid}'s image")

            # Generate PIL-based crops
            crop_count = 0
            for panel in storyboard.panels:
                if panel.panel_type != "crop":
                    continue
                src = panel.source_panel
                if src not in panel_images:
                    continue
                src_path = panel_images[src]
                crop_path = str(panels_dir / f"panel_{panel.id}.jpg")
                region = panel.crop_region or "center"
                if region not in REGION_MAP:
                    region = "center"
                try:
                    crop_panel_image(
                        src_path, crop_path,
                        region=region,
                        zoom_pct=panel.crop_zoom,
                        target_aspect=panel.aspect_ratio,
                    )
                    panel_images[panel.id] = crop_path
                    crop_count += 1
                except Exception as e:
                    print(f"  ⚠️ Crop P{panel.id} failed: {e}, using CSS fallback")
                    panel_images[panel.id] = src_path

            if crop_count > 0:
                print(f"  ✂️ {crop_count} crop panels generated via PIL")
        else:
            print("\n⏭️ Phase 2: 跳過圖片生成（無 API key）")

        if credits_used > 0:
            print(f"\n✅ 圖片生成完成: {len(panel_images)} 張成功 ({credits_used} credits)")

        # Phase 3: HTML layout
        print("\n📐 Phase 3: 排版組裝中...")
        output_html = str(out_dir / "comic-storyboard.html")

        # For crop panels that didn't get a PIL crop (skip_generation or
        # crop failure), fall back to using the source panel image with
        # CSS object-position zoom
        for panel in storyboard.panels:
            if panel.panel_type == "crop" and panel.id not in panel_images:
                if panel.source_panel in panel_images:
                    panel_images[panel.id] = panel_images[panel.source_panel]

        try:
            render_comic_html(
                storyboard,
                panel_images,
                output_html,
                meta_base_url=self.meta_base_url,
            )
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
            meta_base_url=self.meta_base_url,
            summary=f"Comic generated: {len(panel_images)} images",
        )