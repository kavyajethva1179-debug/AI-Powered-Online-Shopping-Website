import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from email_validator import EmailNotValidError, validate_email

from app.extensions import db
from app.models import Address, PasswordResetToken, User
from app.utils.commerce import merge_guest_cart_and_wishlist
from app.utils.email_service import send_notification_email

auth_bp = Blueprint("auth", __name__)


def _validate_password_strength(pw: str) -> str | None:
    if len(pw) < 6:
        return "Password must be at least 6 characters long."
    return None


def _derive_name_from_email(email: str) -> str:
    local = email.split("@", 1)[0]
    parts = [p for p in local.replace(".", " ").replace("_", " ").replace("-", " ").split() if p]
    if not parts:
        return "NexaCart Shopper"
    return " ".join(p.capitalize() for p in parts)[:120]


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))

    if request.method == "POST":
        raw_email = (request.form.get("email") or "").strip()
        password = request.form.get("password") or ""
        remember = request.form.get("remember") == "on"

        try:
            email = validate_email(raw_email, check_deliverability=False).normalized.lower()
        except EmailNotValidError:
            flash("Please enter a valid email address.", "danger")
            return render_template("auth/login.html", email=raw_email)

        user = User.query.filter_by(email=email).first()
        is_new_account = False

        if user:
            if not user.check_password(password):
                flash("Invalid email or password.", "danger")
                return render_template("auth/login.html", email=email)
            if not user.is_active:
                flash("Your account has been suspended. Please contact support.", "danger")
                return render_template("auth/login.html", email=email)
        else:
            if len(password) < 4:
                flash("Password must be at least 4 characters long.", "danger")
                return render_template("auth/login.html", email=email)

            user = User(
                full_name=_derive_name_from_email(email),
                email=email[:190],
                role="customer",
                is_active=True,
                email_verified=False,
            )
            user.set_password(password)
            db.session.add(user)
            is_new_account = True

        user.last_login_at = datetime.now(timezone.utc).replace(tzinfo=None)
        db.session.commit()
        login_user(user, remember=remember)
        merge_guest_cart_and_wishlist(user)

        if is_new_account:
            send_notification_email(
                to_email=user.email,
                subject="Welcome to NexaCart!",
                body_text=f"Hello {user.full_name},\n\nYour NexaCart customer account is ready! Use code WELCOME10 at checkout for 10% off.",
                user_id=user.id,
                notification_type="welcome",
            )
            flash(f"Welcome to NexaCart, {user.full_name}! Your account has been created and signed in.", "success")
        else:
            flash(f"Welcome back, {user.full_name}!", "success")

        next_url = request.args.get("next") or request.form.get("next") or url_for("main.home")
        if not next_url.startswith("/"):
            next_url = url_for("main.home")
        return redirect(next_url)

    return render_template("auth/login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))

    if request.method == "POST":
        full_name = (request.form.get("full_name") or "").strip()
        raw_email = (request.form.get("email") or "").strip()
        phone = (request.form.get("phone") or "").strip()
        password = request.form.get("password") or ""
        confirm_password = request.form.get("confirm_password") or ""

        if len(full_name) < 2:
            flash("Please enter your full name.", "danger")
            return render_template("auth/register.html", full_name=full_name, email=raw_email, phone=phone)

        try:
            email = validate_email(raw_email, check_deliverability=False).normalized.lower()
        except EmailNotValidError:
            flash("Please enter a valid email address.", "danger")
            return render_template("auth/register.html", full_name=full_name, email=raw_email, phone=phone)

        if User.query.filter_by(email=email).first():
            flash("An account with this email already exists. Please sign in.", "warning")
            return redirect(url_for("auth.login"))

        pw_err = _validate_password_strength(password)
        if pw_err:
            flash(pw_err, "danger")
            return render_template("auth/register.html", full_name=full_name, email=email, phone=phone)

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template("auth/register.html", full_name=full_name, email=email, phone=phone)

        user = User(
            full_name=full_name[:120],
            email=email[:190],
            phone=phone[:30] if phone else None,
            role="customer",
            is_active=True,
            email_verified=False,
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        login_user(user)
        merge_guest_cart_and_wishlist(user)

        send_notification_email(
            to_email=user.email,
            subject="Welcome to NexaCart!",
            body_text=f"Hello {user.full_name},\n\nWelcome to NexaCart! Use code WELCOME10 at checkout for 10% off your first order.",
            user_id=user.id,
            notification_type="welcome",
        )
        flash("Account created successfully! Welcome to NexaCart.", "success")
        return redirect(url_for("main.home"))

    return render_template("auth/register.html")


@auth_bp.route("/logout", methods=["POST", "GET"])
@login_required
def logout():
    logout_user()
    flash("You have been signed out securely.", "info")
    return redirect(url_for("main.home"))


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    demo_reset_link = None
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        user = User.query.filter_by(email=email).first()
        if user:
            raw_token = secrets.token_urlsafe(32)
            token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
            prt = PasswordResetToken(
                user_id=user.id,
                token_hash=token_hash,
                expires_at=datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(hours=1),
            )
            db.session.add(prt)
            db.session.commit()
            reset_url = url_for("auth.reset_password", token=raw_token, _external=True)
            send_notification_email(
                to_email=user.email,
                subject="NexaCart Password Reset Request",
                body_text=f"Hello {user.full_name},\n\nReset your password using the link below (valid for 1 hour):\n{reset_url}",
                user_id=user.id,
                notification_type="password_reset",
            )
            demo_reset_link = url_for("auth.reset_password", token=raw_token)
        flash("If an account matches that email, password reset instructions have been sent.", "info")
    return render_template("auth/forgot_password.html", demo_reset_link=demo_reset_link)


@auth_bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    prt = PasswordResetToken.query.filter_by(token_hash=token_hash, used_at=None).first()
    if not prt or prt.expires_at < now:
        flash("This password reset link is invalid or has expired.", "danger")
        return redirect(url_for("auth.forgot_password"))

    if request.method == "POST":
        password = request.form.get("password") or ""
        confirm = request.form.get("confirm_password") or ""
        pw_err = _validate_password_strength(password)
        if pw_err:
            flash(pw_err, "danger")
            return render_template("auth/reset_password.html", token=token)
        if password != confirm:
            flash("Passwords do not match.", "danger")
            return render_template("auth/reset_password.html", token=token)

        user = db.session.get(User, prt.user_id)
        user.set_password(password)
        prt.used_at = now
        db.session.commit()
        flash("Your password has been updated. Please sign in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/reset_password.html", token=token)


@auth_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        action = request.form.get("action", "update_profile")

        if action == "update_profile":
            full_name = (request.form.get("full_name") or "").strip()
            phone = (request.form.get("phone") or "").strip()
            if len(full_name) < 2:
                flash("Full name must be at least 2 characters.", "danger")
            else:
                current_user.full_name = full_name[:120]
                current_user.phone = phone[:30] if phone else None
                db.session.commit()
                flash("Profile updated successfully.", "success")

        elif action == "change_password":
            cur_pw = request.form.get("current_password") or ""
            new_pw = request.form.get("new_password") or ""
            conf_pw = request.form.get("confirm_password") or ""
            if not current_user.check_password(cur_pw):
                flash("Current password is incorrect.", "danger")
            elif new_pw != conf_pw:
                flash("New passwords do not match.", "danger")
            else:
                err = _validate_password_strength(new_pw)
                if err:
                    flash(err, "danger")
                else:
                    current_user.set_password(new_pw)
                    db.session.commit()
                    flash("Password changed successfully.", "success")

        elif action == "add_address":
            addr = Address(
                user_id=current_user.id,
                label=(request.form.get("label") or "Home")[:60],
                full_name=(request.form.get("addr_full_name") or current_user.full_name)[:120],
                phone=(request.form.get("addr_phone") or current_user.phone or "")[:30],
                address_line1=(request.form.get("address_line1") or "")[:255],
                address_line2=(request.form.get("address_line2") or "")[:255] or None,
                city=(request.form.get("city") or "")[:100],
                state=(request.form.get("state") or "")[:100],
                postal_code=(request.form.get("postal_code") or "")[:30],
                country=(request.form.get("country") or "United States")[:80],
                is_default_shipping=request.form.get("is_default") == "on",
            )
            if addr.is_default_shipping:
                Address.query.filter_by(user_id=current_user.id).update({"is_default_shipping": False})
            db.session.add(addr)
            db.session.commit()
            flash("Saved address added.", "success")

        elif action == "delete_address":
            addr_id = request.form.get("address_id", type=int)
            addr = Address.query.filter_by(id=addr_id, user_id=current_user.id).first()
            if addr:
                db.session.delete(addr)
                db.session.commit()
                flash("Address removed.", "info")

        return redirect(url_for("auth.profile"))

    addresses = current_user.addresses.order_by(Address.is_default_shipping.desc()).all()
    notifications = current_user.notifications.order_by(db.text("created_at DESC")).limit(10).all()
    return render_template("auth/profile.html", addresses=addresses, notifications=notifications)
