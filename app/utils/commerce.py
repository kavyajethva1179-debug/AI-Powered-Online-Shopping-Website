import secrets
from datetime import datetime, timezone
from decimal import Decimal
from flask import current_app, session
from flask_login import current_user
from sqlalchemy import func

from app.extensions import db
from app.models import Cart, CartItem, Coupon, Product, Review, Wishlist, WishlistItem


def _get_guest_token() -> str:
    token = session.get("guest_token")
    if not token:
        token = secrets.token_urlsafe(24)
        session["guest_token"] = token
    return token


def get_or_create_cart(create: bool = True):
    if current_user.is_authenticated:
        cart = Cart.query.filter_by(user_id=current_user.id).first()
        if not cart and create:
            cart = Cart(user_id=current_user.id)
            db.session.add(cart)
            db.session.commit()
        return cart
    token = _get_guest_token()
    cart = Cart.query.filter_by(session_token=token, user_id=None).first()
    if not cart and create:
        cart = Cart(session_token=token)
        db.session.add(cart)
        db.session.commit()
    return cart


def get_or_create_wishlist(create: bool = True):
    if current_user.is_authenticated:
        wl = Wishlist.query.filter_by(user_id=current_user.id).first()
        if not wl and create:
            wl = Wishlist(user_id=current_user.id)
            db.session.add(wl)
            db.session.commit()
        return wl
    token = _get_guest_token()
    wl = Wishlist.query.filter_by(session_token=token, user_id=None).first()
    if not wl and create:
        wl = Wishlist(session_token=token)
        db.session.add(wl)
        db.session.commit()
    return wl


def merge_guest_cart_and_wishlist(user) -> None:
    token = session.get("guest_token")
    if not token:
        return

    guest_cart = Cart.query.filter_by(session_token=token, user_id=None).first()
    if guest_cart:
        user_cart = Cart.query.filter_by(user_id=user.id).first()
        if not user_cart:
            guest_cart.user_id = user.id
            guest_cart.session_token = None
        else:
            for item in list(guest_cart.items):
                existing = CartItem.query.filter_by(cart_id=user_cart.id, product_id=item.product_id).first()
                if existing:
                    max_qty = item.product.stock_quantity if item.product else existing.quantity + item.quantity
                    existing.quantity = min(existing.quantity + item.quantity, max(1, max_qty))
                else:
                    db.session.add(CartItem(
                        cart_id=user_cart.id,
                        product_id=item.product_id,
                        quantity=item.quantity,
                        unit_price=item.unit_price,
                    ))
            if guest_cart.coupon_code and not user_cart.coupon_code:
                user_cart.coupon_code = guest_cart.coupon_code
            db.session.delete(guest_cart)

    guest_wl = Wishlist.query.filter_by(session_token=token, user_id=None).first()
    if guest_wl:
        user_wl = Wishlist.query.filter_by(user_id=user.id).first()
        if not user_wl:
            guest_wl.user_id = user.id
            guest_wl.session_token = None
        else:
            for item in list(guest_wl.items):
                existing = WishlistItem.query.filter_by(wishlist_id=user_wl.id, product_id=item.product_id).first()
                if not existing:
                    db.session.add(WishlistItem(wishlist_id=user_wl.id, product_id=item.product_id))
            db.session.delete(guest_wl)

    db.session.commit()


def validate_coupon(code: str, subtotal: float):
    if not code:
        return None, "Please enter a coupon code."
    clean_code = code.strip().upper()
    coupon = Coupon.query.filter(func.upper(Coupon.code) == clean_code).first()
    if not coupon or not coupon.is_active:
        return None, "Coupon code is invalid or inactive."

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    if coupon.starts_at and now < coupon.starts_at:
        return None, "This coupon is not active yet."
    if coupon.expires_at and now > coupon.expires_at:
        return None, "This coupon has expired."
    if coupon.usage_limit is not None and coupon.used_count >= coupon.usage_limit:
        return None, "This coupon has reached its redemption limit."
    if coupon.min_order_amount is not None and subtotal < float(coupon.min_order_amount or 0):
        sym = current_app.config.get("CURRENCY_SYMBOL", "₹")
        return None, f"Minimum order of {sym}{float(coupon.min_order_amount):.2f} required for this coupon."

    return coupon, None


def calculate_cart_totals(cart: Cart | None) -> dict:
    if not cart or not cart.items:
        return {
            "items": [],
            "item_count": 0,
            "subtotal": 0.00,
            "discount": 0.00,
            "shipping": 0.00,
            "tax": 0.00,
            "total": 0.00,
            "coupon_code": None,
            "coupon_error": None,
            "free_shipping_remaining": float(current_app.config["FREE_SHIPPING_THRESHOLD"]),
        }

    items_data = []
    subtotal = 0.0
    item_count = 0

    for item in cart.items:
        product = item.product
        if not product or not product.is_active:
            continue
        unit_price = product.effective_price
        qty = min(item.quantity, max(1, product.stock_quantity)) if product.stock_quantity > 0 else item.quantity
        line_total = round(unit_price * qty, 2)
        subtotal += line_total
        item_count += qty
        items_data.append({
            "id": item.id,
            "product_id": product.id,
            "name": product.name,
            "slug": product.slug,
            "sku": product.sku,
            "image": product.primary_image,
            "unit_price": round(unit_price, 2),
            "original_price": round(float(product.price), 2),
            "quantity": qty,
            "stock_quantity": product.stock_quantity,
            "line_total": line_total,
        })

    subtotal = round(subtotal, 2)
    discount = 0.0
    coupon_code = cart.coupon_code
    coupon_error = None

    if coupon_code and subtotal > 0:
        coupon, err = validate_coupon(coupon_code, subtotal)
        if coupon:
            if coupon.discount_type == "percentage":
                discount = subtotal * (float(coupon.discount_value) / 100.0)
                if coupon.max_discount_amount is not None:
                    discount = min(discount, float(coupon.max_discount_amount))
            else:
                discount = float(coupon.discount_value)
            discount = round(min(discount, subtotal), 2)
        else:
            coupon_error = err
            coupon_code = None

    net_subtotal = round(max(0.0, subtotal - discount), 2)
    threshold = float(current_app.config["FREE_SHIPPING_THRESHOLD"])
    flat_shipping = float(current_app.config["FLAT_SHIPPING_RATE"])

    if subtotal <= 0:
        shipping = 0.0
    elif net_subtotal >= threshold:
        shipping = 0.0
    else:
        shipping = flat_shipping

    tax_rate = float(current_app.config["TAX_RATE"])
    tax = round(net_subtotal * tax_rate, 2)
    total = round(net_subtotal + shipping + tax, 2)
    free_shipping_remaining = round(max(0.0, threshold - net_subtotal), 2)

    return {
        "items": items_data,
        "item_count": item_count,
        "subtotal": subtotal,
        "discount": discount,
        "shipping": shipping,
        "tax": tax,
        "total": total,
        "coupon_code": coupon_code,
        "coupon_error": coupon_error,
        "free_shipping_remaining": free_shipping_remaining,
    }


def refresh_product_rating(product_id: int) -> None:
    stats = (
        db.session.query(
            func.count(Review.id),
            func.coalesce(func.avg(Review.rating), 0),
        )
        .filter(Review.product_id == product_id, Review.is_approved == True)
        .first()
    )
    product = db.session.get(Product, product_id)
    if product and stats:
        product.review_count = int(stats[0] or 0)
        product.rating_avg = Decimal(f"{float(stats[1] or 0):.2f}")
        db.session.commit()
