"""
Grid image generator — saves credits by combining row panels into one image.

Strategies:
1. Grid composition: 2+ master panels in the same layout_group (row) →
   generate ONE 16:9 image → slice into per-panel sub-images.
   N panels = 1 credit instead of N.

2. Prompt dedup: if two master panels have identical prompts, reuse the
   same generated image (0 extra credits).

3. PIL-based crop: crop panels get actual pixel-level region extraction
   from the master image, producing smaller, higher-quality crops than
   CSS object-position zoom.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from PIL import Image

from comic.storyboard.panel_planner import PanelSpec, Storyboard


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class GenerationTask:
    """One image-generation API call."""
    prompt: str
    aspect_ratio: str
    panel_ids: list[int] = field(default_factory=list)
    # For grid tasks: how to slice the result image
    slice_positions: list[float] = field(default_factory=list)  # 0.0–1.0 boundaries
    task_type: str = "single"  # "single" | "grid" | "dedup_source"


@dataclass
class GenerationPlan:
    """Optimized plan for image generation."""
    tasks: list[GenerationTask] = field(default_factory=list)
    # panel_id → (task_index, slice_index) mapping
    panel_task_map: dict[int, tuple[int, int]] = field(default_factory=dict)
    # panel_id → panel_id (dedup: this panel reuses another's image)
    dedup_map: dict[int, int] = field(default_factory=dict)
    original_credits: int = 0  # without optimization
    optimized_credits: int = 0  # with optimization


# ---------------------------------------------------------------------------
# Plan builder
# ---------------------------------------------------------------------------

def build_generation_plan(
    storyboard: Storyboard,
    prompts: dict[int, str],  # panel_id → prompt string
) -> GenerationPlan:
    """
    Analyze master panels and build an optimized generation plan.

    Strategies applied:
    - Prompt dedup: identical prompts → 1 generation, shared result
    - Grid composition: same layout_group, non-wide, 2+ panels → 1 wide image
    """
    master_panels = [p for p in storyboard.panels if p.panel_type == "image"]
    original_count = len(master_panels)

    plan = GenerationPlan(original_credits=original_count)

    # --- Phase 1: Prompt dedup ---
    # Group panels by identical prompt
    prompt_to_panels: dict[str, list[int]] = {}
    for p in master_panels:
        prompt = prompts.get(p.id, "")
        if prompt:
            prompt_to_panels.setdefault(prompt, []).append(p.id)

    # Panels that are dedup targets (first panel in each prompt group)
    dedup_sources: dict[int, int] = {}  # panel_id → source_panel_id
    unique_panels: list[PanelSpec] = []

    for p in master_panels:
        prompt = prompts.get(p.id, "")
        group = prompt_to_panels.get(prompt, [])
        if group and group[0] != p.id:
            # This panel duplicates another — reuse its image
            dedup_sources[p.id] = group[0]
        else:
            unique_panels.append(p)

    plan.dedup_map = dedup_sources

    # --- Phase 2: Grid composition ---
    # Group unique panels by layout_group (same row), exclude wide panels
    groups: dict[int, list[PanelSpec]] = {}
    for p in unique_panels:
        if not p.is_wide and p.layout_group > 0:
            groups.setdefault(p.layout_group, []).append(p)

    used_panel_ids: set[int] = set()

    for group_id, panels in sorted(groups.items()):
        # Sort by flow_order to maintain reading direction
        panels.sort(key=lambda p: p.flow_order)

        # Only grid if 2+ panels and all have the same aspect ratio capability
        if len(panels) >= 2:
            # Build a grid task: one 16:9 image, sliced N ways
            n = len(panels)
            # Use the first panel's prompt as base, or merge prompts
            # Strategy: use the most detailed prompt (longest scene_prompt)
            best_prompt = max(
                (prompts.get(p.id, "") for p in panels),
                key=len,
            )
            # Add composition hint if not already present
            if n == 2:
                comp_hint = " Split composition: LEFT half shows one scene, RIGHT half shows another scene, divided at center."
            else:
                comp_hint = f" Split into {n} horizontal sections showing sequential moments."

            combined_prompt = best_prompt
            if "split" not in combined_prompt.lower() and "left half" not in combined_prompt.lower():
                combined_prompt = combined_prompt + comp_hint

            # Calculate slice positions (equal divisions)
            slice_positions = [i / n for i in range(1, n)]

            task = GenerationTask(
                prompt=combined_prompt,
                aspect_ratio="16:9",
                panel_ids=[p.id for p in panels],
                slice_positions=slice_positions,
                task_type="grid",
            )
            task_idx = len(plan.tasks)
            plan.tasks.append(task)

            for i, p in enumerate(panels):
                plan.panel_task_map[p.id] = (task_idx, i)
                used_panel_ids.add(p.id)

    # --- Phase 3: Remaining unique panels as single tasks ---
    for p in unique_panels:
        if p.id not in used_panel_ids:
            task = GenerationTask(
                prompt=prompts.get(p.id, ""),
                aspect_ratio=p.aspect_ratio,
                panel_ids=[p.id],
                task_type="single",
            )
            task_idx = len(plan.tasks)
            plan.tasks.append(task)
            plan.panel_task_map[p.id] = (task_idx, 0)

    plan.optimized_credits = len(plan.tasks)
    return plan


# ---------------------------------------------------------------------------
# Image slicing
# ---------------------------------------------------------------------------

def slice_grid_image(
    source_path: str,
    panel_ids: list[int],
    slice_positions: list[float],
    output_dir: str,
) -> dict[int, str]:
    """
    Slice a wide grid image into per-panel sub-images.

    Args:
        source_path: path to the generated wide image
        panel_ids: ordered list of panel IDs (left to right)
        slice_positions: fractional boundaries (e.g. [0.5] for 2 panels)
        output_dir: where to save sliced images

    Returns:
        dict mapping panel_id → sliced image filepath
    """
    img = Image.open(source_path)
    if img.mode != "RGB":
        img = img.convert("RGB")

    w, h = img.size
    n = len(panel_ids)

    # Compute slice boundaries
    boundaries = [0.0] + list(slice_positions) + [1.0]

    results = {}
    for i, pid in enumerate(panel_ids):
        left = int(w * boundaries[i])
        right = int(w * boundaries[i + 1])
        # Add 2px overlap to avoid visible seams at borders
        overlap = 2
        left = max(0, left - overlap if i > 0 else left)
        right = min(w, right + overlap if i < n - 1 else right)

        slice_img = img.crop((left, 0, right, h))
        out_path = os.path.join(output_dir, f"panel_{pid}.jpg")
        slice_img.save(out_path, "JPEG", quality=85)
        results[pid] = out_path

    return results


# ---------------------------------------------------------------------------
# PIL-based crop for crop panels
# ---------------------------------------------------------------------------

# Map crop_region names to fractional (left, upper, right, lower) crop boxes
REGION_MAP = {
    "center": (0.25, 0.0, 0.75, 1.0),
    "left": (0.0, 0.0, 0.5, 1.0),
    "right": (0.5, 0.0, 1.0, 1.0),
    "top": (0.0, 0.0, 1.0, 0.5),
    "bottom": (0.0, 0.5, 1.0, 1.0),
    "top-left": (0.0, 0.0, 0.5, 0.5),
    "top-right": (0.5, 0.0, 1.0, 0.5),
    "bottom-left": (0.0, 0.5, 0.5, 1.0),
    "bottom-right": (0.5, 0.5, 1.0, 1.0),
}


def crop_panel_image(
    source_path: str,
    output_path: str,
    region: str | None = "center",
    zoom_pct: int = 180,
    target_aspect: str = "1:1",
) -> str:
    """
    Crop a region from a master image with zoom, save as JPEG.

    Args:
        source_path: path to the master panel image
        output_path: where to save the cropped image
        region: which part of the source to crop (see REGION_MAP)
        zoom_pct: zoom level (100 = no zoom, 200 = 2x zoom into region)
        target_aspect: desired output aspect ratio ("1:1", "16:9", etc.)

    Returns:
        Path to the cropped image
    """
    img = Image.open(source_path)
    if img.mode != "RGB":
        img = img.convert("RGB")

    w, h = img.size

    # Get base region
    if region and region in REGION_MAP:
        rl, ru, rr, rb = REGION_MAP[region]
    else:
        # Fallback: center crop
        rl, ru, rr, rb = REGION_MAP["center"]

    # Apply zoom: higher zoom = smaller crop box within the region
    zoom_factor = zoom_pct / 100.0  # e.g. 1.8 for 180%

    # Region center
    rcx = (rl + rr) / 2
    rcy = (ru + rb) / 2

    # Region width/height
    rw = rr - rl
    rh = rb - ru

    # Zoomed region: shrink the crop box around the region center
    zw = rw / zoom_factor
    zh = rh / zoom_factor

    # Clamp to image bounds
    cl = max(0.0, rcx - zw / 2)
    cu = max(0.0, rcy - zh / 2)
    cr = min(1.0, rcx + zw / 2)
    cb = min(1.0, rcy + zh / 2)

    # Convert to pixels
    left = int(w * cl)
    upper = int(h * cu)
    right = int(w * cr)
    lower = int(h * cb)

    cropped = img.crop((left, upper, right, lower))

    # Resize to target aspect ratio if specified
    if target_aspect and ":" in target_aspect:
        aw, ah = target_aspect.split(":")
        target_w = int(aw)
        target_h = int(ah)
        # Fit crop into target aspect without distortion (cover)
        crop_w, crop_h = cropped.size
        crop_ratio = crop_w / crop_h
        target_ratio = target_w / target_h

        if crop_ratio > target_ratio:
            # Crop is wider — trim sides
            new_w = int(crop_h * target_ratio)
            x_off = (crop_w - new_w) // 2
            cropped = cropped.crop((x_off, 0, x_off + new_w, crop_h))
        else:
            # Crop is taller — trim top/bottom
            new_h = int(crop_w / target_ratio)
            y_off = (crop_h - new_h) // 2
            cropped = cropped.crop((0, y_off, crop_w, y_off + new_h))

    # Resize to reasonable output size (max 840px wide)
    max_out_width = 840
    if cropped.width > max_out_width:
        scale = max_out_width / cropped.width
        cropped = cropped.resize(
            (max_out_width, int(cropped.height * scale)),
            Image.Resampling.LANCZOS,
        )

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    cropped.save(output_path, "JPEG", quality=85)
    return output_path


# ---------------------------------------------------------------------------
# Plan summary
# ---------------------------------------------------------------------------

def print_plan_summary(plan: GenerationPlan):
    """Print a human-readable summary of the generation plan."""
    print(f"\n{'='*60}")
    print(f"Credit Optimization Plan")
    print(f"{'='*60}")
    print(f"Original master panels: {plan.original_credits}")
    print(f"Optimized generations:  {plan.optimized_credits}")
    saved = plan.original_credits - plan.optimized_credits
    if saved > 0:
        print(f"Credits saved:          {saved} ({saved/max(1,plan.original_credits)*100:.0f}%)")
    print()

    for i, task in enumerate(plan.tasks):
        if task.task_type == "grid":
            print(f"  Task {i+1} [GRID 16:9]: panels {task.panel_ids} "
                  f"→ {len(task.panel_ids)} slices from 1 image")
        elif task.task_type == "dedup_source":
            print(f"  Task {i+1} [DEDUP]: panel {task.panel_ids[0]} "
                  f"(reused by others)")
        else:
            print(f"  Task {i+1} [SINGLE {task.aspect_ratio}]: "
                  f"panel {task.panel_ids[0]}")

    if plan.dedup_map:
        print(f"\n  Dedup reuses:")
        for pid, src in plan.dedup_map.items():
            print(f"    P{pid} → reuses P{src}'s image")

    print(f"{'='*60}\n")