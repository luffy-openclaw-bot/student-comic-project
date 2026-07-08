"""Configuration: API keys, style lock, settings."""
import os
from pathlib import Path

# === Paths ===
PROJECT_ROOT = Path(__file__).parent.parent
TEMPLATES_DIR = PROJECT_ROOT / "templates"
OUTPUT_DIR = PROJECT_ROOT.parent / "output"

# === API Keys ===
FLUXAPI_KEY = os.environ.get("FLUXAPI_KEY", "")
LLM_API_KEY = os.environ.get("LLM_API_KEY") or os.environ.get("OPENAI_API_KEY", "")
LLM_BASE_URL = os.environ.get("LLM_BASE_URL", "https://ollama.com/v1")
LLM_MODEL = os.environ.get("LLM_MODEL", "glm-5.1")

# === Flux API ===
FLUXAPI_BASE = "https://api.fluxapi.ai/api/v1"
FLUXAPI_MODEL = "flux-kontext-pro"

# === Image Provider ===
# "kie" = KIE.AI Z-Image ($0.004/img, 1000 char limit)
# "flux" = FluxAPI Kontext Pro (~$0.10/img, no limit)
IMAGE_PROVIDER = os.environ.get("IMAGE_PROVIDER", "kie")

# === Art Style ===
# Available: ghibli, toriyama, watercolor, manga-bw, chibi, realistic
ART_STYLE = os.environ.get("ART_STYLE", "ghibli")

# === Style Lock (DO NOT MODIFY — this ensures consistent art style) ===
# Now loaded from styles.py presets. This remains for backward compatibility.
STYLE_LOCK = (
    "Children's educational manga illustration. "
    "Clean line art with soft cel-shading. "
    "Warm gentle color palette with soft pastels and warm golden undertones. "
    "Ghibli-inspired children's book illustration aesthetic. "
    "Simplified friendly character proportions: large expressive eyes, "
    "round soft faces, small bodies. "
    "Soft diffused lighting with gentle shadows. "
    "Moderate background detail that sets the scene without overpowering "
    "characters. "
    "NO text, NO speech bubbles, NO comic panels, NO words in the image. "
    "Single standalone illustration only, not a grid. "
    "Digital painting with smooth gradients, no harsh edges. "
    "Warm nostalgic color grading throughout."
)


def check_requirements() -> list[str]:
    """Return list of missing requirements based on selected provider."""
    missing = []
    if not LLM_API_KEY:
        missing.append("LLM_API_KEY (or OPENAI_API_KEY)")
    provider = os.environ.get("IMAGE_PROVIDER", IMAGE_PROVIDER)
    if provider == "flux" and not FLUXAPI_KEY:
        missing.append("FLUXAPI_KEY")
    elif provider == "kie" and not os.environ.get("KIE_API_KEY", ""):
        missing.append("KIE_API_KEY")
    return missing