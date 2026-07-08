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

    # K-pop Lady 風：K-pop 偶像音樂錄影帶美學，時尚靚麗
    "kpop-lady": {
        "name": "K-pop Lady 風",
        "full": (
            "K-pop music video aesthetic illustration. "
            "Glamorous glossy digital painting with vibrant saturated colors and neon accents. "
            "Korean pop idol-inspired character design: flawless dewy skin, "
            "stylish trendy hairstyles, fashionable modern outfits, confident poses. "
            "Clean polished magazine-quality rendering with dramatic studio lighting. "
            "Sparkling glamorous atmosphere with glitter effects and soft bokeh backgrounds. "
            "Semi-realistic idealized proportions with K-beauty aesthetic. "
            "NO text, NO speech bubbles, NO comic panels, NO words in the image. "
            "Single standalone illustration only, not a grid. "
            "Digital painting with glossy finish, vibrant K-pop tone throughout."
        ),
        "compact": (
            "K-pop music video aesthetic, glamorous glossy digital painting, "
            "vibrant saturated colors, neon accents, Korean pop idol style, "
            "flawless dewy skin, trendy hairstyles, fashionable outfits, "
            "dramatic studio lighting, sparkling glitter atmosphere, soft bokeh, "
            "semi-realistic idealized proportions, K-beauty, "
            "no text, single illustration, vibrant K-pop tone."
        ),
    },

    # 科技有人無面風：有人物但唔展示面孔
    "tech-no-face": {
        "name": "科技有人無面風",
        "full": (
            "Futuristic technology illustration with human characters but NO faces visible. "
            "Humans shown from behind, as silhouettes, looking away, or with heads tilted down. "
            "Clean digital art with sleek modern aesthetic. "
            "Cool color palette with electric blue, cyan, and neon accents on dark backgrounds. "
            "Focus on technology: servers, dashboards, code screens, circuit boards, "
            "AI neural networks, data flow visualizations, automation pipelines, "
            "holographic interfaces, cloud infrastructure, mobile and desktop devices. "
            "Human figures wear modern tech clothing (headphones, smart watches, hoodies) "
            "but their faces are NEVER shown — only backs of heads, silhouettes, or hands typing. "
            "Isometric and 3D render style with glossy surfaces and glowing edges. "
            "Dramatic tech lighting with screen glow, LED accents, and ambient blue light. "
            "NO faces, NO facial features, NO eyes, NO noses, NO mouths visible on humans. "
            "NO text, NO speech bubbles, NO comic panels, NO words in the image. "
            "Single standalone illustration only, not a grid. "
            "Digital painting with smooth gradients, particle effects, and circuit patterns. "
            "High-tech futuristic atmosphere throughout."
        ),
        "compact": (
            "Futuristic tech illustration, humans present but NO faces visible, "
            "characters shown from behind or as silhouettes looking away, "
            "cool blue cyan neon palette on dark backgrounds, "
            "servers dashboards code screens circuit boards AI neural networks "
            "data flows automation pipelines holographic interfaces, "
            "modern tech clothing headphones smartwatches, hands typing, "
            "isometric 3D render glossy surfaces glowing edges, "
            "dramatic tech lighting screen glow LED accents, "
            "NO faces NO facial features NO eyes, "
            "no text no speech bubbles single illustration, "
            "high-tech futuristic atmosphere."
        ),
    },

    # 科技無人風：純科技場景、無人物
    "tech-no-human": {
        "name": "科技無人風",
        "full": (
            "Futuristic technology illustration with NO human characters. "
            "Clean digital art with sleek modern aesthetic. "
            "Cool color palette with electric blue, cyan, and neon accents on dark backgrounds. "
            "Focus on technology objects: servers, dashboards, code screens, circuit boards, "
            "AI neural networks, data flow visualizations, automation pipelines, "
            "holographic interfaces, cloud infrastructure, mobile and desktop devices. "
            "Isometric and 3D render style with glossy surfaces and glowing edges. "
            "Dramatic tech lighting with screen glow, LED accents, and ambient blue light. "
            "NO humans, NO people, NO faces, NO characters. "
            "NO text, NO speech bubbles, NO comic panels, NO words in the image. "
            "Single standalone illustration only, not a grid. "
            "Digital painting with smooth gradients, particle effects, and circuit patterns. "
            "High-tech futuristic atmosphere throughout."
        ),
        "compact": (
            "Futuristic tech illustration, NO humans, NO people, "
            "cool blue cyan neon palette on dark backgrounds, "
            "servers dashboards code screens circuit boards AI neural networks "
            "data flows automation pipelines holographic interfaces cloud infrastructure, "
            "isometric 3D render glossy surfaces glowing edges, "
            "dramatic tech lighting screen glow LED accents, "
            "no text no speech bubbles single illustration, "
            "high-tech futuristic atmosphere."
        ),
    },

    # Toy Story 風格：Pixar/Disney CGI 動畫風
    "toy-story": {
        "name": "Toy Story 動畫風",
        "full": (
            "Pixar/Disney CGI animated movie aesthetic illustration. "
            "Smooth 3D computer graphics with plastic-like surfaces and rounded forms. "
            "Vibrant cheerful color palette with warm golden lighting. "
            "Toy Story-inspired character design: expressive large eyes, "
            "rounded friendly faces, simplified cute proportions, "
            "bright colorful outfits with simple patterns. "
            "Soft ambient occlusion shadows with warm fill light. "
            "Glossy material highlights reminiscent of plastic toys. "
            "NO text, NO speech bubbles, NO comic panels, NO words in the image. "
            "Single standalone illustration only, not a grid. "
            "CGI 3D animated movie render, smooth surfaces, toy-like character feel, "
            "warm nostalgic Pixar tone throughout."
        ),
        "compact": (
            "Pixar/Disney CGI animated movie aesthetic, smooth 3D graphics, "
            "rounded plastic-like surfaces, vibrant cheerful colors, warm golden lighting, "
            "expressive large eyes, rounded friendly faces, glossy highlights, "
            "soft shadows, no text, single illustration, warm nostalgic Pixar tone."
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