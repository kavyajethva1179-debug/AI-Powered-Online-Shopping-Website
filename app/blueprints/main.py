from flask import Blueprint, Response, flash, redirect, render_template, request, session, url_for
from flask_login import current_user
from sqlalchemy import asc, desc

from app.extensions import db
from app.models import Category, ContactMessage, Product
from app.utils.ai_service import (
    get_frequently_bought_together,
    get_personalized_recommendations,
    smart_search_products,
)
from app.utils.email_service import send_notification_email
from app.utils.seo import build_sitemap_xml

main_bp = Blueprint("main", __name__)


def _apply_product_filters(query):
    q = (request.args.get("q") or "").strip()
    cat_slug = (request.args.get("category") or "").strip()
    min_price = request.args.get("min_price", type=float)
    max_price = request.args.get("max_price", type=float)
    in_stock = request.args.get("in_stock") == "1"
    on_sale = request.args.get("on_sale") == "1"
    sort = request.args.get("sort", "popular")

    smart_meta = None
    if q:
        ai_res = smart_search_products(q, limit=100)
        matched_ids = [p.id for p in ai_res["products"]]
        smart_meta = ai_res["interpreted"]
        if matched_ids:
            query = query.filter(Product.id.in_(matched_ids))
        else:
            query = query.filter(Product.id == -1)

    if cat_slug:
        cat = Category.query.filter_by(slug=cat_slug, is_active=True).first()
        if cat:
            query = query.filter(Product.category_id == cat.id)

    effective_expr = db.func.coalesce(Product.discount_price, Product.price)
    if min_price is not None:
        query = query.filter(effective_expr >= min_price)
    if max_price is not None:
        query = query.filter(effective_expr <= max_price)
    if in_stock:
        query = query.filter(Product.stock_quantity > 0)
    if on_sale:
        query = query.filter(Product.discount_price.isnot(None), Product.discount_price < Product.price)

    if sort == "price_asc":
        query = query.order_by(asc(effective_expr))
    elif sort == "price_desc":
        query = query.order_by(desc(effective_expr))
    elif sort == "newest":
        query = query.order_by(desc(Product.is_new_arrival), desc(Product.created_at))
    elif sort == "rating":
        query = query.order_by(desc(Product.rating_avg), desc(Product.review_count))
    else:  # popular
        query = query.order_by(desc(Product.sales_count), desc(Product.is_featured))

    return query, smart_meta


@main_bp.route("/")
def home():
    featured_products = (
        Product.query.filter_by(is_active=True, is_featured=True)
        .order_by(Product.sales_count.desc())
        .limit(8)
        .all()
    )
    bestsellers = (
        Product.query.filter_by(is_active=True, is_bestseller=True)
        .order_by(Product.sales_count.desc())
        .limit(4)
        .all()
    )
    new_arrivals = (
        Product.query.filter_by(is_active=True, is_new_arrival=True)
        .order_by(Product.created_at.desc())
        .limit(4)
        .all()
    )
    featured_categories = (
        Category.query.filter_by(is_active=True, is_featured=True)
        .order_by(Category.sort_order.asc())
        .limit(4)
        .all()
    )
    recent_ids = session.get("recently_viewed", [])
    personalized = get_personalized_recommendations(recent_ids, current_user, limit=4)
    recently_viewed = []
    if recent_ids:
        id_map = {p.id: p for p in Product.query.filter(Product.id.in_(recent_ids), Product.is_active == True).all()}
        recently_viewed = [id_map[pid] for pid in recent_ids if pid in id_map][:4]

    return render_template(
        "main/index.html",
        featured_products=featured_products,
        bestsellers=bestsellers,
        new_arrivals=new_arrivals,
        featured_categories=featured_categories,
        personalized_products=personalized,
        recently_viewed=recently_viewed,
    )


@main_bp.route("/shop")
def shop():
    page = request.args.get("page", 1, type=int)
    base_query = Product.query.filter_by(is_active=True)
    filtered_query, smart_meta = _apply_product_filters(base_query)
    pagination = filtered_query.paginate(page=page, per_page=12, error_out=False)
    categories = Category.query.filter_by(is_active=True).order_by(Category.sort_order.asc()).all()
    recent_ids = session.get("recently_viewed", [])
    recently_viewed = []
    if recent_ids:
        id_map = {p.id: p for p in Product.query.filter(Product.id.in_(recent_ids), Product.is_active == True).all()}
        recently_viewed = [id_map[pid] for pid in recent_ids if pid in id_map][:4]

    return render_template(
        "main/shop.html",
        products=pagination.items,
        pagination=pagination,
        categories=categories,
        smart_meta=smart_meta,
        recently_viewed=recently_viewed,
    )


@main_bp.route("/category/<slug>")
def category_page(slug):
    category = Category.query.filter_by(slug=slug, is_active=True).first_or_404()
    page = request.args.get("page", 1, type=int)
    base_query = Product.query.filter_by(is_active=True, category_id=category.id)
    filtered_query, smart_meta = _apply_product_filters(base_query)
    pagination = filtered_query.paginate(page=page, per_page=12, error_out=False)
    categories = Category.query.filter_by(is_active=True).order_by(Category.sort_order.asc()).all()
    return render_template(
        "main/category.html",
        category=category,
        products=pagination.items,
        pagination=pagination,
        categories=categories,
        smart_meta=smart_meta,
    )


@main_bp.route("/product/<slug>")
def product_detail(slug):
    product = Product.query.filter_by(slug=slug, is_active=True).first_or_404()
    product.views_count = (product.views_count or 0) + 1
    db.session.commit()

    # Record recently viewed in session
    recent = [pid for pid in session.get("recently_viewed", []) if pid != product.id]
    recent.insert(0, product.id)
    session["recently_viewed"] = recent[:8]

    related_products = (
        Product.query.filter(
            Product.is_active == True,
            Product.category_id == product.category_id,
            Product.id != product.id,
        )
        .order_by(Product.sales_count.desc())
        .limit(4)
        .all()
    )
    bought_together = get_frequently_bought_together(product, limit=3)
    reviews = product.reviews.filter_by(is_approved=True).order_by(db.text("created_at DESC")).all()

    return render_template(
        "main/product_detail.html",
        product=product,
        related_products=related_products,
        bought_together=bought_together,
        reviews=reviews,
    )


@main_bp.route("/about")
def about():
    return render_template("main/about.html")


@main_bp.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        email = (request.form.get("email") or "").strip()
        phone = (request.form.get("phone") or "").strip()
        subject = (request.form.get("subject") or "").strip()
        message = (request.form.get("message") or "").strip()

        if not name or not email or not subject or len(message) < 10:
            flash("Please fill in your name, email, subject, and a message of at least 10 characters.", "danger")
            return render_template("main/contact.html")

        msg = ContactMessage(
            user_id=current_user.id if current_user.is_authenticated else None,
            name=name[:120],
            email=email[:190],
            phone=phone[:30] if phone else None,
            subject=subject[:200],
            message=message,
            status="new",
        )
        db.session.add(msg)
        db.session.commit()

        send_notification_email(
            to_email=email,
            subject=f"Support Ticket Received: {subject}",
            body_text=f"Hi {name},\n\nWe received your message regarding '{subject}'. Our support team will reply within 24 hours.\n\nTicket ID: #{msg.id}",
            user_id=current_user.id if current_user.is_authenticated else None,
            notification_type="contact_confirmation",
        )
        flash("Thank you! Your message has been sent to our customer care team.", "success")
        return redirect(url_for("main.contact"))

    return render_template("main/contact.html")


@main_bp.route("/faq")
def faq():
    return render_template("main/faq.html")


@main_bp.route("/privacy-policy")
def privacy():
    return render_template("main/privacy.html")


@main_bp.route("/terms-and-conditions")
def terms():
    return render_template("main/terms.html")


@main_bp.route("/return-refund-policy")
def returns_policy():
    return render_template("main/returns.html")


@main_bp.route("/sitemap.xml")
def sitemap():
    return Response(build_sitemap_xml(), mimetype="application/xml")


@main_bp.route("/robots.txt")
def robots():
    lines = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /admin/",
        "Disallow: /checkout/",
        f"Sitemap: {url_for('main.sitemap', _external=True)}",
    ]
    return Response("\n".join(lines) + "\n", mimetype="text/plain")
