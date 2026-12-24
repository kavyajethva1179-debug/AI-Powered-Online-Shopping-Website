from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for

from app.extensions import db
from app.models import CartItem, Product, WishlistItem
from app.utils.commerce import (
    calculate_cart_totals,
    get_or_create_cart,
    get_or_create_wishlist,
    validate_coupon,
)

cart_bp = Blueprint("cart", __name__)


@cart_bp.route("/cart")
def view_cart():
    cart = get_or_create_cart(create=True)
    summary = calculate_cart_totals(cart)
    return render_template("cart/cart.html", summary=summary)


@cart_bp.route("/wishlist")
def view_wishlist():
    wishlist = get_or_create_wishlist(create=True)
    products = [item.product for item in wishlist.items if item.product and item.product.is_active]
    return render_template("cart/wishlist.html", products=products)


@cart_bp.route("/api/cart", methods=["GET"])
def api_get_cart():
    cart = get_or_create_cart(create=False)
    return jsonify(calculate_cart_totals(cart))


@cart_bp.route("/api/cart/add", methods=["POST"])
def api_add_to_cart():
    data = request.get_json(silent=True) or request.form
    product_id = int(data.get("product_id", 0))
    qty = max(1, min(50, int(data.get("quantity", 1))))

    product = Product.query.filter_by(id=product_id, is_active=True).first()
    if not product:
        return jsonify({"success": False, "error": "Product not found."}), 404
    if product.stock_quantity < 1:
        return jsonify({"success": False, "error": "This item is currently out of stock."}), 400

    cart = get_or_create_cart(create=True)
    item = CartItem.query.filter_by(cart_id=cart.id, product_id=product.id).first()
    if item:
        new_qty = min(item.quantity + qty, product.stock_quantity)
        item.quantity = new_qty
        item.unit_price = product.effective_price
    else:
        new_qty = min(qty, product.stock_quantity)
        item = CartItem(
            cart_id=cart.id,
            product_id=product.id,
            quantity=new_qty,
            unit_price=product.effective_price,
        )
        db.session.add(item)

    db.session.commit()
    summary = calculate_cart_totals(cart)
    return jsonify({
        "success": True,
        "message": f"Added {product.name} to your cart.",
        "summary": summary,
    })


@cart_bp.route("/api/cart/update", methods=["POST"])
def api_update_cart():
    data = request.get_json(silent=True) or request.form
    product_id = int(data.get("product_id", 0))
    qty = int(data.get("quantity", 1))

    cart = get_or_create_cart(create=False)
    if not cart:
        return jsonify({"success": False, "error": "Cart not found."}), 404

    item = CartItem.query.filter_by(cart_id=cart.id, product_id=product_id).first()
    if not item:
        return jsonify({"success": False, "error": "Item not in cart."}), 404

    if qty <= 0:
        db.session.delete(item)
    else:
        max_stock = item.product.stock_quantity if item.product else qty
        if qty > max_stock:
            return jsonify({
                "success": False,
                "error": f"Only {max_stock} units available in stock.",
                "summary": calculate_cart_totals(cart),
            }), 400
        item.quantity = qty
        if item.product:
            item.unit_price = item.product.effective_price

    db.session.commit()
    return jsonify({"success": True, "summary": calculate_cart_totals(cart)})


@cart_bp.route("/api/cart/remove", methods=["POST"])
def api_remove_from_cart():
    data = request.get_json(silent=True) or request.form
    product_id = int(data.get("product_id", 0))

    cart = get_or_create_cart(create=False)
    if cart:
        item = CartItem.query.filter_by(cart_id=cart.id, product_id=product_id).first()
        if item:
            db.session.delete(item)
            db.session.commit()

    return jsonify({"success": True, "summary": calculate_cart_totals(cart)})


@cart_bp.route("/api/cart/coupon", methods=["POST"])
def api_apply_coupon():
    data = request.get_json(silent=True) or request.form
    action = data.get("action", "apply")
    cart = get_or_create_cart(create=True)

    if action == "remove":
        cart.coupon_code = None
        db.session.commit()
        return jsonify({"success": True, "message": "Promo code removed.", "summary": calculate_cart_totals(cart)})

    code = (data.get("code") or "").strip().upper()
    temp_summary = calculate_cart_totals(cart)
    coupon, err = validate_coupon(code, temp_summary["subtotal"])
    if err:
        return jsonify({"success": False, "error": err, "summary": temp_summary}), 400

    cart.coupon_code = coupon.code
    db.session.commit()
    summary = calculate_cart_totals(cart)
    return jsonify({
        "success": True,
        "message": f"Coupon {coupon.code} applied! You saved ${summary['discount']:.2f}.",
        "summary": summary,
    })


@cart_bp.route("/api/wishlist/toggle", methods=["POST"])
def api_toggle_wishlist():
    data = request.get_json(silent=True) or request.form
    product_id = int(data.get("product_id", 0))

    product = Product.query.filter_by(id=product_id, is_active=True).first()
    if not product:
        return jsonify({"success": False, "error": "Product not found."}), 404

    wl = get_or_create_wishlist(create=True)
    existing = WishlistItem.query.filter_by(wishlist_id=wl.id, product_id=product.id).first()
    if existing:
        db.session.delete(existing)
        db.session.commit()
        added = False
        msg = f"Removed {product.name} from wishlist."
    else:
        db.session.add(WishlistItem(wishlist_id=wl.id, product_id=product.id))
        db.session.commit()
        added = True
        msg = f"Saved {product.name} to wishlist."

    count = WishlistItem.query.filter_by(wishlist_id=wl.id).count()
    return jsonify({"success": True, "added": added, "wishlist_count": count, "message": msg})


@cart_bp.route("/wishlist/move-to-cart/<int:product_id>", methods=["POST"])
def move_wishlist_to_cart(product_id):
    product = Product.query.filter_by(id=product_id, is_active=True).first_or_404()
    if product.stock_quantity < 1:
        flash("Sorry, this product is currently out of stock.", "warning")
        return redirect(url_for("cart.view_wishlist"))

    cart = get_or_create_cart(create=True)
    item = CartItem.query.filter_by(cart_id=cart.id, product_id=product.id).first()
    if item:
        item.quantity = min(item.quantity + 1, product.stock_quantity)
    else:
        db.session.add(CartItem(cart_id=cart.id, product_id=product.id, quantity=1, unit_price=product.effective_price))

    wl = get_or_create_wishlist(create=False)
    if wl:
        witem = WishlistItem.query.filter_by(wishlist_id=wl.id, product_id=product.id).first()
        if witem:
            db.session.delete(witem)
    db.session.commit()
    flash(f"Moved {product.name} to your cart.", "success")
    return redirect(url_for("cart.view_cart"))
