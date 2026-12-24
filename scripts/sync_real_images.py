"""Convert studio assets & download verified real-world photography into optimized WebP (+ PNG fallback)."""
import io
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = ROOT / "app" / "static" / "img"
CAT_DIR = IMG_DIR / "categories"
PROD_DIR = IMG_DIR / "products"
ARTIFACT_DIR = Path(r"C:\Users\Admin\.gemini\antigravity\brain\5a07b7ea-68e1-4dfb-bd1d-fb834d513fd9")

# Local studio renders already generated in artifact directory
LOCAL_STUDIO_CATEGORIES = {
    "fashion": "fashion_1798105876043.jpg",
    "beauty-personal-care": "beauty_personal_care_1798106124405.jpg",
    "fitness-wellness": "fitness_wellness_1798105877713.jpg",
    "accessories": "accessories_1798105886366.jpg",
}

LOCAL_STUDIO_PRODUCTS = {
    "aether-anc-headphones": "aether_anc_headphones_1798106121678.jpg",
    "aerobook-14-pro": "aerobook_14_pro_1798105868928.jpg",
    "meridian-leather-backpack": "meridian_leather_backpack_1798105885944.jpg",
    "solstice-merino-overshirt": "solstice_merino_overshirt_1798105894199.jpg",
    "aero-runner-sneakers": "aero_runner_sneakers_1798105904338.jpg",
    "barista-espresso-station": "barista_espresso_station_1798106130804.jpg",
    "kuro-ceramic-diffuser": "kuro_ceramic_diffuser_1798105869287.jpg",
    "pulse-recovery-gun": "pulse_recovery_gun_1798105901863.jpg",
    "zenflow-cork-yoga-mat": "zenflow_cork_yoga_mat_1798105914280.jpg",
}

# Verified external Creative Commons / Unsplash stock photography URLs
REMOTE_CATEGORIES = {
    "electronics": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=1200&auto=format&fit=crop&q=85",
    "home-living": "https://live.staticflickr.com/4656/39953731391_ca612a812a_b.jpg",
}

REMOTE_PRODUCTS = {
    "lumina-smartwatch-pro": (
        "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=900&auto=format&fit=crop&q=85",
        None,
    ),
    "keycraft-mech-keyboard": (
        "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=900&auto=format&fit=crop&q=85",
        None,
    ),
    "nexaphone-15-pro": (
        "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=900&auto=format&fit=crop&q=85",
        None,
    ),
    "sonic-pocket-earbuds": (
        "https://live.staticflickr.com/65535/51548822927_f0aca0647b_b.jpg",
        "https://live.staticflickr.com/65535/51550539635_f5c43483b6_b.jpg",
    ),
    "nomad-4k-webcam": (
        "https://upload.wikimedia.org/wikipedia/commons/7/79/Webcam_%28Logitech_c922%29.jpg",
        "https://upload.wikimedia.org/wikipedia/commons/a/af/Webcam_Logitech.JPG",
    ),
    "atelier-silk-trench": (
        "https://live.staticflickr.com/32/43167595_efb01b22c3_b.jpg",
        "https://live.staticflickr.com/5262/5784301086_1a519bd5b0_b.jpg",
    ),
    "halo-architectural-lamp": (
        "https://upload.wikimedia.org/wikipedia/commons/5/53/Anglepoise1227.jpg",
        "https://thumb.wikimedia.org/wikipedia/commons/thumb/4/4c/Anglepoise_90_close_up_springs.jpg/1280px-Anglepoise_90_close_up_springs.jpg",
    ),
    "cloudrest-ergo-chair": (
        "https://live.staticflickr.com/8606/16516855837_a9bd1affef_b.jpg",
        "https://live.staticflickr.com/8677/16723065572_05b1a7bcd9_b.jpg",
    ),
    "botanica-vitamin-c-serum": (
        "https://images.rawpixel.com/editor_1024/cHJpdmF0ZS9sci9pbWFnZXMvd2Vic2l0ZS8yMDIzLTA0L2JzMjMzLWltYWdlLmpwZw.jpg",
        "https://images.rawpixel.com/editor_1024/cHJpdmF0ZS9sci9pbWFnZXMvd2Vic2l0ZS8yMDIzLTA0L2JzMjM4LWltYWdlLmpwZw.jpg",
    ),
    "lumiere-ionic-styler": (
        "https://thumb.wikimedia.org/wikipedia/commons/thumb/1/11/Braun_hair_dryer.jpg/1280px-Braun_hair_dryer.jpg",
        "https://thumb.wikimedia.org/wikipedia/commons/thumb/e/ea/Hairdryer_20101109.jpg/1280px-Hairdryer_20101109.jpg",
    ),
    "atelier-polarized-shades": (
        "https://thumb.wikimedia.org/wikipedia/commons/thumb/8/89/Allef_Vinicius_2016-10-20_%28Unsplash%29_%28cropped%29.jpg/1280px-Allef_Vinicius_2016-10-20_%28Unsplash%29_%28cropped%29.jpg",
        None,
    ),
    "titan-insulated-flask": (
        "https://thumb.wikimedia.org/wikipedia/commons/thumb/f/fc/Thermos.JPG/1280px-Thermos.JPG",
        None,
    ),
}

ALT_OVERRIDES = {
    "aether-anc-headphones": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=900&auto=format&fit=crop&q=85",
    "aerobook-14-pro": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=900&auto=format&fit=crop&q=85",
}


def _fetch_bytes(url: str) -> bytes:
    raw = subprocess.check_output(
        ["curl.exe", "-fsSL", url, "-A", "NexaCart/1.0 (+https://nexacart.demo)", "-m", "25"]
    )
    if not raw or len(raw) < 1024:
        raise ValueError(f"Downloaded empty/tiny payload from {url}")
    return raw


def _save_dual(img: Image.Image, target_stem: Path, size: tuple[int, int]) -> None:
    prepared = ImageOps.exif_transpose(img).convert("RGB")
    fitted = ImageOps.fit(prepared, size, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
    fitted.save(target_stem.with_suffix(".webp"), "WEBP", quality=86, method=6)
    fitted.save(target_stem.with_suffix(".png"), "PNG", optimize=True)


def _make_detail_crop(img: Image.Image) -> Image.Image:
    prepared = ImageOps.exif_transpose(img).convert("RGB")
    w, h = prepared.size
    crop_box = (int(w * 0.16), int(h * 0.14), int(w * 0.84), int(h * 0.82))
    return prepared.crop(crop_box)


def main() -> int:
    CAT_DIR.mkdir(parents=True, exist_ok=True)
    PROD_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Hero banner WebP conversion
    hero_png = IMG_DIR / "hero-banner.png"
    if hero_png.exists():
        with Image.open(hero_png) as h_img:
            h_img.convert("RGB").save(IMG_DIR / "hero-banner.webp", "WEBP", quality=88, method=6)
        print("OK hero-banner.webp")

    # 2. Placeholder WebP + PNG
    ph = Image.new("RGB", (800, 800), "#F1F5F9")
    d = ImageDraw.Draw(ph)
    d.rounded_rectangle([140, 140, 660, 660], radius=32, fill="#FFFFFF", outline="#CBD5E1", width=4)
    d.ellipse([320, 290, 480, 450], outline="#94A3B8", width=6)
    d.line([(240, 560), (350, 430), (440, 500), (520, 400), (590, 560)], fill="#94A3B8", width=6)
    ph.save(PROD_DIR / "placeholder.webp", "WEBP", quality=84, method=6)
    ph.save(PROD_DIR / "placeholder.png", "PNG", optimize=True)

    # 3. Categories
    for slug, fname in LOCAL_STUDIO_CATEGORIES.items():
        src = ARTIFACT_DIR / fname
        if src.exists():
            with Image.open(src) as im:
                _save_dual(im, CAT_DIR / slug, (960, 600))
            print(f"OK category [studio]: {slug}")

    for slug, url in REMOTE_CATEGORIES.items():
        try:
            raw = _fetch_bytes(url)
            with Image.open(io.BytesIO(raw)) as im:
                _save_dual(im, CAT_DIR / slug, (960, 600))
            print(f"OK category [remote]: {slug}")
        except Exception as exc:
            print(f"WARN category {slug}: {exc}")

    # 4. Products (Studio renders + Remote photos)
    for slug, fname in LOCAL_STUDIO_PRODUCTS.items():
        src = ARTIFACT_DIR / fname
        if src.exists():
            with Image.open(src) as im:
                _save_dual(im, PROD_DIR / slug, (800, 800))
                if slug in ALT_OVERRIDES:
                    try:
                        alt_raw = _fetch_bytes(ALT_OVERRIDES[slug])
                        with Image.open(io.BytesIO(alt_raw)) as alt_im:
                            _save_dual(alt_im, PROD_DIR / f"{slug}-alt", (800, 800))
                    except Exception:
                        _save_dual(_make_detail_crop(im), PROD_DIR / f"{slug}-alt", (800, 800))
                else:
                    _save_dual(_make_detail_crop(im), PROD_DIR / f"{slug}-alt", (800, 800))
            print(f"OK product [studio]: {slug}")

    for slug, (primary_url, alt_url) in REMOTE_PRODUCTS.items():
        try:
            raw = _fetch_bytes(primary_url)
            with Image.open(io.BytesIO(raw)) as im:
                _save_dual(im, PROD_DIR / slug, (800, 800))
                if alt_url:
                    try:
                        alt_raw = _fetch_bytes(alt_url)
                        with Image.open(io.BytesIO(alt_raw)) as alt_im:
                            _save_dual(alt_im, PROD_DIR / f"{slug}-alt", (800, 800))
                    except Exception:
                        _save_dual(_make_detail_crop(im), PROD_DIR / f"{slug}-alt", (800, 800))
                else:
                    _save_dual(_make_detail_crop(im), PROD_DIR / f"{slug}-alt", (800, 800))
            print(f"OK product [remote]: {slug}")
        except Exception as exc:
            print(f"WARN product {slug}: {exc}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
