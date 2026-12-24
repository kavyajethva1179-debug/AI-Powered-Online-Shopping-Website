"""Image optimization, upload handling, and server-side Unsplash/Pexels/Pixabay search service."""
import io
import ipaddress
import json
import os
import re
import secrets
import urllib.parse
import urllib.request
from pathlib import Path
from PIL import Image, ImageOps
from flask import current_app

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".avif"}


def _slugify_filename(text: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "-", (text or "product").lower()).strip("-")
    return (cleaned[:48] or "product")


def _uploads_dir() -> Path:
    base = Path(current_app.root_path) / "static" / "img" / "uploads"
    base.mkdir(parents=True, exist_ok=True)
    return base


def _optimize_and_save_webp(raw_bytes: bytes, slug_hint: str, max_dim: int = 1000) -> str:
    """Validate image bytes, orient via EXIF, resize within max_dim, and save optimized WebP."""
    img = Image.open(io.BytesIO(raw_bytes))
    img = ImageOps.exif_transpose(img)
    if img.mode in ("RGBA", "LA", "P"):
        # Preserve transparency or composite cleanly for WebP
        img = img.convert("RGBA")
    else:
        img = img.convert("RGB")

    if max(img.size) > max_dim:
        img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

    filename = f"{_slugify_filename(slug_hint)}-{secrets.token_hex(4)}.webp"
    dest = _uploads_dir() / filename
    img.save(dest, "WEBP", quality=86, method=6)
    return f"/static/img/uploads/{filename}"


def save_uploaded_product_image(file_storage, slug_hint: str = "product") -> str:
    """Validate and save an uploaded FileStorage object as an optimized local WebP image."""
    if not file_storage or not getattr(file_storage, "filename", ""):
        raise ValueError("No image file provided.")

    ext = Path(file_storage.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported image format '{ext}'. Allowed: JPG, PNG, WebP, AVIF.")

    raw_bytes = file_storage.read()
    if not raw_bytes or len(raw_bytes) > 8 * 1024 * 1024:
        raise ValueError("Image file must be non-empty and under 8 MB.")

    try:
        return _optimize_and_save_webp(raw_bytes, slug_hint)
    except Exception as exc:
        raise ValueError(f"Uploaded file is not a valid image: {exc}") from exc


def _is_safe_public_url(url: str) -> bool:
    try:
        parsed = urllib.parse.urlparse(url)
        if parsed.scheme not in ("https", "http") or not parsed.netloc:
            return False
        host = parsed.hostname or ""
        if host in ("localhost", "127.0.0.1", "0.0.0.0", "::1"):
            return False
        try:
            ip = ipaddress.ip_address(host)
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
                return False
        except ValueError:
            pass
        return True
    except Exception:
        return False


def save_remote_image_to_webp(url: str, slug_hint: str = "stock") -> str:
    """Download a verified remote stock image URL and store locally as WebP."""
    if not _is_safe_public_url(url):
        raise ValueError("Invalid or disallowed image URL.")
    req = urllib.request.Request(url, headers={"User-Agent": "NexaCart-ImageOptimizer/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        raw_bytes = resp.read(9 * 1024 * 1024)
    if len(raw_bytes) > 8 * 1024 * 1024:
        raise ValueError("Remote image exceeds 8 MB limit.")
    return _optimize_and_save_webp(raw_bytes, slug_hint)


def delete_local_upload_if_unused(image_url: str, product_image_model) -> None:
    """Remove local upload file under /static/img/uploads/ if no DB rows still reference it."""
    if not image_url or not image_url.startswith("/static/img/uploads/"):
        return
    remaining = product_image_model.query.filter_by(image_url=image_url).count()
    if remaining == 0:
        fpath = Path(current_app.root_path) / image_url.lstrip("/")
        if fpath.exists() and fpath.is_file():
            try:
                fpath.unlink()
            except OSError:
                pass


def get_configured_image_providers() -> dict[str, bool]:
    return {
        "unsplash": bool((current_app.config.get("UNSPLASH_ACCESS_KEY") or "").strip()),
        "pexels": bool((current_app.config.get("PEXELS_API_KEY") or "").strip()),
        "pixabay": bool((current_app.config.get("PIXABAY_API_KEY") or "").strip()),
    }


def search_stock_images(query: str, provider: str = "auto", per_page: int = 8) -> dict:
    """
    Search legitimate product photography via Unsplash, Pexels, or Pixabay APIs (server-side keys only),
    falling back gracefully to curated local WebP photography when external API keys are not set.
    """
    clean_q = (query or "").strip()
    if not clean_q:
        return {"provider": "local", "results": [], "note": "Enter a search keyword."}

    unsplash_key = (current_app.config.get("UNSPLASH_ACCESS_KEY") or "").strip()
    pexels_key = (current_app.config.get("PEXELS_API_KEY") or "").strip()
    pixabay_key = (current_app.config.get("PIXABAY_API_KEY") or "").strip()

    chosen = provider.lower() if provider else "auto"
    if chosen == "auto":
        if unsplash_key:
            chosen = "unsplash"
        elif pexels_key:
            chosen = "pexels"
        elif pixabay_key:
            chosen = "pixabay"
        else:
            chosen = "local"

    try:
        if chosen == "unsplash" and unsplash_key:
            qs = urllib.parse.urlencode({"query": clean_q, "per_page": per_page, "orientation": "squarish"})
            req = urllib.request.Request(
                f"https://api.unsplash.com/search/photos?{qs}",
                headers={"Authorization": f"Client-ID {unsplash_key}", "Accept-Version": "v1"},
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            results = [
                {
                    "id": item["id"],
                    "thumb": item["urls"]["small"],
                    "url": item["urls"]["regular"],
                    "alt": item.get("alt_description") or clean_q,
                    "credit": f"Unsplash / {item['user']['name']}",
                    "source": "unsplash",
                }
                for item in data.get("results", [])
            ]
            return {"provider": "unsplash", "results": results}

        if chosen == "pexels" and pexels_key:
            qs = urllib.parse.urlencode({"query": clean_q, "per_page": per_page})
            req = urllib.request.Request(
                f"https://api.pexels.com/v1/search?{qs}",
                headers={"Authorization": pexels_key, "User-Agent": "NexaCart/1.0"},
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            results = [
                {
                    "id": str(item["id"]),
                    "thumb": item["src"]["medium"],
                    "url": item["src"]["large"],
                    "alt": item.get("alt") or clean_q,
                    "credit": f"Pexels / {item.get('photographer', 'Contributor')}",
                    "source": "pexels",
                }
                for item in data.get("photos", [])
            ]
            return {"provider": "pexels", "results": results}

        if chosen == "pixabay" and pixabay_key:
            qs = urllib.parse.urlencode({
                "key": pixabay_key, "q": clean_q, "image_type": "photo", "per_page": max(3, min(per_page, 20)), "safesearch": "true"
            })
            with urllib.request.urlopen(f"https://pixabay.com/api/?{qs}", timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            results = [
                {
                    "id": str(item["id"]),
                    "thumb": item["webformatURL"],
                    "url": item["largeImageURL"],
                    "alt": item.get("tags") or clean_q,
                    "credit": f"Pixabay / {item.get('user', 'Contributor')}",
                    "source": "pixabay",
                }
                for item in data.get("hits", [])
            ]
            return {"provider": "pixabay", "results": results}

        if chosen in ("openverse", "auto"):
            qs = urllib.parse.urlencode({"q": clean_q, "page_size": max(3, min(per_page, 12)), "mature": "false"})
            req = urllib.request.Request(
                f"https://api.openverse.org/v1/images/?{qs}",
                headers={"User-Agent": "NexaCart-ImageSearch/1.0"},
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            results = [
                {
                    "id": str(item.get("id")),
                    "thumb": item.get("thumbnail") or item.get("url"),
                    "url": item.get("url"),
                    "alt": item.get("title") or clean_q,
                    "credit": f"Openverse / {item.get('creator') or 'CC'} ({item.get('license', 'cc')})",
                    "source": "openverse",
                }
                for item in data.get("results", [])
                if item.get("url")
            ]
            if results:
                return {"provider": "openverse", "results": results}
    except Exception as exc:
        current_app.logger.warning(f"Stock image API ({chosen}) failed: {exc}")

    # Local curated library fallback (always available offline/dev without exposing API keys)
    prod_dir = Path(current_app.root_path) / "static" / "img" / "products"
    tokens = [t for t in re.findall(r"[a-z0-9]+", clean_q.lower()) if len(t) > 1]
    local_files = sorted(prod_dir.glob("*.webp")) or sorted(prod_dir.glob("*.png"))
    matches = []
    for f in local_files:
        if "placeholder" in f.name:
            continue
        score = sum(1 for t in tokens if t in f.name.lower())
        matches.append((score, f))
    matches.sort(key=lambda pair: (-pair[0], pair[1].name))
    top = [f for _, f in matches[:per_page]]
    return {
        "provider": "local-curated",
        "results": [
            {
                "id": f.stem,
                "thumb": f"/static/img/products/{f.name}",
                "url": f"/static/img/products/{f.name}",
                "alt": f.stem.replace("-", " ").title(),
                "credit": "NexaCart Curated Studio Library",
                "source": "local",
            }
            for f in top
        ],
        "note": "Showing local curated images (configure UNSPLASH_ACCESS_KEY / PEXELS_API_KEY / PIXABAY_API_KEY in .env for external API search).",
    }
