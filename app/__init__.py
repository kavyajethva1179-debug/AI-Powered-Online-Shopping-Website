import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path
from flask import Flask, render_template, request, session
from flask_login import current_user
from werkzeug.middleware.proxy_fix import ProxyFix

from app.config import Config, DevelopmentConfig, ProductionConfig, TestingConfig
from app.extensions import csrf, db, login_manager
from app.models import Category, SiteContent, User, Wishlist
from app.utils.commerce import calculate_cart_totals, get_or_create_cart, get_or_create_wishlist
from app.utils.decorators import get_current_admin


def create_app(config_name: str | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

    env_name = config_name or os.getenv("FLASK_ENV", "development").lower()
    if env_name == "testing":
        app.config.from_object(TestingConfig)
    elif env_name == "production":
        app.config.from_object(ProductionConfig)
    else:
        app.config.from_object(DevelopmentConfig)

    # Ensure instance and logs directories exist
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    log_dir = Path(app.root_path).parent / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    # Extensions
    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id: str):
        if not user_id:
            return None
        if user_id.startswith("user:"):
            uid = int(user_id.split(":", 1)[1])
            user = db.session.get(User, uid)
            if user and user.is_active:
                return user
        return None

    # Register Blueprints
    from app.blueprints.main import main_bp
    from app.blueprints.auth import auth_bp
    from app.blueprints.cart import cart_bp
    from app.blueprints.checkout import checkout_bp
    from app.blueprints.orders import orders_bp
    from app.blueprints.api import api_bp
    from app.blueprints.admin import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(checkout_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(admin_bp)

    # Security & Image Caching Headers
    @app.after_request
    def add_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        if request.path.startswith("/static/img/") or (
            hasattr(response, "mimetype") and str(response.mimetype).startswith("image/")
        ):
            response.headers.setdefault("Cache-Control", "public, max-age=2592000")
        return response

    # Global Context Processor
    @app.context_processor
    def inject_storefront_context():
        try:
            nav_categories = Category.query.filter_by(is_active=True).order_by(Category.sort_order.asc()).all()
            cart = get_or_create_cart(create=False)
            cart_summary = calculate_cart_totals(cart)
            wishlist = get_or_create_wishlist(create=False)
            wishlist_ids = [wi.product_id for wi in wishlist.items] if wishlist else []
            contents = {sc.content_key: sc for sc in SiteContent.query.all()}
        except Exception:
            nav_categories = []
            cart_summary = {"item_count": 0, "subtotal": 0.0, "total": 0.0}
            wishlist_ids = []
            contents = {}

        return {
            "app_name": app.config["APP_NAME"],
            "currency_symbol": app.config.get("CURRENCY_SYMBOL", "₹"),
            "currency_code": app.config.get("CURRENCY", "INR"),
            "payment_mode": app.config.get("PAYMENT_MODE", "test"),
            "nav_categories": nav_categories,
            "cart_count": cart_summary["item_count"],
            "wishlist_ids": wishlist_ids,
            "wishlist_count": len(wishlist_ids),
            "site_contents": contents,
            "whatsapp_number": app.config.get("WHATSAPP_NUMBER", "15550192834"),
            "google_maps_api_key": app.config.get("GOOGLE_MAPS_API_KEY", ""),
            "current_admin": get_current_admin(),
        }

    # Error Handlers
    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    # Logging
    if not app.testing and not app.debug:
        handler = RotatingFileHandler(log_dir / "nexacart.log", maxBytes=2_000_000, backupCount=5)
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s [%(name)s] %(message)s"))
        handler.setLevel(logging.INFO)
        app.logger.addHandler(handler)
        app.logger.setLevel(logging.INFO)

    return app
