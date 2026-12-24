from functools import wraps
from flask import flash, jsonify, redirect, request, session, url_for
from flask_login import current_user

from app.models import Admin


def get_current_admin():
    admin_id = session.get("admin_id")
    if not admin_id:
        return None
    admin = Admin.query.filter_by(id=admin_id, is_active=True).first()
    return admin


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        admin = get_current_admin()
        if not admin:
            if request.path.startswith("/api/") or request.is_json:
                return jsonify({"error": "Admin authentication required"}), 401
            flash("Please sign in with an administrator account.", "warning")
            return redirect(url_for("admin.login", next=request.full_path))
        return f(*args, **kwargs)
    return decorated


def admin_roles_required(*allowed_roles):
    """Restrict an admin route to specific RBAC roles (super_admin, manager, analyst, support)."""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            admin = get_current_admin()
            if not admin:
                if request.path.startswith("/api/") or request.is_json:
                    return jsonify({"error": "Admin authentication required"}), 401
                flash("Please sign in with an administrator account.", "warning")
                return redirect(url_for("admin.login", next=request.full_path))
            if allowed_roles and admin.role not in allowed_roles:
                flash(f"Insufficient permissions for role '{admin.role}'.", "danger")
                return redirect(url_for("admin.dashboard")), 403
            return f(*args, **kwargs)
        return decorated
    return decorator


def api_login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated:
            return jsonify({"error": "Authentication required", "login_url": url_for("auth.login")}), 401
        return f(*args, **kwargs)
    return decorated
