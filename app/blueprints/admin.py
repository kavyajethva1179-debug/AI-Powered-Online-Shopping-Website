import csv
import io
import re
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from flask import Blueprint, Response, current_app, flash, jsonify, redirect, render_template, request, session, url_for
from sqlalchemy import func, or_

from app.extensions import db
from app.models import (
    Admin,
    Categiry,
    ContactMessage,
    Coupon,  
    Order,
    OrderItem,
    OrderTrackingEvent,
    Payment,
    Product,
    ProductImage,
    Review,
    SiteContent,
    User,
    WebhookEvent,
)
from app.utils.ai_service import suggest_product_category
from app.utils.commerce import refresh_product_rating
from app.utils.decorators import admin_required, get_current_admin
from app.utils.email_service import send_notification_email, send_refund_notification_email
from app.utils.image_service import (
    delete_local_upload_if_unused,
    save_uploaded_product_image,
    search_stock_images,
)
from app.utils.payment_service import (
    RazorpayGatewayError,
    create_razorpay_refund,
    fetch_razorpay_payment,
    is_razorpay_configured,
)

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def _slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return s or "item"


@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    if get_current_admin():
        return redirect(url_for("admin.dashboard"))

    if request.method == "POST":
        identifier = (request.form.get("identifier") or "").strip().lower()
        password = request.form.get("password") or ""

        admin = Admin.query.filter(
            (func.lower(Admin.email) == identifier) | (func.lower(Admin.username) == identifier)
        ).first()

        if not admin or not admin.check_password(password):
            flash("Invalid administrator credentials.", "danger")
            return render_template("admin/login.html", identifier=identifier)
        if not admin.is_active:
            flash("This administrator account is disabled.", "danger")
            return render_template("admin/login.html", identifier=identifier)

        admin.last_login_at = datetime.now(timezone.utc).replace(tzinfo=None)
        db.session.commit()
        session["admin_id"] = admin.id
        session["admin_role"] = admin.role
        flash(f"Signed in to Admin Console as {admin.full_name}.", "success")
        next_url = request.args.get("next") or url_for("admin.dashboard")
        if not next_url.startswith("/admin"):
            next_url = url_for("admin.dashboard")
        return redirect(next_url)

    return render_template("admin/login.html")


@admin_bp.route("/logout", methods=["POST", "GET"])
def logout():
    session.pop("admin_id", None)
    session.pop("admin_role", None)
    flash("Signed out of Admin Console.", "info")
    return redirect(url_for("admin.login"))


@admin_bp.route("/")
@admin_required
def dashboard():
    total_revenue = db.session.query(func.coalesce(func.sum(Order.total_amount), 0)).filter(
        Order.status != "cancelled"
    ).scalar()
    total_orders = Order.query.count()
    total_customers = User.query.filter(User.role != "admin").count()
    total_products = Product.query.count()
    pending_orders = Order.query.filter(Order.status.in_(["pending", "processing"])).count()
    completed_orders = Order.query.filter_by(status="delivered").count()
    low_stock_products = Product.query.filter(
        Product.stock_quantity <= Product.low_stock_threshold,
        Product.is_active == True,
    ).order_by(Product.stock_quantity.asc()).all()

    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(6).all()
    recent_messages = ContactMessage.query.order_by(ContactMessage.created_at.desc()).limit(4).all()

    # Chart 1: Order status distribution
    status_counts_rows = db.session.query(Order.status, func.count(Order.id)).group_by(Order.status).all()
    status_labels = [r[0].replace("_", " ").title() for r in status_counts_rows]
    status_values = [int(r[1]) for r in status_counts_rows]

    # Chart 2: Category revenue
    cat_rev_rows = (
        db.session.query(Category.name, func.coalesce(func.sum(OrderItem.total_price), 0))
        .join(Product, Product.category_id == Category.id)
        .join(OrderItem, OrderItem.product_id == Product.id)
        .group_by(Category.name)
        .all()
    )
    cat_labels = [r[0] for r in cat_rev_rows]
    cat_values = [float(r[1]) for r in cat_rev_rows]

    # Chart 3: Last 10 days revenue trend
    today = datetime.now(timezone.utc).date()
    rev_labels = []
    rev_values = []
    orders_all = Order.query.filter(Order.status != "cancelled").all()
    for offset in range(9, -1, -1):
        day = today - timedelta(days=offset)
        rev_labels.append(day.strftime("%b %d"))
        day_sum = sum(float(o.total_amount) for o in orders_all if o.created_at and o.created_at.date() == day)
        rev_values.append(round(day_sum, 2))

    return render_template(
        "admin/dashboard.html",
        stats={
            "total_revenue": float(total_revenue or 0),
            "total_orders": total_orders,
            "total_customers": total_customers,
            "total_products": total_products,
            "pending_orders": pending_orders,
            "completed_orders": completed_orders,
            "low_stock_count": len(low_stock_products),
        },
        low_stock_products=low_stock_products[:6],
        recent_orders=recent_orders,
        recent_messages=recent_messages,
        chart_data={
            "status_labels": status_labels,
            "status_values": status_values,
            "cat_labels": cat_labels,
            "cat_values": cat_values,
            "rev_labels": rev_labels,
            "rev_values": rev_values,
        },
    )


@admin_bp.route("/api/categorize", methods=["POST"])
@admin_required
def api_auto_categorize():
    data = request.get_json(silent=True) or {}
    res = suggest_product_category(data.get("name", ""), data.get("description", ""))
    return jsonify(res)


@admin_bp.route("/api/stock-images")
@admin_required
def api_stock_images():
    q = (request.args.get("q") or "").strip()
    provider = (request.args.get("provider") or "auto").strip()
    return jsonify(search_stock_images(q, provider=provider, per_page=8))


@admin_bp.route("/products/<int:product_id>/images/set-primary/<int:image_id>", methods=["POST"])
@admin_required
def set_primary_product_image(product_id, image_id):
    product = Product.query.get_or_404(product_id)
    target = ProductImage.query.filter_by(id=image_id, product_id=product.id).first_or_404()
    for img in product.images:
        img.is_primary = (img.id == target.id)
    db.session.commit()
    flash("Primary product image updated.", "success")
    return redirect(url_for("admin.product_form", product_id=product.id))


@admin_bp.route("/products/<int:product_id>/images/delete/<int:image_id>", methods=["POST"])
@admin_required
def delete_product_image(product_id, image_id):
    product = Product.query.get_or_404(product_id)
    target = ProductImage.query.filter_by(id=image_id, product_id=product.id).first_or_404()
    removed_url = target.image_url
    was_primary = target.is_primary
    db.session.delete(target)
    db.session.flush()
    if was_primary:
        remaining = ProductImage.query.filter_by(product_id=product.id).order_by(ProductImage.sort_order.asc()).first()
        if remaining:
            remaining.is_primary = True
    db.session.commit()
    delete_local_upload_if_unused(removed_url, ProductImage)
    flash("Image removed from product gallery.", "info")
    return redirect(url_for("admin.product_form", product_id=product.id))


# -------------------------------------------------------------------------
# Products & Inventory
# -------------------------------------------------------------------------
@admin_bp.route("/products")
@admin_required
def products():
    q = (request.args.get("q") or "").strip()
    cat_id = request.args.get("category_id", type=int)
    query = Product.query
    if q:
        like = f"%{q}%"
        query = query.filter((Product.name.ilike(like)) | (Product.sku.ilike(like)))
    if cat_id:
        query = query.filter_by(category_id=cat_id)
    all_products = query.order_by(Product.created_at.desc()).all()
    categories = Category.query.order_by(Category.sort_order.asc()).all()
    return render_template("admin/products.html", products=all_products, categories=categories, q=q, cat_id=cat_id)


@admin_bp.route("/products/new", methods=["GET", "POST"])
@admin_bp.route("/products/<int:product_id>/edit", methods=["GET", "POST"])
@admin_required
def product_form(product_id=None):
    product = db.session.get(Product, product_id) if product_id else None
    if product_id and not product:
        flash("Product not found.", "warning")
        return redirect(url_for("admin.products"))

    categories = Category.query.order_by(Category.sort_order.asc()).all()

    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        sku = (request.form.get("sku") or "").strip().upper()
        category_id = request.form.get("category_id", type=int)
        brand = (request.form.get("brand") or "").strip()
        short_desc = (request.form.get("short_description") or "").strip()
        description = (request.form.get("description") or "").strip()
        price = request.form.get("price", type=float)
        discount_price = request.form.get("discount_price", type=float)
        stock_qty = request.form.get("stock_quantity", type=int) or 0
        low_thresh = request.form.get("low_stock_threshold", type=int) or 10
        tags = (request.form.get("tags") or "").strip()
        image_url = (request.form.get("image_url") or "/static/img/products/placeholder.webp").strip()
        extra_urls_raw = request.form.get("additional_image_urls") or ""
        uploaded_files = [f for f in request.files.getlist("image_files") if f and f.filename]

        if not name or not sku or not category_id or price is None or price < 0:
            flash("Name, SKU, Category, and non-negative Price are required.", "danger")
            return render_template("admin/product_form.html", product=product, categories=categories)

        slug = _slugify(request.form.get("slug") or name)
        dup_sku = Product.query.filter(Product.sku == sku, Product.id != (product.id if product else 0)).first()
        if dup_sku:
            flash(f"SKU '{sku}' already exists.", "danger")
            return render_template("admin/product_form.html", product=product, categories=categories)

        dup_slug = Product.query.filter(Product.slug == slug, Product.id != (product.id if product else 0)).first()
        if dup_slug:
            slug = f"{slug}-{sku.lower()}"

        if not product:
            product = Product()
            db.session.add(product)

        product.name = name[:200]
        product.sku = sku[:64]
        product.slug = slug[:220]
        product.category_id = category_id
        product.brand = brand[:100] if brand else None
        product.short_description = short_desc[:320] if short_desc else None
        product.description = description or short_desc or name
        product.price = Decimal(f"{price:.2f}")
        product.discount_price = Decimal(f"{discount_price:.2f}") if discount_price and discount_price > 0 else None
        product.stock_quantity = max(0, stock_qty)
        product.low_stock_threshold = max(1, low_thresh)
        product.tags = tags[:500] if tags else None
        product.is_featured = request.form.get("is_featured") == "on"
        product.is_bestseller = request.form.get("is_bestseller") == "on"
        product.is_new_arrival = request.form.get("is_new_arrival") == "on"
        product.is_active = request.form.get("is_active") == "on"
        product.meta_title = (request.form.get("meta_title") or f"{name} | NexaCart")[:200]
        product.meta_description = (request.form.get("meta_description") or short_desc or description)[:320]

        db.session.flush()
        next_sort = (ProductImage.query.filter_by(product_id=product.id).count()) + 1
        primary_img = ProductImage.query.filter_by(product_id=product.id, is_primary=True).first()
        if primary_img:
            primary_img.image_url = image_url
            primary_img.alt_text = product.name
        else:
            db.session.add(ProductImage(product_id=product.id, image_url=image_url, alt_text=product.name, is_primary=True, sort_order=0))

        # Handle multi-file WebP uploads
        for idx, file_obj in enumerate(uploaded_files):
            try:
                saved_path = save_uploaded_product_image(file_obj, product.slug or product.name)
                is_placeholder_primary = (image_url.endswith("placeholder.webp") or image_url.endswith("placeholder.png")) and idx == 0
                if is_placeholder_primary and primary_img:
                    primary_img.image_url = saved_path
                elif is_placeholder_primary and not ProductImage.query.filter_by(product_id=product.id, is_primary=True).first():
                    db.session.add(ProductImage(product_id=product.id, image_url=saved_path, alt_text=product.name, is_primary=True, sort_order=0))
                else:
                    db.session.add(ProductImage(product_id=product.id, image_url=saved_path, alt_text=f"{product.name} Gallery", is_primary=False, sort_order=next_sort))
                    next_sort += 1
            except ValueError as exc:
                flash(str(exc), "warning")

        # Handle additional gallery URLs (one per line)
        for line in extra_urls_raw.splitlines():
            clean_url = line.strip()
            if clean_url and not ProductImage.query.filter_by(product_id=product.id, image_url=clean_url).first():
                db.session.add(ProductImage(product_id=product.id, image_url=clean_url[:500], alt_text=f"{product.name} Gallery", is_primary=False, sort_order=next_sort))
                next_sort += 1

        db.session.commit()
        flash(f"Product '{product.name}' saved successfully.", "success")
        return redirect(url_for("admin.products"))

    return render_template("admin/product_form.html", product=product, categories=categories)


@admin_bp.route("/products/<int:product_id>/delete", methods=["POST"])
@admin_required
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    name = product.name
    db.session.delete(product)
    db.session.commit()
    flash(f"Product '{name}' deleted.", "info")
    return redirect(url_for("admin.products"))


@admin_bp.route("/inventory", methods=["GET", "POST"])
@admin_required
def inventory():
    if request.method == "POST":
        pid = request.form.get("product_id", type=int)
        qty = request.form.get("stock_quantity", type=int)
        thresh = request.form.get("low_stock_threshold", type=int)
        prod = db.session.get(Product, pid)
        if prod and qty is not None and qty >= 0:
            prod.stock_quantity = qty
            if thresh is not None and thresh >= 1:
                prod.low_stock_threshold = thresh
            db.session.commit()
            flash(f"Updated stock for {prod.name} to {qty} units.", "success")
        return redirect(url_for("admin.inventory"))

    all_products = Product.query.order_by(Product.stock_quantity.asc()).all()
    return render_template("admin/inventory.html", products=all_products)


# -------------------------------------------------------------------------
# Categories
# -------------------------------------------------------------------------
@admin_bp.route("/categories", methods=["GET", "POST"])
@admin_required
def categories():
    if request.method == "POST":
        action = request.form.get("action", "create")
        if action == "create":
            name = (request.form.get("name") or "").strip()
            desc = (request.form.get("description") or "").strip()
            icon = (request.form.get("icon_name") or "bi-grid").strip()
            if name:
                slug = _slugify(name)
                if Category.query.filter_by(slug=slug).first():
                    slug = f"{slug}-{Category.query.count() + 1}"
                db.session.add(Category(
                    name=name[:120],
                    slug=slug,
                    description=desc,
                    icon_name=icon,
                    image_url="/static/img/categories/accessories.png",
                    is_featured=request.form.get("is_featured") == "on",
                    is_active=True,
                    sort_order=Category.query.count() + 1,
                ))
                db.session.commit()
                flash(f"Category '{name}' created.", "success")
        elif action == "toggle":
            cid = request.form.get("category_id", type=int)
            cat = db.session.get(Category, cid)
            if cat:
                cat.is_active = not cat.is_active
                db.session.commit()
                flash(f"Category '{cat.name}' status updated.", "info")
        elif action == "delete":
            cid = request.form.get("category_id", type=int)
            cat = db.session.get(Category, cid)
            if cat:
                if cat.products.count() > 0:
                    flash("Cannot delete a category that still contains products.", "warning")
                else:
                    db.session.delete(cat)
                    db.session.commit()
                    flash("Category deleted.", "info")
        return redirect(url_for("admin.categories"))

    all_cats = Category.query.order_by(Category.sort_order.asc()).all()
    return render_template("admin/categories.html", categories=all_cats)


# -------------------------------------------------------------------------
# Orders & Payments
# -------------------------------------------------------------------------
@admin_bp.route("/orders")
@admin_required
def orders():
    status_filter = (request.args.get("status") or "").strip()
    query = Order.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    all_orders = query.order_by(Order.created_at.desc()).all()
    return render_template("admin/orders.html", orders=all_orders, status_filter=status_filter)


@admin_bp.route("/orders/<int:order_id>", methods=["GET", "POST"])
@admin_required
def order_detail(order_id):
    order = Order.query.get_or_404(order_id)
    if request.method == "POST":
        new_status = request.form.get("status", order.status)
        new_pay_status = request.form.get("payment_status", order.payment_status)
        tracking_no = (request.form.get("tracking_number") or order.tracking_number or "").strip()
        carrier = (request.form.get("carrier") or order.carrier or "NexaCart Express").strip()
        location = (request.form.get("location") or "Regional Distribution Hub").strip()
        note = (request.form.get("tracking_note") or "").strip()
        return_status = request.form.get("return_status", order.return_status)
        refund_status = request.form.get("refund_status", order.refund_status)

        order.status = new_status
        order.payment_status = new_pay_status
        order.tracking_number = tracking_no or order.tracking_number
        order.carrier = carrier
        order.return_status = return_status
        order.refund_status = refund_status

        desc = note or f"Order status updated to {new_status.replace('_', ' ').title()}."
        db.session.add(OrderTrackingEvent(
            order_id=order.id,
            status=new_status,
            location=location[:160],
            description=desc[:320],
        ))
        db.session.commit()

        send_notification_email(
            to_email=order.shipping_email,
            subject=f"Order Update ({order.order_number}): {new_status.replace('_', ' ').title()}",
            body_text=f"Hello {order.shipping_full_name},\n\nYour order {order.order_number} status is now: {new_status.upper()}.\nTracking: {order.tracking_number}\nUpdate: {desc}",
            user_id=order.user_id,
            notification_type="order_status_update",
        )
        flash("Order updated and customer notified.", "success")
        return redirect(url_for("admin.order_detail", order_id=order.id))

    return render_template("admin/order_detail.html", order=order)


def _filtered_payments_query():
    q = (request.args.get("q") or "").strip()
    status_filter = (request.args.get("status") or "").strip().lower()
    method_filter = (request.args.get("method") or "").strip().lower()

    query = Payment.query.outerjoin(Order, Payment.order_id == Order.id)
    if q:
        like_term = f"%{q}%"
        query = query.filter(
            or_(
                Payment.transaction_id.ilike(like_term),
                Payment.gateway_payment_id.ilike(like_term),
                Payment.gateway_order_id.ilike(like_term),
                Payment.refund_id.ilike(like_term),
                Order.order_number.ilike(like_term),
                Order.shipping_email.ilike(like_term),
                Order.shipping_full_name.ilike(like_term),
            )
        )
    if status_filter:
        if status_filter in ("paid", "captured"):
            query = query.filter(Payment.status.in_(["paid", "captured", "succeeded"]))
        else:
            query = query.filter(Payment.status == status_filter)
    if method_filter:
        query = query.filter(func.lower(Payment.payment_method) == method_filter)
    return query, q, status_filter, method_filter


@admin_bp.route("/payments", methods=["GET", "POST"])
@admin_required
def payments():
    current_admin = get_current_admin()
    if request.method == "POST":
        pid = request.form.get("payment_id", type=int)
        action = (request.form.get("action") or "refund").strip().lower()
        payment = db.session.get(Payment, pid)
        if not payment:
            flash("Payment record not found.", "warning")
            return redirect(url_for("admin.payments"))

        if action == "refund":
            if not current_admin or current_admin.role not in ("super_admin", "manager"):
                flash("Only Super Admin or Manager roles can initiate refunds.", "danger")
                return redirect(url_for("admin.payments")), 403

            if payment.status == "refunded" or payment.refund_id:
                flash(f"Refund already processed for {payment.transaction_id} (Refund ID: {payment.refund_id or 'N/A'}).", "warning")
                return redirect(url_for("admin.payments"))

            if payment.status not in ("paid", "captured", "succeeded", "authorized", "refund_pending"):
                flash(f"Cannot refund a payment with status '{payment.status}'.", "warning")
                return redirect(url_for("admin.payments"))

            refund_amount = float(payment.amount or 0)
            now = datetime.now(timezone.utc).replace(tzinfo=None)
            is_live_rzp_tx = (
                payment.gateway == "razorpay"
                and payment.gateway_payment_id
                and payment.gateway_payment_id.startswith("pay_")
                and is_razorpay_configured()
            )
            if is_live_rzp_tx:
                try:
                    rzp_refund = create_razorpay_refund(
                        payment.gateway_payment_id,
                        amount_inr=refund_amount,
                        notes={"order_number": payment.order.order_number if payment.order else "", "initiated_by": current_admin.email},
                        receipt=f"rfnd-{payment.order.order_number if payment.order else payment.id}",
                    )
                    payment.refund_id = rzp_refund.get("id")
                    payment.gateway_response_json = rzp_refund
                except RazorpayGatewayError as exc:
                    flash(f"Razorpay refund failed: {exc}", "danger")
                    return redirect(url_for("admin.payments"))
            else:
                payment.refund_id = f"rfnd_SBX_{payment.id}_{int(now.timestamp())}"

            payment.status = "refunded"
            payment.refund_amount = Decimal(f"{refund_amount:.2f}")
            payment.refunded_at = now
            if payment.order:
                payment.order.payment_status = "refunded"
                payment.order.refund_status = "processed"
                db.session.add(OrderTrackingEvent(
                    order_id=payment.order.id,
                    status=payment.order.status,
                    location="Admin Payment Desk",
                    description=f"Refund processed ({payment.refund_id}) by {current_admin.full_name}.",
                ))
            db.session.commit()
            if payment.order:
                send_refund_notification_email(payment.order, payment)
            flash(f"Refund processed for {payment.transaction_id} (Ref: {payment.refund_id}).", "success")

        elif action == "mark_cod_paid":
            if not current_admin or current_admin.role not in ("super_admin", "manager"):
                flash("Only Super Admin or Manager roles can mark COD payments collected.", "danger")
                return redirect(url_for("admin.payments")), 403
            if payment.payment_method == "cod" and payment.status == "pending":
                payment.status = "paid"
                payment.paid_at = datetime.now(timezone.utc).replace(tzinfo=None)
                if payment.order:
                    payment.order.payment_status = "paid"
                db.session.commit()
                flash(f"COD payment {payment.transaction_id} marked as paid.", "success")

        elif action == "reconcile":
            if payment.gateway == "razorpay" and payment.gateway_payment_id and is_razorpay_configured():
                try:
                    rzp_pay = fetch_razorpay_payment(payment.gateway_payment_id)
                    gw_status = (rzp_pay.get("status") or "").lower()
                    if gw_status == "captured":
                        payment.status = "paid"
                        payment.paid_at = payment.paid_at or datetime.now(timezone.utc).replace(tzinfo=None)
                        if payment.order:
                            payment.order.payment_status = "paid"
                    elif gw_status == "authorized":
                        payment.status = "authorized"
                    elif gw_status == "failed":
                        payment.status = "failed"
                        if payment.order:
                            payment.order.payment_status = "failed"
                    elif gw_status == "refunded":
                        payment.status = "refunded"
                        if payment.order:
                            payment.order.payment_status = "refunded"
                            payment.order.refund_status = "processed"
                    payment.gateway_response_json = rzp_pay
                    db.session.commit()
                    flash(f"Reconciled payment {payment.transaction_id} -> gateway status: {gw_status}.", "info")
                except RazorpayGatewayError as exc:
                    flash(f"Reconciliation error: {exc}", "danger")
            else:
                flash("Gateway payment ID not available or Razorpay API keys not configured.", "info")

        return redirect(url_for("admin.payments"))

    query, q, status_filter, method_filter = _filtered_payments_query()
    all_payments = query.order_by(Payment.created_at.desc()).all()

    summary = {
        "total_count": len(all_payments),
        "paid_total": round(sum(float(p.amount or 0) for p in all_payments if p.status in ("paid", "captured", "succeeded")), 2),
        "paid_count": sum(1 for p in all_payments if p.status in ("paid", "captured", "succeeded")),
        "pending_count": sum(1 for p in all_payments if p.status in ("pending", "authorized", "refund_pending")),
        "failed_count": sum(1 for p in all_payments if p.status in ("failed", "cancelled")),
        "refunded_total": round(sum(float(p.refund_amount or p.amount or 0) for p in all_payments if p.status == "refunded"), 2),
    }
    recent_webhooks = WebhookEvent.query.order_by(WebhookEvent.created_at.desc()).limit(8).all()
    return render_template(
        "admin/payments.html",
        payments=all_payments,
        q=q,
        status_filter=status_filter,
        method_filter=method_filter,
        summary=summary,
        recent_webhooks=recent_webhooks,
        razorpay_configured=is_razorpay_configured(),
    )


@admin_bp.route("/payments/export.csv")
@admin_required
def export_payments_csv():
    query, _, _, _ = _filtered_payments_query()
    rows = query.order_by(Payment.created_at.desc()).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Transaction ID",
        "Order Number",
        "Customer",
        "Gateway",
        "Gateway Order ID",
        "Gateway Payment ID",
        "Method",
        "Amount",
        "Currency",
        "Status",
        "Webhook Status",
        "Refund ID",
        "Refund Amount",
        "Created At",
    ])
    for p in rows:
        writer.writerow([
            p.transaction_id,
            p.order.order_number if p.order else "",
            p.order.shipping_full_name if p.order else "",
            p.gateway,
            p.gateway_order_id or "",
            p.gateway_payment_id or "",
            p.payment_method,
            f"{float(p.amount or 0):.2f}",
            p.currency or "INR",
            p.status,
            p.webhook_status or "pending",
            p.refund_id or "",
            f"{float(p.refund_amount or 0):.2f}" if p.refund_amount is not None else "",
            p.created_at.isoformat() if p.created_at else "",
        ])
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=nexacart-payments-report.csv"},
    )


@admin_bp.route("/payments/export.pdf")
@admin_required
def export_payments_pdf():
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    query, q, status_filter, method_filter = _filtered_payments_query()
    rows = query.order_by(Payment.created_at.desc()).all()
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4), leftMargin=28, rightMargin=28, topMargin=28, bottomMargin=28)
    styles = getSampleStyleSheet()
    elements = [
        Paragraph("NexaCart — Payment Transactions Report", styles["Title"]),
        Paragraph(
            f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} | "
            f"Filters: q='{q or 'All'}', status='{status_filter or 'All'}', method='{method_filter or 'All'}' | "
            f"Mode: {current_app.config.get('PAYMENT_MODE', 'test').upper()}",
            styles["Normal"],
        ),
        Spacer(1, 14),
    ]

    table_data = [[
        "Transaction ID",
        "Order #",
        "Gateway Payment ID",
        "Method",
        "Amount (INR)",
        "Status",
        "Webhook",
        "Refund ID",
        "Date",
    ]]
    for p in rows[:150]:
        table_data.append([
            p.transaction_id[:20],
            p.order.order_number if p.order else "-",
            (p.gateway_payment_id or "-")[:22],
            (p.payment_method or "-").upper(),
            f"INR {float(p.amount or 0):.2f}",
            p.status.upper(),
            (p.webhook_status or "pending").upper(),
            (p.refund_id or "-")[:18],
            p.created_at.strftime("%Y-%m-%d") if p.created_at else "-",
        ])

    tbl = Table(table_data, repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    elements.append(tbl)
    doc.build(elements)
    return Response(
        buf.getvalue(),
        mimetype="application/pdf",
        headers={"Content-Disposition": "attachment; filename=nexacart-payments-report.pdf"},
    )


# -------------------------------------------------------------------------
# Customers, Coupons, Reviews, Messages, Content, Reports
# -------------------------------------------------------------------------
@admin_bp.route("/customers", methods=["GET", "POST"])
@admin_required
def customers():
    if request.method == "POST":
        uid = request.form.get("user_id", type=int)
        action = request.form.get("action")
        user = db.session.get(User, uid)
        if user:
            if action == "toggle_active":
                user.is_active = not user.is_active
                db.session.commit()
                flash(f"Updated active status for {user.email}.", "info")
            elif action == "set_role":
                role = request.form.get("role", "customer")
                if role in ("customer", "vip", "staff"):
                    user.role = role
                    db.session.commit()
                    flash(f"Updated role for {user.email} to {role}.", "success")
        return redirect(url_for("admin.customers"))

    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template("admin/customers.html", customers=all_users)


@admin_bp.route("/coupons", methods=["GET", "POST"])
@admin_required
def coupons():
    if request.method == "POST":
        action = request.form.get("action", "create")
        if action == "create":
            code = (request.form.get("code") or "").strip().upper()
            dtype = request.form.get("discount_type", "percentage")
            dval = request.form.get("discount_value", type=float) or 10.0
            min_ord = request.form.get("min_order_amount", type=float) or 0.0
            max_disc = request.form.get("max_discount_amount", type=float)
            limit = request.form.get("usage_limit", type=int)
            desc = (request.form.get("description") or "").strip()
            days = request.form.get("valid_days", type=int) or 90

            if code and not Coupon.query.filter(func.upper(Coupon.code) == code).first():
                now = datetime.now(timezone.utc).replace(tzinfo=None)
                db.session.add(Coupon(
                    code=code[:50],
                    description=desc[:255],
                    discount_type=dtype if dtype in ("percentage", "fixed") else "percentage",
                    discount_value=Decimal(f"{dval:.2f}"),
                    min_order_amount=Decimal(f"{min_ord:.2f}"),
                    max_discount_amount=Decimal(f"{max_disc:.2f}") if max_disc else None,
                    usage_limit=limit,
                    starts_at=now,
                    expires_at=now + timedelta(days=days),
                    is_active=True,
                ))
                db.session.commit()
                flash(f"Coupon {code} created.", "success")
            else:
                flash("Coupon code is empty or already exists.", "danger")
        elif action == "toggle":
            cid = request.form.get("coupon_id", type=int)
            c = db.session.get(Coupon, cid)
            if c:
                c.is_active = not c.is_active
                db.session.commit()
                flash(f"Coupon {c.code} status toggled.", "info")
        elif action == "delete":
            cid = request.form.get("coupon_id", type=int)
            c = db.session.get(Coupon, cid)
            if c:
                db.session.delete(c)
                db.session.commit()
                flash("Coupon deleted.", "info")
        return redirect(url_for("admin.coupons"))

    all_coupons = Coupon.query.order_by(Coupon.created_at.desc()).all()
    return render_template("admin/coupons.html", coupons=all_coupons)


@admin_bp.route("/reviews", methods=["GET", "POST"])
@admin_required
def reviews():
    if request.method == "POST":
        rid = request.form.get("review_id", type=int)
        action = request.form.get("action")
        rev = db.session.get(Review, rid)
        if rev:
            pid = rev.product_id
            if action == "toggle":
                rev.is_approved = not rev.is_approved
                db.session.commit()
            elif action == "delete":
                db.session.delete(rev)
                db.session.commit()
            refresh_product_rating(pid)
            flash("Review updated.", "info")
        return redirect(url_for("admin.reviews"))

    all_reviews = Review.query.order_by(Review.created_at.desc()).all()
    return render_template("admin/reviews.html", reviews=all_reviews)


@admin_bp.route("/messages", methods=["GET", "POST"])
@admin_required
def messages():
    if request.method == "POST":
        mid = request.form.get("message_id", type=int)
        reply = (request.form.get("admin_reply") or "").strip()
        status = request.form.get("status", "resolved")
        msg = db.session.get(ContactMessage, mid)
        if msg:
            msg.status = status
            if reply:
                msg.admin_reply = reply
                msg.replied_at = datetime.now(timezone.utc).replace(tzinfo=None)
                send_notification_email(
                    to_email=msg.email,
                    subject=f"Re: {msg.subject} | NexaCart Support",
                    body_text=f"Hello {msg.name},\n\n{reply}\n\nBest regards,\nNexaCart Customer Care",
                    user_id=msg.user_id,
                    notification_type="support_reply",
                )
            db.session.commit()
            flash("Message updated.", "success")
        return redirect(url_for("admin.messages"))

    all_msgs = ContactMessage.query.order_by(ContactMessage.created_at.desc()).all()
    return render_template("admin/messages.html", messages=all_msgs)


@admin_bp.route("/content", methods=["GET", "POST"])
@admin_required
def content():
    if request.method == "POST":
        key = (request.form.get("content_key") or "").strip()
        title = (request.form.get("title") or "").strip()
        body = (request.form.get("body") or "").strip()
        sc = SiteContent.query.filter_by(content_key=key).first()
        if sc and title and body:
            sc.title = title[:200]
            sc.body = body
            db.session.commit()
            flash(f"Updated website content '{key}'.", "success")
        return redirect(url_for("admin.content"))

    contents = SiteContent.query.order_by(SiteContent.content_key.asc()).all()
    return render_template("admin/content.html", contents=contents)


@admin_bp.route("/reports")
@admin_required
def reports():
    top_products = Product.query.order_by(Product.sales_count.desc()).limit(10).all()
    orders = Order.query.order_by(Order.created_at.desc()).all()
    gross_sales = sum(float(o.total_amount) for o in orders if o.status != "cancelled")
    avg_order = (gross_sales / len([o for o in orders if o.status != "cancelled"])) if orders else 0.0
    return render_template(
        "admin/reports.html",
        top_products=top_products,
        orders=orders,
        gross_sales=gross_sales,
        avg_order=avg_order,
    )


@admin_bp.route("/reports/export.csv")
@admin_required
def export_sales_csv():
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Order Number", "Customer", "Email", "Status", "Payment Status", "Method", "Subtotal", "Discount", "Shipping", "Tax", "Total", "Created At"])
    for o in Order.query.order_by(Order.created_at.desc()).all():
        writer.writerow([
            o.order_number,
            o.shipping_full_name,
            o.shipping_email,
            o.status,
            o.payment_status,
            o.payment_method,
            f"{float(o.subtotal):.2f}",
            f"{float(o.discount_amount):.2f}",
            f"{float(o.shipping_cost):.2f}",
            f"{float(o.tax_amount):.2f}",
            f"{float(o.total_amount):.2f}",
            o.created_at.isoformat() if o.created_at else "",
        ])
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=nexacart-sales-report.csv"},
    )
