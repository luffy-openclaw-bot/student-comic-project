"""
Template engine — generates self-contained HTML manga page from a Storyboard.

Uses Jinja2 templates. All panel images are base64-embedded for portability.
Images are compressed and resized before embedding to minimize file size.
"""
import base64
import io
import os
from pathlib import Path
from typing import Optional, Dict, List, Tuple, Any
from jinja2 import Environment, FileSystemLoader, select_autoescape

from comic.storyboard.panel_planner import Storyboard, PanelSpec

# === Image compression settings ===
MAX_WIDTH = 840          # max display width in pixels (manga page is 840px)
JPEG_QUALITY = 72        # quality 70-80 is good for web; 72 saves ~60% size vs raw
THUMBNAIL_WIDTH = 20     # tiny placeholder for blur-up effect

# === OG image settings (WhatsApp/social link preview) ===
OG_IMAGE_WIDTH = 1200    # standard OG image width
OG_IMAGE_HEIGHT = 630    # standard OG image height
OG_IMAGE_MAX_KB = 300    # WhatsApp limit ~300KB; start with q=75 and reduce if needed
OG_IMAGE_QUALITY_START = 75


def _compress_image(filepath: str, max_width: int = MAX_WIDTH, quality: int = JPEG_QUALITY) -> bytes:
    """Compress and resize image. Returns JPEG bytes."""
    from PIL import Image as PILImage

    img = PILImage.open(filepath)

    # Convert RGBA to RGB (JPEG doesn't support alpha)
    if img.mode in ('RGBA', 'P'):
        img = img.convert('RGB')
    elif img.mode != 'RGB':
        img = img.convert('RGB')

    # Resize if wider than max_width (keep aspect ratio)
    if img.width > max_width:
        new_height = int(img.height * max_width / img.width)
        img = img.resize((max_width, new_height), PILImage.Resampling.LANCZOS)

    # Save as compressed JPEG
    buf = io.BytesIO()
    img.save(buf, format='JPEG', quality=quality, optimize=True)
    return buf.getvalue()


def _make_thumbnail(filepath: str, width: int = THUMBNAIL_WIDTH) -> str:
    """Create a tiny blurred placeholder for progressive loading. Returns base64."""
    from PIL import Image as PILImage, ImageFilter

    img = PILImage.open(filepath)
    if img.mode != 'RGB':
        img = img.convert('RGB')

    # Tiny resize
    h = max(1, int(img.height * width / img.width))
    thumb = img.resize((width, h), PILImage.Resampling.LANCZOS)
    # Blur it slightly for the blur-up effect
    thumb = thumb.filter(ImageFilter.GaussianBlur(2))

    buf = io.BytesIO()
    thumb.save(buf, format='JPEG', quality=40)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"data:image/jpeg;base64,{b64}"


def _img_to_base64(filepath: str) -> str:
    """Compress image and convert to base64 data URI."""
    compressed = _compress_image(filepath)
    b64 = base64.b64encode(compressed).decode()
    return f"data:image/jpeg;base64,{b64}"


def _pos_to_css(pos: str) -> dict:
    """Convert narration position name to CSS top/left values."""
    mapping = {
        "top-left": {"top": "15px", "left": "15px"},
        "top-right": {"top": "15px", "right": "15px"},
        "bottom-left": {"bottom": "10px", "left": "15px"},
        "bottom-right": {"bottom": "10px", "right": "15px"},
    }
    return mapping.get(pos, mapping["top-left"])


def _bubble_class(bubble: dict) -> str:
    """Get CSS class for bubble type."""
    classes = ["bubble"]
    btype = bubble.get("type", "round")
    style = bubble.get("style", "")
    if btype == "scream":
        classes.append("scream")
    elif btype == "thought":
        classes.append("thought")
    elif btype == "apology" or style == "apology":
        classes.append("apology")
    
    # Tail direction
    pos = bubble.get("position", "left")
    if pos == "left":
        classes.append("tail-bl")
    else:
        classes.append("tail-br")
    return " ".join(classes)


def _rects_overlap(a: Tuple[float, float, float, float], b: Tuple[float, float, float, float]) -> bool:
    """Check if two rects (l, t, r, b) overlap."""
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def _resolve_panel_overlaps(panel: PanelSpec) -> Dict[str, Any]:
    """
    Calculates non-overlapping CSS positions for all elements in a panel.
    
    Algorithm: Place elements in priority order (narration first, bubbles next, etc.).
    When placing an element, compute its bounding box. If it overlaps any
    already-placed element, shift it away (up, then flip sides).
    
    Priority order (placed first wins):
    1. Narration
    2. Speech Bubbles
    3. SFX
    4. Manpu
    5. Caption
    """
    pw = 840 * panel.width_pct / 100
    ph = panel.height_px
    
    # Track placed elements as (left, top, right, bottom) rects
    occupied: List[Tuple[float, float, float, float]] = []
    
    results: Dict[str, Any] = {
        "narration_css": {},
        "bubbles_css": [],
        "sfx_css": {"top": "10px", "left": "50%", "transform": "translateX(-50%)"},
        "manpu_css": {},
        "caption_css": {"bottom": "0px", "left": "0px"}
    }

    # --- 1. Narration ---
    if panel.narration:
        css = _pos_to_css(panel.narration_pos)
        w, h = pw * 0.55, 40
        if "left" in panel.narration_pos:
            l, r = 15, 15 + w
        else:
            r, l = pw - 15, pw - 15 - w
        if "top" in panel.narration_pos:
            t, b = 15, 15 + h
        else:
            b, t = ph - 10, ph - 10 - h
        occupied.append((l, t, r, b))
        results["narration_css"] = css

    # --- 2. Speech Bubbles ---
    for b in panel.speech_bubbles:
        pos = b.get("position", "left")
        w, h = pw * 0.4, 60
        if pos == "left":
            l, r = 15, 15 + w
        else:
            r, l = pw - 15, pw - 15 - w
        t = ph - h - 25  # Start at bottom
        
        # Shift up until no overlap
        while any(_rects_overlap((l, t, l+w, t+h), r2) for r2 in occupied):
            t -= 50
            if t < 0:
                t = 0
                break
        
        occupied.append((l, t, l+w, t+h))
        
        bubble_style = {
            "bottom": f"{ph - t - h}px",
            "left": f"{l}px" if pos == "left" else "auto",
            "right": f"{pw - (l+w)}px" if pos != "left" else "auto"
        }
        results["bubbles_css"].append(bubble_style)

    # --- 3. SFX ---
    if panel.sfx:
        w, h = 200, 50
        l, t = (pw - w) / 2, 10
        
        if any(_rects_overlap((l, t, l+w, t+h), r2) for r2 in occupied):
            t += 60  # Push down if overlaps
        
        occupied.append((l, t, l+w, t+h))
        results["sfx_css"] = {"top": f"{t}px", "left": "50%", "transform": "translateX(-50%)"}

    # --- 4. Manpu ---
    if panel.manpu:
        manpu_map = {
            "top-left": (10, 10), "top-right": (pw-30, 10),
            "center": (pw/2, ph/2), "bottom-left": (10, ph-30), "bottom-right": (pw-30, ph-30)
        }
        l, t = manpu_map.get(panel.manpu_pos, manpu_map["top-right"])
        w, h = 30, 30
        
        if any(_rects_overlap((l, t, l+w, t+h), r2) for r2 in occupied):
            # Flip sides to avoid overlap
            if "left" in panel.manpu_pos:
                l, t = manpu_map["top-right"]
            elif "right" in panel.manpu_pos:
                l, t = manpu_map["top-left"]
            else:
                l, t = manpu_map["top-right"]
        
        occupied.append((l, t, l+w, t+h))
        results["manpu_css"] = {"top": f"{t}px", "left": f"{l}px"}

    # --- 5. Caption ---
    if panel.caption:
        w, h = pw * 0.3, 20
        l, t = 0, ph - h
        
        if any(_rects_overlap((l, t, l+w, t+h), r2) for r2 in occupied):
            l = pw - w  # Move to right if overlaps
        
        results["caption_css"] = {"bottom": "0px", "left": f"{l}px", "right": "auto"}

    return results


def render_comic_html(
    storyboard: Storyboard,
    panel_images: dict[int, str],
    output_path: str,
    cta: dict | None = None,
    meta_url: str | None = None,
    meta_base_url: str | None = None,
) -> str:
    env = Environment(
        loader=FileSystemLoader(str(Path(__file__).parent.parent.parent / "templates")),
        autoescape=select_autoescape(["html"]),
    )

    _b64_cache: dict[str, tuple[str, str]] = {}

    def _get_cached_image(img_path: str) -> tuple[str, str]:
        if img_path not in _b64_cache:
            _b64_cache[img_path] = (
                _img_to_base64(img_path),
                _make_thumbnail(img_path),
            )
        return _b64_cache[img_path]

    panels_data = []
    for panel in storyboard.panels:
        overlaps = _resolve_panel_overlaps(panel)
        
        pd = {
            "id": panel.id,
            "type": panel.panel_type,
            "size": panel.size,
            "width_pct": panel.width_pct,
            "height_px": panel.height_px,
            "shape": panel.shape,
            "emotion": panel.emotion_level,
            "is_wide": panel.is_wide,
            "layout_group": panel.layout_group,
            "narration": panel.narration,
            "narration_pos": overlaps["narration_css"],
            "sfx": panel.sfx,
            "sfx_style": panel.sfx_style,
            "sfx_css": overlaps["sfx_css"],
            "manpu": panel.manpu,
            "manpu_pos_css": overlaps["manpu_css"],
            "caption": panel.caption,
            "caption_css": overlaps["caption_css"],
            "speech_bubbles": panel.speech_bubbles,
            "bubbles_data": [
                {
                    "text": b.get("text", ""),
                    "class": _bubble_class(b),
                    "style": s,
                }
                for b, s in zip(panel.speech_bubbles, overlaps["bubbles_css"])
            ],
            "image_src": None,
            "thumb_src": None,
            "crop_position": panel.crop_object_position if panel.panel_type == "crop" else None,
            "crop_zoom": panel.crop_zoom,
            "source_panel_id": panel.source_panel,
            "is_pil_crop": False,
        }

        if panel.panel_type == "image" and panel.id in panel_images:
            img_path = panel_images[panel.id]
            pd["image_src"], pd["thumb_src"] = _get_cached_image(img_path)

        elif panel.panel_type == "crop" and panel.id in panel_images:
            img_path = panel_images[panel.id]
            source_path = panel_images.get(panel.source_panel, "") if panel.source_panel else ""
            if img_path != source_path:
                pd["image_src"], pd["thumb_src"] = _get_cached_image(img_path)
                pd["is_pil_crop"] = True
                pd["crop_position"] = None
            else:
                pd["image_src"], pd["thumb_src"] = _get_cached_image(img_path)
                pd["crop_zoom"] = panel.crop_zoom

        panels_data.append(pd)

    # Build meta vars
    meta_description = (
        f"AI 漫畫《{storyboard.title}》by {storyboard.author}｜"
        + "｜".join(p.narration or "" for p in storyboard.panels[:3] if p.narration)
    )[:200]

    # Use first panel image as OG image if available
    first_img_path = next(
        (panel_images[p.id] for p in storyboard.panels if p.id in panel_images), None
    )

    # Canonical URL: prefer explicit meta_url, else construct from base_url
    resolved_url = meta_url or (
        (meta_base_url.rstrip("/") + "/" + Path(output_path).name)
        if meta_base_url else ""
    )

    # OG/Twitter image: generate a compressed thumbnail for social sharing
    og_image_url = None
    if first_img_path and meta_base_url:
        from PIL import Image as _PILImage

        try:
            img = _PILImage.open(first_img_path)
            img_og = img.resize((OG_IMAGE_WIDTH, OG_IMAGE_HEIGHT), _PILImage.Resampling.LANCZOS)
            og_filename = "og-image.jpg"
            og_path = str(Path(output_path).parent / og_filename)

            # Compress: start at quality 75, reduce until under 300KB
            quality = OG_IMAGE_QUALITY_START
            for q in range(quality, 30, -5):
                buf = io.BytesIO()
                img_og.save(buf, format="JPEG", quality=q, optimize=True)
                size_kb = buf.tell() / 1024
                if size_kb <= OG_IMAGE_MAX_KB:
                    with open(og_path, "wb") as f:
                        f.write(buf.getvalue())
                    break
            else:
                # Last resort: save whatever we got at quality 35
                buf = io.BytesIO()
                img_og.save(buf, format="JPEG", quality=35, optimize=True)
                with open(og_path, "wb") as f:
                    f.write(buf.getvalue())

            og_image_url = f"{meta_base_url.rstrip('/')}/{og_filename}"
            print(f"  OG image: {og_path} ({os.path.getsize(og_path)/1024:.0f} KB)")
        except Exception as e:
            print(f"  ⚠️ OG image generation failed: {e}")
            # Fallback: use original panel image URL
            img_filename = Path(first_img_path).name
            og_image_url = f"{meta_base_url.rstrip('/')}/panels/{img_filename}"
    elif first_img_path and not meta_base_url:
        og_image_url = None  # suppress file:// og:image
    else:
        og_image_url = None

    # JSON-LD Structured Data
    slug = "".join(c if c.isalnum() or c in " -_" else "_" for c in storyboard.title)[:40]
    json_ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": storyboard.title,
        "description": meta_description,
        "author": {"@type": "Person", "name": storyboard.author},
        "publisher": {
            "@type": "Organization",
            "name": "AI 漫畫創作",
            "url": "https://comic.apihubs.dev",
        },
        "datePublished": "2026-07-08",
        "image": og_image_url,
        "url": resolved_url,
        "keywords": "原子,科普,教育,AI漫畫,科學,小學",
    }
    import json as _json
    json_ld_str = _json.dumps(json_ld, ensure_ascii=False)

    template = env.get_template("base.html")
    html = template.render(
        title=storyboard.title,
        author=storyboard.author,
        ending_text=storyboard.ending_text,
        panels=panels_data,
        total_credits=storyboard.total_credits,
        cta=cta,
        meta_description=meta_description,
        meta_url=resolved_url,
        meta_image=og_image_url,
        json_ld=json_ld_str,
    )

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    return output_path
