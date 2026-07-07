"""
Art style presets — switchable style definitions for comic generation.

Each preset controls the visual look of generated images.
Set ART_STYLE env variable or pass --style to CLI to switch.
"""

# === Available Style Presets ===

STYLES = {
    # 預設風格：Ghibli 兒童插畫（溫暖、柔和）
    "ghibli": {
        "name": "Ghibli 兒童風",
        "full": (
            "Children's educational manga illustration. "
            "Clean line art with soft cel-shading. "
            "Warm gentle color palette with soft pastels and warm golden undertones. "
            "Ghibli-inspired children's book illustration aesthetic. "
            "Simplified friendly character proportions: large expressive eyes, "
            "round soft faces, small bodies. "
            "Soft diffused lighting with gentle shadows. "
            "NO text, NO speech bubbles, NO comic panels, NO words in the image. "
            "Single standalone illustration only, not a grid. "
            "Digital painting with smooth gradients, no harsh edges. "
            "Warm nostalgic color grading throughout."
        ),
        "compact": (
            "Children's educational manga illustration, Ghibli-inspired, clean cel-shading, "
            "warm pastel colors, large expressive eyes, round faces, soft lighting, "
            "no text, single illustration, digital painting, warm nostalgic tone."
"modern clothes style in Hong Kong"
        ),
    },

    # 鳥山明風：更動態、硬朗線條
    "toriyama": {
        "name": "鳥山明動漫風",
        "full": (
            "Shonen manga illustration in the style of Akira Toriyama. "
            "Bold clean line art with dynamic cel-shading. "
            "Vibrant color palette with strong contrasts. "
            "Dragon Ball-inspired character design: spiky dynamic hair, "
            "expressive angular faces, energetic poses. "
            "Dramatic lighting with strong shadows. "
            "NO text, NO speech bubbles, NO comic panels, NO words in the image. "
            "Single standalone illustration only, not a grid. "
            "Digital painting with bold outlines, high contrast. "
            "Energetic action-packed tone throughout."
        ),
        "compact": (
            "Shonen manga, Toriyama style, bold lines, dynamic cel-shading, "
            "vibrant colors, strong contrasts, spiky hair, angular faces, "
            "dramatic lighting, no text, single illustration, energetic tone."
        ),
    },

    # 水彩繪本風：更柔和、藝術感
    "watercolor": {
        "name": "水彩繪本風",
        "full": (
            "Children's picture book illustration with watercolor style. "
            "Soft flowing brushstrokes with gentle color bleeding. "
            "Pastel color palette with dreamy soft tones. "
            "Storybook-inspired character design: round soft features, "
            "gentle expressions, whimsical proportions. "
            "Soft natural lighting with warm highlights. "
            "NO text, NO speech bubbles, NO comic panels, NO words in the image. "
            "Single standalone illustration only, not a grid. "
            "Watercolor painting with paper texture, soft edges. "
            "Dreamy nostalgic storybook tone throughout."
        ),
        "compact": (
            "Children's picture book, watercolor style, soft brushstrokes, "
            "pastel colors, dreamy tones, round features, gentle expressions, "
            "soft lighting, no text, single illustration, storybook tone."
        ),
    },

    # 日系漫畫風：黑白/灰階傳統漫畫
    "manga-bw": {
        "name": "日式黑白漫畫",
        "full": (
            "Traditional Japanese manga illustration in black and white. "
            "Sharp ink line art with screentone shading. "
            "Monochrome palette with strong black ink contrasts. "
            "Classic manga character design: large expressive eyes, "
            "sharp features, dynamic hair, dramatic expressions. "
            "Dramatic lighting with heavy ink shadows. "
            "NO text, NO speech bubbles, NO comic panels, NO words in the image. "
            "Single standalone illustration only, not a grid. "
            "Ink drawing with screentone, high contrast black and white. "
            "Intense dramatic manga tone throughout."
        ),
        "compact": (
            "Japanese manga, black and white, sharp ink lines, screentone shading, "
            "monochrome, large eyes, dramatic expressions, heavy shadows, "
            "no text, single illustration, intense dramatic tone."
        ),
    },

    # 可愛 Q 版風：超大頭、小身體
    "chibi": {
        "name": "Q版可愛風",
        "full": (
            "Chibi super-deformed cute manga illustration. "
            "Very large heads with tiny bodies, exaggerated cute features. "
            "Bright cheerful pastel color palette. "
            "Chibi character design: huge sparkly eyes, tiny mouths, "
            "round chubby faces, stubby limbs. "
            "Bright even lighting with soft cute shadows. "
            "NO text, NO speech bubbles, NO comic panels, NO words in the image. "
            "Single standalone illustration only, not a grid. "
            "Digital painting with rounded shapes, bright colors. "
            "Adorable playful tone throughout."
        ),
        "compact": (
            "Chibi super-deformed cute manga, huge heads tiny bodies, "
            "sparkly eyes, round faces, bright pastel colors, "
            "cheerful lighting, no text, single illustration, adorable tone."
        ),
    },

    # 寫實插畫風：更真實的比例和光影
    "realistic": {
        "name": "寫實插畫風",
        "full": (
            "Semi-realistic children's book illustration. "
            "Detailed painting with realistic proportions. "
            "Rich natural color palette with subtle tones. "
            "Realistic character design: natural eye sizes, "
            "proportional faces, age-appropriate features. "
            "Natural lighting with realistic shadows and highlights. "
            "NO text, NO speech bubbles, NO comic panels, NO words in the image. "
            "Single standalone illustration only, not a grid. "
            "Digital painting with detailed textures, realistic lighting. "
            "Warm natural realistic tone throughout."
        ),
        "compact": (
            "Semi-realistic children's book illustration, detailed painting, "
            "realistic proportions, natural colors, proportional faces, "
            "natural lighting, no text, single illustration, realistic tone."
        ),
    },
}


def get_style(name: str = "ghibli") -> dict:
    """Get a style preset by name. Falls back to ghibli if unknown."""
    return STYLES.get(name, STYLES["ghibli"])


def list_styles() -> str:
    """Return a formatted list of available styles."""
    lines = []
    for key, style in STYLES.items():
        lines.append(f"  {key:12s} — {style['name']}")
    return "\n".join(lines)