"""Diagnostic health check for NexaCart environment, database, and static assets."""
import sys
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import text

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

load_dotenv(ROOT / ".env")

from app import create_app  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import Category, Product, ProductImage  # noqa: E402


def run_health_check() -> int:
    app = create_app()
    errors = 0

    with app.app_context():
        uri = app.config["SQLALCHEMY_DATABASE_URI"]
        backend = "SQLite (Local Fallback)" if uri.startswith("sqlite") else "MySQL"
        print(f"Database Backend : {backend}")

        try:
            db.session.execute(text("SELECT 1"))
            print("Database Ping    : OK")
        except Exception as exc:
            print(f"Database Ping    : FAILED ({exc})")
            return 1

        cat_count = Category.query.count()
        prod_count = Product.query.count()
        print(f"Catalog Counts   : {cat_count} categories, {prod_count} products")
        if cat_count == 0 or prod_count == 0:
            print("WARNING: Database has no seeded catalog. Run: python scripts/seed_db.py")
            errors += 1

        static_root = ROOT / "app"
        missing_images = []
        for img in ProductImage.query.all():
            rel = img.image_url.lstrip("/")
            if not (static_root / rel).exists():
                missing_images.append(img.image_url)

        hero_exists = (static_root / "static" / "img" / "hero-banner.webp").exists() or (static_root / "static" / "img" / "hero-banner.png").exists()
        print(f"Hero Banner      : {'OK' if hero_exists else 'MISSING'}")
        if not hero_exists:
            errors += 1

        if missing_images:
            print(f"Product Images   : {len(missing_images)} missing ({missing_images[:3]})")
            errors += 1
        else:
            print(f"Product Images   : All {ProductImage.query.count()} files present")

    print(f"Overall Status   : {'HEALTHY' if errors == 0 else f'{errors} ISSUE(S) FOUND'}")
    return 0 if errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(run_health_check())
