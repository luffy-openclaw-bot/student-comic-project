"""
Template engine — generates self-contained HTML manga page from a Storyboard.

Uses Jinja2 templates. All panel images are base64-embedded for portability.
Images are compressed and resized before embedding to minimize file size.
"""
import base64
import io
import os
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape

from comic.storyboard.panel_planner import Storyboard, PanelSpec

# === Image compression settings ===
MAX_WIDTH = 840          # max display width in pixels (manga page is 840px)
JPEG_QUALITY = 72        # quality 70-80 is good for web; 72 saves ~60% size vs raw
THUMBNAIL_WIDTH = 20     # tiny placeholder for blur-up effect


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


def _bubble_style(bubble: dict) -> str:
    """Get inline CSS for bubble position."""
    pos = bubble.get("position", "left")
    if pos == "left":
        return "bottom: 25px; left: 15px;"
    else:
        return "bottom: 25px; right: 15px;"


def _manpu_pos_to_css(pos: str, panel: PanelSpec) -> dict:
    """
    Convert manpu position name to CSS properties.
    
    Position names:
      top-left, top-right, center, bottom-left, bottom-right
    
    Includes collision avoidance: if the requested position would overlap
    with narration or speech bubbles, shift to the opposite corner.
    """
    # Map position names to CSS
    pos_map = {
        "top-left": {"top": "10px", "left": "10px"},
        "top-right": {"top": "10px", "right": "10px"},
        "center": {"top": "50%", "left": "50%", "transform": "translate(-50%, -50%)"},
        "bottom-left": {"bottom": "10px", "left": "10px"},
        "bottom-right": {"bottom": "10px", "right": "10px"},
    }
    
    requested = pos_map.get(pos, pos_map["top-right"])
    
    # Collision avoidance with narration
    narration_corners = set()
    if panel.narration:
        np = panel.narration_pos
        if np == "top-left":
            narration_corners.add("top-left")
        elif np == "top-right":
            narration_corners.add("top-right")
        elif np == "bottom-left":
            narration_corners.add("bottom-left")
        elif np == "bottom-right":
            narration_corners.add("bottom-right")
    
    # Collision avoidance with speech bubbles
    for b in panel.speech_bubbles:
        bpos = b.get("position", "left")
        if bpos == "left":
            narration_corners.add("bottom-left")
        else:
            narration_corners.add("bottom-right")
    
    # If requested position collides, find an alternative
    # Priority: requested → opposite corner → center
    if pos in narration_corners:
        # Try the opposite corner first
        opposites = {
            "top-left": "top-right",
            "top-right": "top-left",
            "bottom-left": "top-left",
            "bottom-right": "top-right",
            "center": "center",
        }
        alt = opposites.get(pos, "top-right")
        if alt not in narration_corners:
            requested = pos_map[alt]
        else:
            # All corners taken — use center (safe fallback)
            requested = pos_map["center"]
    
    return requested


def render_comic_html(
    storyboard: Storyboard,
    panel_images: dict[int, str],  # panel_id → filepath
    output_path: str,
    cta: dict | None = None,  # optional call-to-action block for promo comics
) -> str:
    """
    Render the full HTML manga page.

    Args:
        storyboard: Storyboard with all panel specs
        panel_images: dict mapping panel_id to image filepath (for master + crop panels)
        output_path: where to save the HTML file
        cta: optional dict with keys: title, url, codes (list of {label, value}), tagline

    Returns:
        Path to the generated HTML file
    """
    env = Environment(
        loader=FileSystemLoader(str(Path(__file__).parent.parent.parent / "templates")),
        autoescape=select_autoescape(["html"]),
    )

    # Prepare panel data for template
    # Base64 cache: filepath → (base64_str, thumb_str) to avoid re-encoding
    # the same image multiple times (dedup panels, CSS-fallback crops)
    _b64_cache: dict[str, tuple[str, str]] = {}

    def _get_cached_image(img_path: str) -> tuple[str, str]:
        """Get (image_src, thumb_src) from cache or encode fresh."""
        if img_path not in _b64_cache:
            _b64_cache[img_path] = (
                _img_to_base64(img_path),
                _make_thumbnail(img_path),
            )
        return _b64_cache[img_path]

    panels_data = []
    for panel in storyboard.panels:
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
            "narration_pos": _pos_to_css(panel.narration_pos),
            "sfx": panel.sfx,
            "sfx_style": panel.sfx_style,
            "manpu": panel.manpu,
            "manpu_pos_css": _manpu_pos_to_css(panel.manpu_pos, panel),
            "caption": panel.caption,
            "speech_bubbles": panel.speech_bubbles,
            "bubbles_data": [
                {
                    "text": b.get("text", ""),
                    "class": _bubble_class(b),
                    "style": _bubble_style(b),
                }
                for b in panel.speech_bubbles
            ],
            "image_src": None,
            "thumb_src": None,
            "crop_position": panel.crop_object_position if panel.panel_type == "crop" else None,
            "crop_zoom": panel.crop_zoom,
            "source_panel_id": panel.source_panel,
            # PIL crop flag: if the crop panel has its own unique image file
            # (not the source panel's file), it's a PIL crop — no CSS zoom needed
            "is_pil_crop": False,
        }

        # Get image source (compressed + with thumbnail placeholder)
        if panel.panel_type == "image" and panel.id in panel_images:
            img_path = panel_images[panel.id]
            pd["image_src"], pd["thumb_src"] = _get_cached_image(img_path)

        elif panel.panel_type == "crop" and panel.id in panel_images:
            img_path = panel_images[panel.id]
            source_path = panel_images.get(panel.source_panel, "") if panel.source_panel else ""

            # Check if this is a PIL crop (own file) or CSS fallback (same file as source)
            if img_path != source_path:
                # PIL crop — has its own pre-cropped image file
                pd["image_src"], pd["thumb_src"] = _get_cached_image(img_path)
                pd["is_pil_crop"] = True
                # No CSS zoom needed — image is already cropped
                pd["crop_position"] = None
            else:
                # CSS fallback — use source image with CSS object-position zoom
                pd["image_src"], pd["thumb_src"] = _get_cached_image(img_path)
                # Use per-panel crop_zoom instead of hardcoded 180%
                pd["crop_zoom"] = panel.crop_zoom

        panels_data.append(pd)

    template = env.get_template("base.html")
    html = template.render(
        title=storyboard.title,
        author=storyboard.author,
        ending_text=storyboard.ending_text,
        panels=panels_data,
        total_credits=storyboard.total_credits,
        cta=cta,
    )

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    return output_path