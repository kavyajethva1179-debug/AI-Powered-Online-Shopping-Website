from datetime import datetime, timezone
from xml.sax.saxutils import escape
from flask import url_for

from app.models import Category, Product


def build_sitemap_xml() -> str:
    urls = []
    static_endpoints = [
        ("main.home", "daily", "1.0"),
        ("main.shop", "daily", "0.9"),
        ("main.about", "monthly", "0.6"),
        ("main.contact", "monthly", "0.6"),
        ("main.faq", "monthly", "0.6"),
        ("main.privacy", "yearly", "0.3"),
        ("main.terms", "yearly", "0.3"),
        ("main.returns_policy", "yearly", "0.3"),
    ]
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    for ep, freq, prio in static_endpoints:
        loc = escape(url_for(ep, _external=True))
        urls.append(f"<url><loc>{loc}</loc><lastmod>{today}</lastmod><changefreq>{freq}</changefreq><priority>{prio}</priority></url>")

    for cat in Category.query.filter_by(is_active=True).all():
        loc = escape(url_for("main.category_page", slug=cat.slug, _external=True))
        urls.append(f"<url><loc>{loc}</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq><priority>0.8</priority></url>")

    for prod in Product.query.filter_by(is_active=True).all():
        loc = escape(url_for("main.product_detail", slug=prod.slug, _external=True))
        lastmod = prod.updated_at.strftime("%Y-%m-%d") if prod.updated_at else today
        urls.append(f"<url><loc>{loc}</loc><lastmod>{lastmod}</lastmod><changefreq>weekly</changefreq><priority>0.8</priority></url>")

    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )
