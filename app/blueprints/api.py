from flask import Blueprint, flash, jsonify, redirect, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.models import Notification, Order, OrderItem, Product, Review
from app.utils.ai_service import ai_shopping_assistant, smart_search_products
from app.utils.commerce import calculate_cart_totals, get_or_create_cart, refresh_product_rating

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/search-suggestions")
def search_suggestions():
    q = (request.args.get("q") or "").strip()
    if len(q) < 2:
        return jsonify({"suggestions": [], "interpreted": ""})

    res = smart_search_products(q, limit=6)
    suggestions = [
        {
            "id": p.id,
            "name": p.name,
            "slug": p.slug,
            "price": p.effective_price,
            "image": p.primary_image,
            "category": p.category.name if p.category else "",
            "url": url_for("main.product_detail", slug=p.slug),
        }
        for p in res["products"]
    ]
    return jsonify({"suggestions": suggestions, "interpreted": res["interpreted"]})


@api_bp.route("/ai/assistant", methods=["POST"])
def api_ai_assistant():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    cart = get_or_create_cart(create=False)
    summary = calculate_cart_totals(cart)
    res = ai_shopping_assistant(message, cart_count=summary["item_count"])
    for p in res["products"]:
        p["url"] = url_for("main.product_detail", slug=p["slug"])
    return jsonify(res)


@api_bp.route("/products/<int:product_id>/reviews", methods=["POST"])
@login_required
def submit_review(product_id):
    product = Product.query.filter_by(id=product_id, is_active=True).first_or_404()
    rating = request.form.get("rating", type=int) or (request.get_json(silent=True) or {}).get("rating", 5)
    title = (request.form.get("title") or (request.get_json(silent=True) or {}).get("title") or "").strip()
    comment = (request.form.get("comment") or (request.get_json(silent=True) or {}).get("comment") or "").strip()

    try:
        rating = int(rating)
    except Exception:
        rating = 5

    if rating < 1 or rating > 5 or len(title) < 3 or len(comment) < 8:
        flash("Please provide a rating (1–5), a short title, and a helpful review comment.", "danger")
        return redirect(url_for("main.product_detail", slug=product.slug))

    # Check if user actually purchased this product
    verified_order = (
        db.session.query(Order.id)
        .join(OrderItem, OrderItem.order_id == Order.id)
        .filter(Order.user_id == current_user.id, OrderItem.product_id == product.id)
        .first()
    )

    review = Review(
        product_id=product.id,
        user_id=current_user.id,
        order_id=verified_order[0] if verified_order else None,
        rating=rating,
        title=title[:140],
        comment=comment,
        is_verified_purchase=bool(verified_order),
        is_approved=True,
    )
    db.session.add(review)
    db.session.commit()
    refresh_product_rating(product.id)

    flash("Thank you! Your review has been published.", "success")
    return redirect(url_for("main.product_detail", slug=product.slug))


@api_bp.route("/notifications/read", methods=["POST"])
@login_required
def mark_notifications_read():
    Notification.query.filter_by(user_id=current_user.id, is_read=False).update({"is_read": True})
    db.session.commit()
    return jsonify({"success": True})
