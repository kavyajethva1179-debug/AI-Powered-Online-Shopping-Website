import os
from datetime import timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _resolve_database_uri() -> str:
    """Resolve MySQL primary URI, with optional SQLite fallback for local preview."""
    use_sqlite = os.getenv("USE_SQLITE_FALLBACK", "0").strip().lower() in ("1", "true", "yes")
    explicit_url = os.getenv("DATABASE_URL", "").strip()

    if explicit_url and not use_sqlite:
        return explicit_url

    if use_sqlite:
        instance_dir = BASE_DIR / "instance"
        instance_dir.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{(instance_dir / 'nexacart_dev.db').as_posix()}"

    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "3306")
    user = os.getenv("DB_USER", "root")
    password = os.getenv("DB_PASSWORD", "password")
    name = os.getenv("DB_NAME", "nexacart_ecommerce")
    return f"mysql+pymysql://{user}:{password}@{host}:{port}/{name}?charset=utf8mb4"


class Config:
    APP_NAME = os.getenv("APP_NAME", "NexaCart")
    APP_URL = os.getenv("APP_URL", "http://127.0.0.1:5000")
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-insecure-change-me-in-production-7f9a3d")

    SQLALCHEMY_DATABASE_URI = _resolve_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 280,
    }

    # Security & Sessions
    WTF_CSRF_ENABLED = os.getenv("WTF_CSRF_ENABLED", "1") == "1"
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "0") == "1"
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_DURATION = timedelta(days=14)
    PERMANENT_SESSION_LIFETIME = timedelta(hours=12)
    # Static cache headers (30 days for immutable/versioned static assets in non-debug mode)
    SEND_FILE_MAX_AGE_DEFAULT = timedelta(days=30)
    MAX_CONTENT_LENGTH = 8 * 1024 * 1024  # 8MB uploads

    # Commerce pricing rules
    CURRENCY = os.getenv("CURRENCY", "INR")
    CURRENCY_SYMBOL = os.getenv("CURRENCY_SYMBOL", "₹")
    TAX_RATE = 0.08  # 8% GST/sales tax
    FREE_SHIPPING_THRESHOLD = 100.00
    FLAT_SHIPPING_RATE = 12.00

    # Payment Gateway (Razorpay Standard Checkout + Sandbox QA fallback)
    PAYMENT_MODE = os.getenv("PAYMENT_MODE", "test").strip().lower()
    RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID", "").strip()
    RAZORPAY_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET", "").strip()
    RAZORPAY_WEBHOOK_SECRET = os.getenv("RAZORPAY_WEBHOOK_SECRET", "").strip()

    # Mail
    MAIL_ENABLED = os.getenv("MAIL_ENABLED", "0") == "1"
    MAIL_SERVER = os.getenv("MAIL_SERVER", "smtp.gmail.com")
    MAIL_PORT = int(os.getenv("MAIL_PORT", "587"))
    MAIL_USE_TLS = os.getenv("MAIL_USE_TLS", "1") == "1"
    MAIL_USERNAME = os.getenv("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD", "")
    MAIL_DEFAULT_SENDER = os.getenv("MAIL_DEFAULT_SENDER", "NexaCart <no-reply@nexacart.com>")

    # AI, Images & Support
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    UNSPLASH_ACCESS_KEY = os.getenv("UNSPLASH_ACCESS_KEY", "").strip()
    PEXELS_API_KEY = os.getenv("PEXELS_API_KEY", "").strip()
    PIXABAY_API_KEY = os.getenv("PIXABAY_API_KEY", "").strip()
    WHATSAPP_NUMBER = os.getenv("WHATSAPP_NUMBER", "15550192834")
    GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "")


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "1") == "1"


class TestingConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_ENGINE_OPTIONS = {}
