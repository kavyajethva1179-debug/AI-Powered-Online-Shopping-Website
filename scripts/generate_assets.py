"""Generate crisp studio-style product and category images locally using Pillow."""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = ROOT / "app" / "static" / "img"
PROD_DIR = IMG_DIR / "products"
CAT_DIR = IMG_DIR / "categories"

PRODUCTS = [
    ("aether-anc-headphones", "Audio", "#0F172A", "#1E293B", "#F59E0B", "headphones"),
    ("lumina-smartwatch-pro", "Wearables", "#111827", "#312E81", "#38BDF8", "watch"),
    ("keycraft-mech-keyboard", "Workspace", "#1E293B", "#334155", "#F97316", "keyboard"),
    ("sonic-pocket-earbuds", "Audio", "#090D16", "#1E1B4B", "#A855F7", "earbuds"),
    ("nomad-4k-webcam", "Creator", "#0F172A", "#064E3B", "#10B981", "camera"),
    ("meridian-leather-backpack", "Carry", "#271C19", "#4A3228", "#D97706", "bag"),
    ("solstice-merino-overshirt", "Apparel", "#1C2541", "#3A506B", "#E2E8F0", "apparel"),
    ("aero-runner-sneakers", "Footwear", "#18181B", "#3F3F46", "#EF4444", "shoe"),
    ("atelier-polarized-shades", "Eyewear", "#1F2937", "#4B5563", "#FBBF24", "glasses"),
    ("barista-espresso-station", "Kitchen", "#231F20", "#4A3525", "#F59E0B", "coffee"),
    ("halo-architectural-lamp", "Lighting", "#1E293B", "#475569", "#FDE047", "lamp"),
    ("cloudrest-ergo-chair", "Office", "#0F172A", "#1E3A5F", "#60A5FA", "chair"),
    ("kuro-ceramic-diffuser", "Home", "#27272A", "#52525B", "#34D399", "diffuser"),
    ("pulse-recovery-gun", "Recovery", "#111827", "#1F2937", "#22D3EE", "fitness"),
    ("zenflow-cork-yoga-mat", "Studio", "#2D241E", "#5C4738", "#FBBF24", "mat"),
    ("titan-insulated-flask", "Hydration", "#064E3B", "#0F766E", "#A7F3D0", "bottle"),
]

CATEGORIES = [
    ("electronics", "Electronics & Audio", "#0F172A", "#1E3A8A", "#38BDF8"),
    ("fashion", "Modern Apparel & Carry", "#271C19", "#5C3D2E", "#F59E0B"),
    ("home-living", "Home & Living", "#1E293B", "#334155", "#FDE047"),
    ("fitness-wellness", "Fitness & Wellness", "#064E3B", "#0F766E", "#34D399"),
    ("accessories", "Everyday Accessories", "#18181B", "#3F3F46", "#A855F7"),
]


def _hex(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _load_font(size: int):
    for name in ("segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            continue
    return ImageFont.load_default()


def _draw_gradient(size: tuple[int, int], c1: str, c2: str) -> Image.Image:
    w, h = size
    rgb1, rgb2 = _hex(c1), _hex(c2)
    img = Image.new("RGB", (w, h))
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        r = int(rgb1[0] * (1 - t) + rgb2[0] * t)
        g = int(rgb1[1] * (1 - t) + rgb2[1] * t)
        b = int(rgb1[2] * (1 - t) + rgb2[2] * t)
        draw.line([(0, y), (w, y)], fill=(r, g, b))
    return img


def _draw_silhouette(draw: ImageDraw.ImageDraw, kind: str, cx: int, cy: int, accent: tuple[int, int, int]):
    light = (248, 250, 252)
    mid = (203, 213, 225)
    dark = (30, 41, 59)

    if kind == "headphones":
        draw.arc([cx - 155, cy - 170, cx + 155, cy + 90], 180, 360, fill=light, width=26)
        draw.rounded_rectangle([cx - 180, cy - 40, cx - 105, cy + 125], radius=34, fill=dark, outline=accent, width=6)
        draw.rounded_rectangle([cx + 105, cy - 40, cx + 180, cy + 125], radius=34, fill=dark, outline=accent, width=6)
        draw.ellipse([cx - 155, cy + 10, cx - 125, cy + 75], fill=accent)
        draw.ellipse([cx + 125, cy + 10, cx + 155, cy + 75], fill=accent)
    elif kind == "watch":
        draw.rounded_rectangle([cx - 58, cy - 205, cx + 58, cy + 205], radius=24, fill=dark, outline=mid, width=4)
        draw.rounded_rectangle([cx - 110, cy - 120, cx + 110, cy + 120], radius=48, fill=(15, 23, 42), outline=accent, width=8)
        draw.arc([cx - 75, cy - 75, cx + 75, cy + 75], -60, 220, fill=accent, width=10)
        draw.line([cx, cy, cx, cy - 45], fill=light, width=6)
        draw.line([cx, cy, cx + 38, cy + 18], fill=accent, width=5)
    elif kind == "keyboard":
        draw.rounded_rectangle([cx - 220, cy - 95, cx + 220, cy + 95], radius=22, fill=dark, outline=light, width=5)
        for r in range(4):
            for c in range(10):
                if r == 3 and c in (4, 5):
                    continue
                x0 = cx - 195 + c * 39
                y0 = cy - 68 + r * 35
                w_key = 110 if (r == 3 and c == 3) else 32
                fill_k = accent if (r == 0 and c == 0) or (r == 2 and c == 9) else (226, 232, 240)
                draw.rounded_rectangle([x0, y0, x0 + w_key, y0 + 26], radius=6, fill=fill_k)
    elif kind == "earbuds":
        draw.rounded_rectangle([cx - 120, cy - 110, cx + 120, cy + 125], radius=56, fill=light, outline=accent, width=6)
        draw.line([cx - 115, cy - 10, cx + 115, cy - 10], fill=dark, width=5)
        draw.ellipse([cx - 12, cy + 18, cx + 12, cy + 42], fill=accent)
    elif kind == "camera":
        draw.rounded_rectangle([cx - 165, cy - 105, cx + 165, cy + 105], radius=28, fill=dark, outline=light, width=5)
        draw.ellipse([cx - 78, cy - 78, cx + 78, cy + 78], fill=(15, 23, 42), outline=accent, width=8)
        draw.ellipse([cx - 38, cy - 38, cx + 38, cy + 38], fill=accent)
    elif kind == "bag":
        draw.arc([cx - 65, cy - 195, cx + 65, cy - 100], 180, 360, fill=accent, width=14)
        draw.rounded_rectangle([cx - 140, cy - 140, cx + 140, cy + 160], radius=45, fill=dark, outline=light, width=6)
        draw.rounded_rectangle([cx - 100, cy + 10, cx + 100, cy + 125], radius=22, fill=(51, 65, 85), outline=accent, width=4)
    elif kind == "apparel":
        draw.polygon([
            (cx - 80, cy - 150), (cx - 190, cy - 60), (cx - 150, cy + 30),
            (cx - 105, cy - 10), (cx - 105, cy + 160), (cx + 105, cy + 160),
            (cx + 105, cy - 10), (cx + 150, cy + 30), (cx + 190, cy - 60),
            (cx + 80, cy - 150), (cx + 35, cy - 120), (cx - 35, cy - 120)
        ], fill=dark, outline=light, width=6)
        draw.line([cx, cy - 120, cx, cy + 160], fill=accent, width=5)
    elif kind == "shoe":
        draw.rounded_rectangle([cx - 190, cy + 30, cx + 195, cy + 105], radius=32, fill=light, outline=accent, width=5)
        draw.polygon([
            (cx - 165, cy + 30), (cx - 125, cy - 95), (cx - 35, cy - 95),
            (cx + 45, cy - 20), (cx + 180, cy + 5), (cx + 175, cy + 30)
        ], fill=dark, outline=light, width=5)
    elif kind == "glasses":
        draw.rounded_rectangle([cx - 190, cy - 55, cx - 20, cy + 55], radius=28, fill=dark, outline=accent, width=8)
        draw.rounded_rectangle([cx + 20, cy - 55, cx + 190, cy + 55], radius=28, fill=dark, outline=accent, width=8)
        draw.line([cx - 20, cy - 15, cx + 20, cy - 15], fill=light, width=10)
    elif kind == "coffee":
        draw.rounded_rectangle([cx - 145, cy - 165, cx + 145, cy + 165], radius=24, fill=dark, outline=light, width=6)
        draw.rectangle([cx - 100, cy - 20, cx + 100, cy + 120], fill=(15, 23, 42))
        draw.rounded_rectangle([cx - 50, cy + 25, cx + 50, cy + 110], radius=14, fill=light)
        draw.ellipse([cx - 35, cy - 125, cx + 35, cy - 55], fill=accent)
    elif kind == "lamp":
        draw.ellipse([cx - 95, cy + 125, cx + 95, cy + 165], fill=dark, outline=light, width=5)
        draw.line([cx - 20, cy + 135, cx - 80, cy - 20, cx + 55, cy - 145], fill=light, width=12)
        draw.ellipse([cx + 15, cy - 175, cx + 145, cy - 75], fill=accent)
    elif kind == "chair":
        draw.rounded_rectangle([cx - 95, cy - 175, cx + 95, cy + 25], radius=36, fill=dark, outline=light, width=6)
        draw.rounded_rectangle([cx - 115, cy + 25, cx + 115, cy + 70], radius=18, fill=accent)
        draw.line([cx, cy + 70, cx, cy + 155], fill=light, width=12)
        draw.line([cx - 95, cy + 165, cx + 95, cy + 165], fill=light, width=10)
    elif kind == "diffuser":
        draw.polygon([(cx - 55, cy - 135), (cx + 55, cy - 135), (cx + 115, cy + 145), (cx - 115, cy + 145)], fill=light, outline=accent, width=6)
        draw.arc([cx - 30, cy - 195, cx + 30, cy - 135], 90, 270, fill=accent, width=6)
    elif kind == "fitness":
        draw.rounded_rectangle([cx - 120, cy - 110, cx + 110, cy - 30], radius=24, fill=dark, outline=light, width=6)
        draw.rounded_rectangle([cx - 35, cy - 35, cx + 35, cy + 145], radius=18, fill=dark, outline=accent, width=6)
        draw.ellipse([cx + 95, cy - 105, cx + 155, cy - 35], fill=accent)
    elif kind == "mat":
        draw.rounded_rectangle([cx - 155, cy - 75, cx + 155, cy + 75], radius=55, fill=dark, outline=accent, width=7)
        draw.ellipse([cx + 55, cy - 75, cx + 155, cy + 75], fill=(51, 65, 85), outline=light, width=5)
        draw.ellipse([cx + 88, cy - 32, cx + 122, cy + 32], fill=accent)
    else:  # bottle
        draw.rounded_rectangle([cx - 45, cy - 185, cx + 45, cy - 135], radius=10, fill=accent)
        draw.rounded_rectangle([cx - 80, cy - 135, cx + 80, cy + 165], radius=36, fill=dark, outline=light, width=6)
        draw.line([cx - 70, cy + 10, cx + 70, cy + 10], fill=accent, width=8)


def generate_all_assets(force: bool = False) -> None:
    PROD_DIR.mkdir(parents=True, exist_ok=True)
    CAT_DIR.mkdir(parents=True, exist_ok=True)
    font_tag = _load_font(22)
    font_cat = _load_font(38)
    font_sub = _load_font(22)
    generated = 0

    for slug, tag, c1, c2, acc, shape in PRODUCTS:
        out_path = PROD_DIR / f"{slug}.png"
        alt_path = PROD_DIR / f"{slug}-alt.png"
        ac_rgb = _hex(acc)

        if force or not out_path.exists():
            base = _draw_gradient((800, 800), c1, c2).convert("RGBA")
            glow = Image.new("RGBA", (800, 800), (0, 0, 0, 0))
            gd = ImageDraw.Draw(glow)
            gd.ellipse([150, 140, 650, 640], fill=(ac_rgb[0], ac_rgb[1], ac_rgb[2], 55))
            glow = glow.filter(ImageFilter.GaussianBlur(70))
            base = Image.alpha_composite(base, glow)

            draw = ImageDraw.Draw(base)
            _draw_silhouette(draw, shape, 400, 390, ac_rgb)
            draw.rounded_rectangle([44, 44, 215, 88], radius=22, fill=(255, 255, 255, 28), outline=(255, 255, 255, 70), width=2)
            draw.text((66, 54), tag.upper(), fill=(248, 250, 252, 230), font=font_tag)
            base.convert("RGB").save(out_path, "PNG", optimize=True)
            generated += 1

        if force or not alt_path.exists():
            alt = _draw_gradient((800, 800), c2, c1).convert("RGBA")
            glow_alt = Image.new("RGBA", (800, 800), (0, 0, 0, 0))
            gad = ImageDraw.Draw(glow_alt)
            gad.ellipse([180, 180, 620, 620], fill=(ac_rgb[0], ac_rgb[1], ac_rgb[2], 40))
            glow_alt = glow_alt.filter(ImageFilter.GaussianBlur(60))
            alt = Image.alpha_composite(alt, glow_alt)
            ad = ImageDraw.Draw(alt)
            ad.ellipse([170, 170, 630, 630], outline=(ac_rgb[0], ac_rgb[1], ac_rgb[2], 110), width=4)
            _draw_silhouette(ad, shape, 400, 400, ac_rgb)
            alt.convert("RGB").save(alt_path, "PNG", optimize=True)
            generated += 1

    # Placeholder image
    ph_path = PROD_DIR / "placeholder.png"
    if force or not ph_path.exists():
        ph = _draw_gradient((800, 800), "#0F172A", "#334155")
        ph.save(ph_path, "PNG", optimize=True)
        generated += 1

    for slug, title, c1, c2, acc in CATEGORIES:
        out_path = CAT_DIR / f"{slug}.png"
        if force or not out_path.exists():
            base = _draw_gradient((900, 560), c1, c2).convert("RGBA")
            glow = Image.new("RGBA", (900, 560), (0, 0, 0, 0))
            gd = ImageDraw.Draw(glow)
            ac_rgb = _hex(acc)
            gd.ellipse([420, 40, 860, 480], fill=(ac_rgb[0], ac_rgb[1], ac_rgb[2], 70))
            glow = glow.filter(ImageFilter.GaussianBlur(65))
            base = Image.alpha_composite(base, glow)
            d = ImageDraw.Draw(base)
            d.text((54, 410), title, fill=(255, 255, 255, 245), font=font_cat)
            d.text((56, 468), "Curated Collection", fill=(ac_rgb[0], ac_rgb[1], ac_rgb[2], 240), font=font_sub)
            base.convert("RGB").save(out_path, "PNG", optimize=True)
            generated += 1

    # Fallback hero banner only if image-generator didn't produce one
    hero_path = IMG_DIR / "hero-banner.png"
    if not hero_path.exists():
        hero = _draw_gradient((1600, 900), "#090D16", "#1E293B").convert("RGBA")
        glow = Image.new("RGBA", (1600, 900), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse([800, 80, 1520, 800], fill=(245, 158, 11, 55))
        glow = glow.filter(ImageFilter.GaussianBlur(110))
        hero = Image.alpha_composite(hero, glow)
        hd = ImageDraw.Draw(hero)
        _draw_silhouette(hd, "headphones", 1180, 430, (245, 158, 11))
        hero.convert("RGB").save(hero_path, "PNG", optimize=True)
        generated += 1

    print(f"Assets ready in {IMG_DIR} (newly generated: {generated})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate product and category studio assets.")
    parser.add_argument("--force", action="store_true", help="Regenerate product/category images even if they exist.")
    args = parser.parse_args()
    generate_all_assets(force=args.force)
