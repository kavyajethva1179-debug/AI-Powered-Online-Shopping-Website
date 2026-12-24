import json
import re
import urllib.request
from collections import Counter
from flask import current_app
from sqlalchemy import func, select

from app.extensions import db
from app.models import Category, OrderItem, Product

SYNONYM_MAP = {
    "headphones": ["audio", "earbuds", "anc", "wireless", "sound", "music"],
    "earbuds": ["audio", "headphones", "wireless", "bluetooth"],
    "laptop": ["workstation", "desk", "tech", "usb", "stand", "keyboard"],
    "keyboard": ["mechanical", "typing", "desk", "work", "wireless"],
    "watch": ["smartwatch", "fitness", "wearable", "tracker", "health"],
    "bag": ["backpack", "travel", "leather", "carry", "tote"],
    "backpack": ["bag", "travel", "laptop", "commute"],
    "coffee": ["espresso", "kettle", "kitchen", "brew", "home"],
    "lamp": ["light", "desk", "lighting", "led", "ambient"],
    "chair": ["ergonomic", "office", "seating", "desk"],
    "fitness": ["smartwatch", "yoga", "wellness", "bottle", "tracker"],
    "gift": ["featured", "bestseller", "luxury", "premium"],
    "cheap": ["budget", "affordable", "deal", "discount"],
    "discount": ["sale", "deal", "promo", "offer"],
}

CATEGORY_KEYWORDS = {
    "electronics": ["headphone", "earbud", "speaker", "keyboard", "mouse", "monitor", "charger", "usb", "webcam", "smart", "wireless", "bluetooth", "anc", "audio", "ssd", "laptop", "watch", "phone", "smartphone", "mobile", "5g"],
    "fashion": ["jacket", "coat", "trench", "sneaker", "shoe", "leather", "backpack", "bag", "tote", "sunglasses", "watch", "apparel", "wool", "cotton", "denim"],
    "home-living": ["lamp", "coffee", "espresso", "kettle", "chair", "desk", "diffuser", "blanket", "ceramic", "mug", "air purifier", "linen", "candle", "kitchen"],
    "beauty-personal-care": ["serum", "vitamin", "skincare", "beauty", "cosmetic", "hair", "dryer", "styler", "cream", "moisturizer", "cleanser", "grooming"],
    "fitness-wellness": ["yoga", "dumbbell", "bottle", "hydration", "massage", "gun", "mat", "fitness", "running", "recovery", "tracker", "sports"],
    "accessories": ["wallet", "case", "stand", "sleeve", "organizer", "strap", "cable", "travel", "pouch", "flask"],
}


def _serialize_mini_product(p: Product) -> dict:
    return {
        "id": p.id,
        "name": p.name,
        "slug": p.slug,
        "price": float(p.price),
        "effective_price": p.effective_price,
        "discount_percent": p.discount_percent,
        "image": p.primary_image,
        "category": p.category.name if p.category else "",
        "rating_avg": float(p.rating_avg or 0),
        "stock_quantity": p.stock_quantity,
    }


def smart_search_products(query: str, limit: int = 12) -> dict:
    """Intent-aware smart product search with synonym expansion and price intent parsing."""
    raw = (query or "").strip()
    if not raw:
        return {"products": [], "interpreted": "", "engine": "nexacart-semantic-search"}

    tokens = re.findall(r"[a-z0-9]+", raw.lower())

    # Parse natural language price constraints like "under 150", "below ₹200", or "under $200"
    max_price = None
    min_price = None
    under_match = re.search(r"(?:under|below|less than|<)\s*(?:₹|\$|rs\.?\s*|inr\s*)?(\d+(?:\.\d+)?)", raw.lower())
    over_match = re.search(r"(?:over|above|more than|>)\s*(?:₹|\$|rs\.?\s*|inr\s*)?(\d+(?:\.\d+)?)", raw.lower())
    if under_match:
        max_price = float(under_match.group(1))
    if over_match:
        min_price = float(over_match.group(1))

    expanded_tokens = set(tokens)
    for tok in tokens:
        for syn in SYNONYM_MAP.get(tok, []):
            expanded_tokens.add(syn)

    candidates = Product.query.filter_by(is_active=True).all()
    scored = []
    for p in candidates:
        price = p.effective_price
        if max_price is not None and price > max_price:
            continue
        if min_price is not None and price < min_price:
            continue

        haystack_title = p.name.lower()
        haystack_meta = " ".join([
            p.brand or "",
            p.tags or "",
            p.short_description or "",
            p.category.name if p.category else "",
        ]).lower()
        haystack_desc = (p.description or "").lower()

        score = 0.0
        for tok in tokens:
            if tok in ("under", "below", "over", "above", "for", "with", "and", "the", "a"):
                continue
            if tok in haystack_title:
                score += 6.0
            if tok in haystack_meta:
                score += 3.5
            if tok in haystack_desc:
                score += 1.5
        for syn in expanded_tokens - set(tokens):
            if syn in haystack_title:
                score += 2.5
            elif syn in haystack_meta:
                score += 1.5

        if "discount" in tokens or "sale" in tokens or "deal" in tokens:
            if p.discount_percent > 0:
                score += 4.0

        if score > 0 or (max_price is not None or min_price is not None):
            # Tie-breaker: popularity + rating
            score += float(p.rating_avg or 0) * 0.2 + min(p.sales_count, 100) * 0.02
            scored.append((score, p))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    sym = current_app.config.get("CURRENCY_SYMBOL", "₹")
    interpreted_parts = []
    if max_price is not None:
        interpreted_parts.append(f"max price {sym}{max_price:.0f}")
    if min_price is not None:
        interpreted_parts.append(f"min price {sym}{min_price:.0f}")
    if expanded_tokens - set(tokens):
        interpreted_parts.append("expanded matching terms")

    return {
        "products": [item[1] for item in scored[:limit]],
        "interpreted": ", ".join(interpreted_parts) if interpreted_parts else "direct & semantic relevance",
        "engine": "nexacart-semantic-search",
    }


def get_frequently_bought_together(product: Product, limit: int = 3) -> list:
    """Co-occurrence in past orders, enriched with complementary products in other/same categories."""
    order_ids_subq = select(OrderItem.order_id).where(OrderItem.product_id == product.id)
    co_rows = (
        db.session.query(OrderItem.product_id, func.count(OrderItem.id).label("freq"))
        .filter(OrderItem.order_id.in_(order_ids_subq), OrderItem.product_id != product.id, OrderItem.product_id.isnot(None))
        .group_by(OrderItem.product_id)
        .order_by(func.count(OrderItem.id).desc())
        .limit(limit)
        .all()
    )
    ids = [r[0] for r in co_rows]
    products = []
    if ids:
        products = Product.query.filter(Product.id.in_(ids), Product.is_active == True, Product.stock_quantity > 0).all()

    if len(products) < limit:
        existing_ids = {p.id for p in products} | {product.id}
        fallback = (
            Product.query.filter(
                Product.is_active == True,
                Product.stock_quantity > 0,
                ~Product.id.in_(existing_ids),
            )
            .order_by(Product.category_id != product.category_id, Product.sales_count.desc())
            .limit(limit - len(products))
            .all()
        )
        products.extend(fallback)

    return products[:limit]


def get_personalized_recommendations(recently_viewed_ids: list[int] | None = None, user=None, limit: int = 4) -> list:
    """Recommend products using recently viewed history, past orders, and top-rated bestsellers."""
    viewed_ids = [int(i) for i in (recently_viewed_ids or []) if str(i).isdigit()]
    preferred_cats = Counter()

    if viewed_ids:
        viewed_products = Product.query.filter(Product.id.in_(viewed_ids)).all()
        for vp in viewed_products:
            preferred_cats[vp.category_id] += 2

    if user and getattr(user, "is_authenticated", False):
        ordered_cats = (
            db.session.query(Product.category_id)
            .join(OrderItem, OrderItem.product_id == Product.id)
            .join(OrderItem.order)
            .filter_by(user_id=user.id)
            .all()
        )
        for (cid,) in ordered_cats:
            preferred_cats[cid] += 3

    query = Product.query.filter(Product.is_active == True, Product.stock_quantity > 0)
    if viewed_ids:
        query = query.filter(~Product.id.in_(viewed_ids))

    candidates = query.all()
    scored = []
    for p in candidates:
        score = preferred_cats.get(p.category_id, 0) * 5.0
        score += float(p.rating_avg or 0) * 1.5
        score += (2.0 if p.is_featured else 0.0) + (1.5 if p.is_bestseller else 0.0)
        score += min(p.sales_count, 100) * 0.05
        scored.append((score, p))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [x[1] for x in scored[:limit]]


def suggest_product_category(name: str, description: str = "") -> dict:
    """Intelligent product categorization based on title and description."""
    text = f"{name} {description}".lower()
    categories = Category.query.filter_by(is_active=True).all()
    best_cat = None
    best_score = -1
    matched_tags = []

    for cat in categories:
        score = 0
        slug_key = cat.slug.lower()
        keywords = CATEGORY_KEYWORDS.get(slug_key, []) + re.findall(r"[a-z]+", cat.name.lower())
        for kw in keywords:
            if kw in text:
                score += 2
                matched_tags.append(kw)
        if score > best_score:
            best_score = score
            best_cat = cat

    if not best_cat and categories:
        best_cat = categories[0]

    return {
        "category_id": best_cat.id if best_cat else None,
        "category_name": best_cat.name if best_cat else "General",
        "confidence": min(0.96, 0.55 + best_score * 0.08) if best_score > 0 else 0.45,
        "suggested_tags": ", ".join(sorted(set(matched_tags))[:6]),
    }


def _call_gemini_assistant(message: str, catalog_summary: str) -> str | None:
    api_key = (current_app.config.get("GEMINI_API_KEY") or "").strip()
    if not api_key:
        return None

    model = current_app.config.get("GEMINI_MODEL", "gemini-2.5-flash")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    sym = current_app.config.get("CURRENCY_SYMBOL", "₹")
    system_text = (
        f"You are NexaCart AI Shopping Assistant, a concise, helpful e-commerce concierge. "
        f"Recommend only from the provided catalog items, cite exact prices in {sym} (INR), and mention shipping is free over {sym}100 "
        f"or promo codes like WELCOME10 / SAVE20 when helpful.\n\nCatalog:\n" + catalog_summary
    )
    payload = {
        "contents": [{"role": "user", "parts": [{"text": f"{system_text}\n\nCustomer question: {message}"}]}],
        "generationConfig": {"temperature": 0.4, "maxOutputTokens": 320},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            candidates = data.get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                if parts:
                    return parts[0].get("text", "").strip()
    except Exception as exc:
        current_app.logger.debug(f"Gemini fallback triggered: {exc}")
    return None


def ai_shopping_assistant(message: str, cart_count: int = 0) -> dict:
    """AI Shopping Assistant with live Gemini support + rich local catalog fallback."""
    text = (message or "").strip()
    if not text:
        return {
            "reply": "Hi! Ask me for product recommendations, gift ideas, items under a budget, shipping info, or coupon codes.",
            "products": [],
            "mode": "nexacart-local-ai",
        }

    low = text.lower()

    # Check if Gemini API is configured
    sym = current_app.config.get("CURRENCY_SYMBOL", "₹")
    top_products = Product.query.filter_by(is_active=True).order_by(Product.sales_count.desc()).limit(16).all()
    catalog_summary = "\n".join(
        f"- {p.name} ({sym}{p.effective_price:.2f}, Category: {p.category.name if p.category else 'General'}, Stock: {p.stock_quantity})"
        for p in top_products
    )

    search_res = smart_search_products(text, limit=3)
    matched_products = search_res["products"]

    gemini_reply = _call_gemini_assistant(text, catalog_summary)
    if gemini_reply:
        return {
            "reply": gemini_reply,
            "products": [_serialize_mini_product(p) for p in matched_products],
            "mode": "gemini-api",
        }

    # Intelligent deterministic local assistant fallback
    if any(w in low for w in ("coupon", "promo", "discount", "code", "deal")):
        deals = Product.query.filter(Product.is_active == True, Product.discount_price.isnot(None)).limit(3).all()
        return {
            "reply": f"You can apply code WELCOME10 for 10% off any order, or SAVE20 for 20% off orders over {sym}150 (up to {sym}60 savings). Free shipping also activates automatically above {sym}100!",
            "products": [_serialize_mini_product(p) for p in deals],
            "mode": "nexacart-local-ai",
        }

    if any(w in low for w in ("ship", "delivery", "return", "refund", "track")):
        return {
            "reply": f"Orders over {sym}100 ship free; otherwise standard shipping is {sym}12. Most orders arrive in 3-5 business days, and you can track any order live on the Track Order page or request a return within 30 days.",
            "products": [],
            "mode": "nexacart-local-ai",
        }

    if matched_products:
        names = ", ".join(f"{p.name} ({sym}{p.effective_price:.2f})" for p in matched_products)
        reply = f"Here are our best matches for \"{text}\": {names}. Click any item below to view specs, reviews, or add it directly to your bag."
        return {
            "reply": reply,
            "products": [_serialize_mini_product(p) for p in matched_products],
            "mode": "nexacart-local-ai",
        }

    bestsellers = Product.query.filter_by(is_active=True, is_bestseller=True).limit(3).all()
    return {
        "reply": f"I'm your NexaCart shopping concierge (currently {cart_count} item(s) in your bag). Tell me what you're looking for — e.g. 'wireless headphones under {sym}200', 'home office', or 'promo codes' — or explore our top bestsellers below:",
        "products": [_serialize_mini_product(p) for p in bestsellers],
        "mode": "nexacart-local-ai",
    }
