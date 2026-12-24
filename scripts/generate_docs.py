"""Generate Project Architecture Diagrams, Formal 20-25 Page Project Report (PDF + DOCX), and PowerPoint Presentation (PPTX)."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
DIAG_DIR = DOCS_DIR / "diagrams"
IMG_DIR = ROOT / "app" / "static" / "img"


def _font(size: int, bold: bool = False):
    candidates = (
        ["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]
        if bold
        else ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"]
    )
    for name in candidates:
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            continue
    return ImageFont.load_default()


def _draw_box(draw: ImageDraw.ImageDraw, xy, title: str, lines: list[str], fill, border, title_color, text_color):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=18, fill=fill, outline=border, width=3)
    f_title = _font(20, bold=True)
    f_body = _font(16, bold=False)
    draw.text((x1 + 20, y1 + 16), title, fill=title_color, font=f_title)
    draw.line([(x1 + 18, y1 + 50), (x2 - 18, y1 + 50)], fill=border, width=2)
    y = y1 + 64
    for ln in lines:
        draw.text((x1 + 20, y), ln, fill=text_color, font=f_body)
        y += 26


def generate_diagrams() -> dict[str, Path]:
    DIAG_DIR.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}

    # 1. System Architecture Diagram
    arch_path = DIAG_DIR / "system_architecture.png"
    img = Image.new("RGB", (1400, 780), "#F8FAFC")
    d = ImageDraw.Draw(img)
    d.text((48, 28), "NEXACART - 3-TIER SYSTEM ARCHITECTURE", fill="#0F172A", font=_font(28, bold=True))

    _draw_box(
        d, (48, 95, 430, 690), "1. Presentation Tier (Frontend)",
        [
            "• HTML5 Semantic Markup",
            "• CSS3 + Custom Design Tokens",
            "• Bootstrap 5.3 Responsive Grid",
            "• JavaScript ES6+ & Fetch API",
            "• Live Search Suggestions UI",
            "• Floating AI Shopping Concierge",
            "• Chart.js 4.4 Admin Analytics",
            "• Mobile-First Offcanvas Drawer",
            "",
            "Security & UX:",
            "• CSRF Meta Token Headers",
            "• :user-invalid ARIA Validation",
            "• Lazy Loading & LCP Priority",
        ],
        fill="#FFFFFF", border="#0F172A", title_color="#0F172A", text_color="#334155"
    )

    _draw_box(
        d, (495, 95, 915, 690), "2. Application Tier (Flask MVC)",
        [
            "• Python 3.13 + Flask 3.1 Factory",
            "• Blueprints:",
            "   - main (Storefront & SEO)",
            "   - auth (Login, Reset, Profile)",
            "   - cart (Cart, Wishlist, Coupons)",
            "   - checkout (Orders & Sandbox)",
            "   - orders (History & Tracking)",
            "   - api (AI Chat, Search, Reviews)",
            "   - admin (Dashboard & CRUD)",
            "",
            "Middleware & Services:",
            "• PBKDF2-SHA256 Password Hash",
            "• Flask-WTF CSRF & ProxyFix",
            "• AI Engine (Gemini + Local)",
        ],
        fill="#0F172A", border="#F59E0B", title_color="#FCD34D", text_color="#E2E8F0"
    )

    _draw_box(
        d, (980, 95, 1352, 415), "3. Data Tier (MySQL 8.0)",
        [
            "• SQLAlchemy 2.0 ORM + PyMySQL",
            "• 20 Relational Tables",
            "• Foreign Keys & Check Rules",
            "• FULLTEXT Search Index",
            "• SQLite Fallback for Dev",
        ],
        fill="#FFFFFF", border="#059669", title_color="#065F46", text_color="#334155"
    )

    _draw_box(
        d, (980, 450, 1352, 690), "4. External & Sandbox Services",
        [
            "• Sandbox Payment Gateway",
            "  (Card, UPI, Wallet, COD)",
            "• SMTP Email + Outbox Logs",
            "• Google Gemini AI (Optional)",
            "• WhatsApp & Google Maps",
        ],
        fill="#FFFBEB", border="#D97706", title_color="#92400E", text_color="#451A03"
    )

    for y in (260, 460):
        d.line([(432, y), (493, y)], fill="#D97706", width=5)
        d.polygon([(495, y), (480, y - 9), (480, y + 9)], fill="#D97706")
    d.line([(917, 250), (978, 250)], fill="#059669", width=5)
    d.polygon([(980, 250), (965, 241), (965, 259)], fill="#059669")
    d.line([(917, 560), (978, 560)], fill="#D97706", width=5)
    d.polygon([(980, 560), (965, 551), (965, 569)], fill="#D97706")

    img.save(arch_path, "PNG", optimize=True)
    paths["arch"] = arch_path

    # 2. Database ER Overview Diagram
    er_path = DIAG_DIR / "er_overview.png"
    er = Image.new("RGB", (1400, 780), "#F8FAFC")
    ed = ImageDraw.Draw(er)
    ed.text((48, 28), "NEXACART - RELATIONAL DATABASE DESIGN (20 TABLES)", fill="#0F172A", font=_font(27, bold=True))

    _draw_box(
        ed, (48, 95, 450, 395), "Identity & Access",
        [
            "• users (id, email, password_hash, role)",
            "• admins (id, user_id, username, role)",
            "• addresses (id, user_id, city, postal)",
            "• password_reset_tokens (token_hash)",
            "• notifications (user_id, title, channel)",
        ],
        fill="#FFFFFF", border="#1E293B", title_color="#0F172A", text_color="#334155"
    )
    _draw_box(
        ed, (495, 95, 905, 395), "Catalog & Merchandising",
        [
            "• categories (id, name, slug, parent_id)",
            "• products (id, category_id, sku, price)",
            "  - discount_price, stock_quantity",
            "  - rating_avg, sales_count, specs JSON",
            "• product_images (product_id, is_primary)",
            "• reviews (product_id, user_id, rating)",
        ],
        fill="#FFFFFF", border="#D97706", title_color="#92400E", text_color="#334155"
    )
    _draw_box(
        ed, (950, 95, 1352, 395), "Shopping & Promotions",
        [
            "• carts (id, user_id, session_token)",
            "• cart_items (cart_id, product_id, qty)",
            "• wishlists (id, user_id, session_token)",
            "• wishlist_items (wishlist_id, product_id)",
            "• coupons (code, discount_type, value)",
        ],
        fill="#FFFFFF", border="#2563EB", title_color="#1E3A8A", text_color="#334155"
    )
    _draw_box(
        ed, (48, 440, 680, 725), "Order Fulfillment & Tokenized Payments",
        [
            "• orders (order_number, user_id, status, subtotal, tax, total)",
            "• order_items (order_id, product_id, sku, quantity, unit_price)",
            "• payments (order_id, transaction_id, gateway, card_brand, card_last4)",
            "• order_tracking_events (order_id, status, location, description)",
        ],
        fill="#0F172A", border="#F59E0B", title_color="#FCD34D", text_color="#F1F5F9"
    )
    _draw_box(
        ed, (725, 440, 1352, 725), "Support & CMS Content",
        [
            "• contact_messages (user_id, subject, message, status, admin_reply)",
            "• site_contents (content_key, title, body, metadata_json)",
            "",
            "Security Constraints:",
            "• Strict Foreign Keys (CASCADE / RESTRICT / SET NULL)",
            "• CHECK (price >= 0), CHECK (stock >= 0), CHECK (rating 1..5)",
        ],
        fill="#FFFFFF", border="#059669", title_color="#065F46", text_color="#334155"
    )
    er.save(er_path, "PNG", optimize=True)
    paths["er"] = er_path

    # 3. Checkout & Order Lifecycle Diagram
    flow_path = DIAG_DIR / "checkout_flow.png"
    fl = Image.new("RGB", (1400, 400), "#0F172A")
    fd = ImageDraw.Draw(fl)
    fd.text((48, 28), "END-TO-END CHECKOUT, PAYMENT SANDBOX & ORDER WORKFLOW", fill="#FCD34D", font=_font(26, bold=True))

    steps = [
        ("1. Cart & Promo", ["AJAX add/qty", "Coupon validation", "Shipping & 8% tax"]),
        ("2. Checkout", ["Saved address", "Billing toggle", "Stock check"]),
        ("3. Sandbox Pay", ["Card / UPI / COD", "No raw card stored", "Failure & retry"]),
        ("4. Confirmation", ["Stock deducted", "Email + Notif log", "Order ID issued"]),
        ("5. Fulfillment", ["Admin status", "Live tracking", "Cancel / Return"]),
    ]
    x = 48
    for idx, (st_title, st_lines) in enumerate(steps):
        _draw_box(
            fd, (x, 96, x + 235, 340), st_title, st_lines,
            fill="#1E293B", border="#F59E0B", title_color="#FCD34D", text_color="#E2E8F0"
        )
        if idx < len(steps) - 1:
            fd.line([(x + 237, 218), (x + 265, 218)], fill="#F59E0B", width=4)
            fd.polygon([(x + 267, 218), (x + 255, 210), (x + 255, 226)], fill="#F59E0B")
        x += 268

    fl.save(flow_path, "PNG", optimize=True)
    paths["flow"] = flow_path
    return paths


def _make_table(data: list[list[str]], col_widths: list[float], header_bg, alt_bg, border_color, font_size: int = 8.8):
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.platypus import Paragraph, Table, TableStyle

    styles = getSampleStyleSheet()
    p_hdr = ParagraphStyle("TH", parent=styles["Normal"], fontSize=font_size, leading=font_size + 3, textColor=colors.white, fontName="Helvetica-Bold")
    p_cell = ParagraphStyle("TD", parent=styles["Normal"], fontSize=font_size, leading=font_size + 3, textColor=colors.HexColor("#1E293B"))

    wrapped = []
    for r_idx, row in enumerate(data):
        style_use = p_hdr if r_idx == 0 else p_cell
        wrapped.append([Paragraph(str(cell), style_use) for cell in row])

    tbl = Table(wrapped, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, alt_bg]),
        ("GRID", (0, 0), (-1, -1), 0.5, border_color),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    return tbl


def build_report_pdf(diagrams: dict[str, Path]) -> tuple[Path, int]:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.pdfgen import canvas
    from reportlab.platypus import (
        Image as RLImage,
        PageBreak,
        Paragraph,
        SimpleDocTemplate,
        Spacer,
    )

    page_tracker = {"count": 0}

    class NumberedCanvas(canvas.Canvas):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._saved_page_states = []

        def showPage(self):
            self._saved_page_states.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            total_pages = len(self._saved_page_states)
            page_tracker["count"] = total_pages
            for state in self._saved_page_states:
                self.__dict__.update(state)
                self._draw_chrome(total_pages)
                super().showPage()
            super().save()

        def _draw_chrome(self, total_pages: int):
            pnum = self._pageNumber
            if pnum == 1:
                return
            w, h = A4
            self.saveState()
            # Header rule
            self.setStrokeColor(colors.HexColor("#E2E8F0"))
            self.setLineWidth(0.7)
            self.line(0.7 * inch, h - 0.55 * inch, w - 0.7 * inch, h - 0.55 * inch)
            self.setFont("Helvetica-Bold", 8.5)
            self.setFillColor(colors.HexColor("#0F172A"))
            self.drawString(0.7 * inch, h - 0.45 * inch, "NEXACART — PROJECT REPORT")
            self.setFont("Helvetica", 8.5)
            self.setFillColor(colors.HexColor("#64748B"))
            self.drawRightString(w - 0.7 * inch, h - 0.45 * inch, "Full-Stack E-Commerce Platform")

            # Footer rule & page numbering
            self.line(0.7 * inch, 0.55 * inch, w - 0.7 * inch, 0.55 * inch)
            self.drawString(0.7 * inch, 0.38 * inch, "Python Flask • MySQL 8.0 • Bootstrap 5 • AI Concierge")
            self.setFont("Helvetica-Bold", 8.5)
            self.setFillColor(colors.HexColor("#0F172A"))
            self.drawRightString(w - 0.7 * inch, 0.38 * inch, f"Page {pnum} of {total_pages}")
            self.restoreState()

    out_pdf = DOCS_DIR / "NexaCart_Project_Report.pdf"
    doc = SimpleDocTemplate(
        str(out_pdf),
        pagesize=A4,
        leftMargin=0.7 * inch,
        rightMargin=0.7 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
        title="NexaCart — Full-Stack E-Commerce Project Report",
        author="NexaCart Engineering",
    )

    styles = getSampleStyleSheet()
    navy = colors.HexColor("#0F172A")
    gold = colors.HexColor("#D97706")
    slate = colors.HexColor("#334155")
    light_bg = colors.HexColor("#F8FAFC")
    border_c = colors.HexColor("#CBD5E1")

    s_cover_tag = ParagraphStyle("CoverTag", parent=styles["Normal"], fontSize=11, textColor=gold, alignment=TA_CENTER, fontName="Helvetica-Bold", spaceAfter=10)
    s_cover_title = ParagraphStyle("CoverTitle", parent=styles["Title"], fontSize=26, leading=32, textColor=navy, alignment=TA_CENTER, fontName="Helvetica-Bold", spaceAfter=10)
    s_cover_sub = ParagraphStyle("CoverSub", parent=styles["Normal"], fontSize=12.5, leading=18, textColor=slate, alignment=TA_CENTER, spaceAfter=18)
    s_h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=15.5, leading=20, textColor=navy, fontName="Helvetica-Bold", spaceBefore=10, spaceAfter=8)
    s_h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=12, leading=16, textColor=gold, fontName="Helvetica-Bold", spaceBefore=10, spaceAfter=5)
    s_body = ParagraphStyle("Body", parent=styles["Normal"], fontSize=10.3, leading=15.2, textColor=slate, alignment=TA_JUSTIFY, spaceAfter=7)
    s_bullet = ParagraphStyle("Bullet", parent=s_body, leftIndent=16, firstLineIndent=-10, spaceAfter=5)
    s_code = ParagraphStyle("Code", parent=styles["Normal"], fontName="Courier", fontSize=8.8, leading=12.5, textColor=navy, backColor=light_bg, leftIndent=10, rightIndent=10, spaceBefore=4, spaceAfter=8)

    story = []

    # ------------------------------------------------------------------
    # PAGE 1: COVER PAGE
    # ------------------------------------------------------------------
    story.append(Spacer(1, 0.45 * inch))
    story.append(Paragraph("ACADEMIC & INDUSTRY SOFTWARE ENGINEERING PROJECT REPORT", s_cover_tag))
    story.append(Paragraph("NEXACART:<br/>Advanced Full-Stack E-Commerce Shopping Website", s_cover_title))
    story.append(Paragraph(
        "Complete Multi-Tier Retail Platform Engineered with Python Flask, MySQL 8.0, Bootstrap 5, "
        "Chart.js Analytics, Sandbox Payment Gateway, Email Notifications, and AI Shopping Assistance",
        s_cover_sub,
    ))
    hero_img = IMG_DIR / "hero-banner.png"
    if hero_img.exists():
        story.append(RLImage(str(hero_img), width=6.5 * inch, height=3.65 * inch))
        story.append(Spacer(1, 0.25 * inch))

    story.append(_make_table([
        ["Project Title", "NexaCart — Full-Stack E-Commerce Shopping Platform"],
        ["Application Type", "Dynamic Web Application (Customer Storefront + REST API + Admin Console)"],
        ["Backend Stack", "Python 3.13, Flask 3.1, SQLAlchemy 2.0, Flask-Login, Flask-WTF, Gunicorn"],
        ["Frontend Stack", "HTML5, CSS3, JavaScript ES6+, Bootstrap 5.3, AJAX Fetch API, Chart.js 4.4"],
        ["Database System", "MySQL 8.0 (20 Normalized Tables) + Zero-Config SQLite Local Preview Fallback"],
        ["Quality Assurance", "15/15 Automated Pytest Integration Tests Passing + Health Diagnostics"],
        ["Submitted By", "Student Name: _________________________   Enrollment / Roll No: _______________"],
        ["Institution / Guide", "Department / College: ___________________   Project Guide: ____________________"],
    ], [1.85 * inch, 4.95 * inch], navy, light_bg, border_c, font_size=9.2))
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # PAGE 2: DECLARATION, CERTIFICATE & TABLE OF CONTENTS
    # ------------------------------------------------------------------
    story.append(Paragraph("Certificate & Declaration", s_h1))
    story.append(Paragraph(
        "This is to certify that the project titled <b>\"NexaCart — Advanced Full-Stack E-Commerce Shopping Website\"</b> "
        "is an original software engineering implementation built using Python Flask, MySQL 8.0, Bootstrap 5, and modern "
        "web standards. All functional modules—including user authentication, catalog management, shopping cart calculations, "
        "sandbox payment processing, order tracking, AI-powered recommendations, and administrative analytics—have been "
        "implemented and verified through automated integration testing.",
        s_body,
    ))
    story.append(Spacer(1, 0.15 * inch))
    story.append(_make_table([
        ["Student Signature", "Project Guide Signature", "Head of Department"],
        ["\n_______________________\nDate: December 2026", "\n_______________________\nDate: December 2026", "\n_______________________\nDate: December 2026"],
    ], [2.25 * inch, 2.25 * inch, 2.3 * inch], navy, light_bg, border_c, font_size=9.2))
    story.append(Spacer(1, 0.25 * inch))

    story.append(Paragraph("Table of Contents", s_h1))
    toc_rows = [
        ["Chapter", "Title & Scope", "Focus Area"],
        ["Chapter 1", "Abstract & Executive Summary", "Platform overview, architecture summary, key deliverables"],
        ["Chapter 2", "Introduction, Problem Statement & Feasibility", "Market gaps, objectives, existing vs proposed comparison"],
        ["Chapter 3", "Software Requirements & Technology Stack", "Hardware/software specs, frontend, backend, DB, AI"],
        ["Chapter 4", "System Architecture & Project Directory Structure", "3-Tier architecture diagram, 7 blueprints, service layer"],
        ["Chapter 5", "MySQL Database Design & Data Dictionary", "ER diagram & schema breakdown of all 20 relational tables"],
        ["Chapter 6", "Customer Storefront, Cart & Checkout Workflow", "18 customer pages, pricing math, sandbox payment flow"],
        ["Chapter 7", "Admin Dashboard, Analytics & AI Capabilities", "KPIs, Chart.js, CRUD suite, AI search & shopping concierge"],
        ["Chapter 8", "Security, SEO, Performance & REST API Reference", "PBKDF2, CSRF, SQLi/XSS defenses, sitemap, API endpoints"],
        ["Chapter 9", "Testing, Verification & Production Deployment", "15 pytest integration tests, health check, Docker & Render"],
        ["Chapter 10", "Conclusion, Future Scope & Technical References", "Project outcomes, roadmap, official documentation"],
        ["Appendix A", "UI/UX Design System & Client JS Modules", "Design tokens, responsive breakpoints, validation UX"],
        ["Appendix B", "Core Workflows & Sandbox State Machines", "Guest cart merge, reset tokens, Card/UPI/Wallet/COD rules"],
        ["Appendix C", "Seeded Product Catalog & Promo Codes", "All 16 SKUs, pricing, stock levels, WELCOME10/SAVE20/FLAT25"],
        ["Appendix D", "Environment Variables, Setup & Troubleshooting", ".env reference, setup commands, common fixes"],
        ["Appendix E", "User Manual & Demo Walkthrough", "Viva & QA evaluation script + demo credentials"],
    ]
    story.append(_make_table(toc_rows, [1.05 * inch, 2.85 * inch, 2.9 * inch], navy, light_bg, border_c, font_size=9.0))
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # PAGE 3: CHAPTER 1 — ABSTRACT & EXECUTIVE SUMMARY
    # ------------------------------------------------------------------
    story.append(Paragraph("Chapter 1: Abstract & Executive Summary", s_h1))
    story.append(Paragraph(
        "Digital commerce demands far more than static product grids. Modern shoppers expect instant search feedback, "
        "transparent pricing and tax breakdowns, reliable account security, persistent wishlists, frictionless checkout, "
        "and real-time shipment visibility across desktop and mobile viewports. Simultaneously, store operators require "
        "centralized visibility into revenue trends, inventory thresholds, order fulfillment states, customer inquiries, "
        "and promotional campaigns.",
        s_body,
    ))
    story.append(Paragraph(
        "<b>NexaCart</b> addresses both perspectives through a cohesive, production-ready full-stack web "
        "application. The storefront is crafted with HTML5, CSS3, Bootstrap 5.3, and vanilla ES6+ JavaScript communicating "
        "with Python Flask REST endpoints over Fetch API. All catalog items, user credentials, cart states, orders, "
        "tokenized payment records, reviews, support tickets, and CMS content blocks are persisted in a normalized "
        "MySQL 8.0 relational database defined in <b>database/schema.sql</b> and mapped via SQLAlchemy 2.0 ORM models.",
        s_body,
    ))
    story.append(Paragraph("Key Project Highlights", s_h2))
    highlights = [
        "<b>Full-Stack Persistence:</b> Zero hardcoded frontend product arrays—all 16 seeded products, 5 departments, 32 images, coupons, and reviews are served dynamically from the database.",
        "<b>Complete Customer Lifecycle:</b> 18+ customer-facing views covering home, shop filtering, category hubs, product details, wishlist, cart, checkout, sandbox payment gateway, order tracking, profile, and legal policies.",
        "<b>Verified Financial Engine:</b> Server-side computation for unit discounts, percentage/fixed promo codes (WELCOME10, SAVE20, FLAT25), free shipping threshold ($100), $12 flat shipping below $100, and 8% sales tax.",
        "<b>Sandbox Payment Isolation:</b> Supports Card, UPI, Digital Wallet, and Cash on Delivery (COD) with simulated decline testing (...0002) while strictly never persisting raw card numbers or CVV codes.",
        "<b>Executive Admin Console:</b> Protected /admin portal featuring 7 real-time KPIs, 3 Chart.js visualizations, full CRUD management, inline stock threshold updates, return/refund handling, CMS copy editing, and CSV report downloads.",
        "<b>AI-Powered Shopping Intelligence:</b> Includes smart natural-language search, 'Frequently Bought Together' co-occurrence pairings, personalized suggestions, a floating AI Concierge chat widget, and Admin auto-categorization.",
    ]
    for h in highlights:
        story.append(Paragraph(f"• {h}", s_bullet))
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # PAGES 4-5: CHAPTER 2 — INTRODUCTION, PROBLEM STATEMENT & FEASIBILITY
    # ------------------------------------------------------------------
    story.append(Paragraph("Chapter 2: Introduction, Problem Statement & Objectives", s_h1))
    story.append(Paragraph("2.1 Background & Motivation", s_h2))
    story.append(Paragraph(
        "Many academic and entry-level e-commerce prototypes suffer from architectural shortcuts: products are stored "
        "in static JSON files, prices and totals are trusted from client-side JavaScript, passwords are saved unhashed, "
        "admin panels are either omitted or share unguarded customer routes, and payment failures are left unhandled. "
        "NexaCart was architected from the ground up to eliminate these flaws and model a real commercial architecture.",
        s_body,
    ))
    story.append(Paragraph("2.2 Problem Statement", s_h2))
    story.append(Paragraph(
        "Design and implement a secure, scalable, mobile-responsive e-commerce shopping system that unifies: "
        "(1) a fast, accessible customer storefront with multi-criteria discovery; (2) tamper-resistant server-side cart, "
        "coupon, shipping, and tax math; (3) safe sandbox payment simulation with success/failure state recovery; "
        "(4) end-to-end order tracking, cancellation, and return/refund workflows; (5) AI-assisted product discovery; "
        "and (6) a data-driven Admin Dashboard backed by a normalized MySQL relational schema.",
        s_body,
    ))
    story.append(Paragraph("2.3 Existing Demo Limitations vs. NexaCart", s_h2))
    story.append(_make_table([
        ["Dimension", "Typical Static / Basic Demo", "NexaCart Implementation"],
        ["Catalog Data", "Hardcoded HTML or client JSON arrays", "Normalized MySQL 8.0 tables (categories, products, product_images)"],
        ["Cart & Pricing", "Client-side localStorage, easily tampered", "Server-persisted carts/cart_items with authoritative tax & coupon rules"],
        ["Authentication", "Plaintext passwords or missing reset flow", "PBKDF2-SHA256 salted hashes, SHA-256 1h reset tokens, RBAC"],
        ["Payments", "Fake 'Order Placed' button with no gateway", "Sandbox Gateway (Card/UPI/Wallet/COD), decline test, failure retry"],
        ["Admin Panel", "Missing or static mock numbers", "Dedicated /admin auth, 7 live KPIs, 3 Chart.js charts, full CRUD, CSV"],
        ["Search & AI", "Basic SQL LIKE substring match", "Smart budget parser ('under $200'), synonym expansion, AI Concierge"],
    ], [1.2 * inch, 2.5 * inch, 3.1 * inch], navy, light_bg, border_c, font_size=8.8))
    story.append(Spacer(1, 0.15 * inch))

    story.append(Paragraph("2.4 Feasibility Analysis", s_h2))
    feasibility = [
        "<b>Technical Feasibility:</b> Built on battle-tested open-source Python (Flask, SQLAlchemy) and MySQL 8.0 tooling. Runs seamlessly on Windows/Linux development hosts as well as containerized cloud infrastructure (Docker, Render, Railway).",
        "<b>Operational Feasibility:</b> Customers interact with a clean, familiar shopping UI featuring clear validation, live search suggestions, and order tracking. Store administrators manage inventory, orders, and content without touching code or SQL.",
        "<b>Economic Feasibility:</b> Uses zero-license-cost open-source software (Python, Flask, Bootstrap 5, Chart.js, MySQL) and supports optional free-tier deployment blueprints and local AI fallback when external API keys are not provisioned.",
    ]
    for f in feasibility:
        story.append(Paragraph(f"• {f}", s_bullet))
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # PAGES 6-7: CHAPTER 3 — REQUIREMENTS & TECHNOLOGY STACK
    # ------------------------------------------------------------------
    story.append(Paragraph("Chapter 3: Software Requirements & Technology Stack", s_h1))
    story.append(Paragraph("3.1 Hardware & Software Requirements", s_h2))
    story.append(_make_table([
        ["Category", "Development / Local Requirement", "Production Hosting Requirement"],
        ["Processor / RAM", "Dual-core CPU, 4 GB RAM minimum", "1–2 vCPU, 1–2 GB RAM container/VM"],
        ["Operating System", "Windows 10/11, macOS, or Linux", "Linux container (python:3.13-slim) / Ubuntu"],
        ["Runtime", "Python 3.11+ (Tested on Python 3.13.17)", "Python 3.13 + Gunicorn WSGI (4 workers)"],
        ["Database", "MySQL 8.0 (or SQLite fallback for local preview)", "Managed MySQL 8.0 (InnoDB, utf8mb4)"],
        ["Client Browser", "Modern Chrome, Edge, Firefox, Safari (Desktop & Mobile)", "HTTPS TLS 1.2+ with responsive viewport support"],
    ], [1.4 * inch, 2.7 * inch, 2.7 * inch], navy, light_bg, border_c, font_size=9.0))
    story.append(Spacer(1, 0.15 * inch))

    story.append(Paragraph("3.2 Complete Technology Stack Breakdown", s_h2))
    story.append(_make_table([
        ["Layer", "Technology / Library", "Version / Configuration & Responsibility"],
        ["Markup & Styling", "HTML5, CSS3, Bootstrap 5.3.3, Bootstrap Icons", "Semantic landmarks (<header>, <nav>, <search>, <main>, <footer>), responsive 12-col grid, custom Obsidian & Gold design tokens"],
        ["Client Scripting", "JavaScript ES6+, Fetch API, Chart.js 4.4.4", "Debounced live search suggestions, AJAX cart/wishlist updates, AI concierge widget, interactive Admin charts"],
        ["Web Framework", "Flask 3.1.3, Werkzeug 3.1.9 (ProxyFix)", "Application factory pattern, 7 modular blueprints, Jinja2 templating, reverse-proxy header support"],
        ["Auth & Security", "Flask-Login 0.6.3, Flask-WTF 1.3.0, email-validator", "Session authentication, PBKDF2-SHA256 hashing, anti-CSRF token validation, HTTP security headers"],
        ["Data & ORM", "SQLAlchemy 2.1, Flask-SQLAlchemy 3.1.1, PyMySQL 1.2", "Relational ORM models, connection pooling (pool_pre_ping), parameterized queries, MySQL 8.0 DDL"],
        ["Assets & Testing", "Pillow 13.0, Pytest 9.2.0, python-dotenv 1.2.4", "Studio product image pipeline, 15 automated end-to-end integration tests, .env secret management"],
        ["Production WSGI", "Gunicorn 27.0.1, Docker, Procfile, render.yaml", "Multi-worker WSGI serving and containerized MySQL + Web orchestration"],
    ], [1.2 * inch, 2.0 * inch, 3.6 * inch], navy, light_bg, border_c, font_size=8.7))
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # PAGES 8-9: CHAPTER 4 — SYSTEM ARCHITECTURE & PROJECT STRUCTURE
    # ------------------------------------------------------------------
    story.append(Paragraph("Chapter 4: System Architecture & Project Structure", s_h1))
    story.append(Paragraph(
        "NexaCart implements a clean 3-Tier MVC + REST architecture powered by Flask's Application Factory "
        "(<b>create_app()</b> in <b>app/__init__.py</b>). Incoming HTTP requests traverse reverse-proxy normalization "
        "(<b>ProxyFix</b>), CSRF validation (<b>CSRFProtect</b>), and session authentication (<b>LoginManager</b>) before "
        "dispatching to one of seven domain blueprints.",
        s_body,
    ))
    story.append(RLImage(str(diagrams["arch"]), width=6.6 * inch, height=3.68 * inch))
    story.append(Spacer(1, 0.15 * inch))

    story.append(Paragraph("4.1 Modular Directory & File Organization", s_h2))
    story.append(_make_table([
        ["Path", "Module / Artifact", "Core Responsibilities"],
        ["app/__init__.py", "Application Factory", "Config loading, extension binding, blueprint registration, global context processor, security headers, 403/404/500 handlers"],
        ["app/config.py", "Configuration Profiles", "DevelopmentConfig, ProductionConfig, TestingConfig; resolves MySQL URI or optional SQLite preview fallback"],
        ["app/models.py", "Relational ORM Layer", "20 SQLAlchemy models matching database/schema.sql with computed properties (effective_price, discount_percent)"],
        ["app/blueprints/main.py", "Storefront Blueprint", "Home, Shop filtering/sorting, Category pages, Product detail, About, Contact, FAQ, Policy pages, Sitemap & Robots"],
        ["app/blueprints/auth.py", "Authentication Blueprint", "Register, Login, Logout, Forgot/Reset Password with SHA-256 tokens, Profile & Saved Addresses CRUD"],
        ["app/blueprints/cart.py", "Cart & Wishlist Blueprint", "Cart & Wishlist views plus /api/cart/* and /api/wishlist/* AJAX endpoints and coupon validation"],
        ["app/blueprints/checkout.py", "Checkout & Payment", "Checkout form processing, atomic stock check, Sandbox Gateway routing, Payment Success & Failure pages"],
        ["app/blueprints/orders.py", "Order Lifecycle Blueprint", "My Orders, Order Detail, Cancel Order (stock restore), Return Request, and public Track Order lookup"],
        ["app/blueprints/api.py", "JSON & AI Endpoints", "Live search suggestions, AI Shopping Assistant endpoint, verified product review submission, notification read state"],
        ["app/blueprints/admin.py", "Admin Console Blueprint", "Admin login, KPI dashboard + Chart.js data, Products/Categories/Inventory/Orders/Payments/Coupons/Reviews/CMS/CSV"],
        ["app/utils/*", "Shared Domain Services", "commerce.py, payment_service.py, ai_service.py, email_service.py, decorators.py, seo.py"],
        ["database/*", "MySQL DDL & Seed", "schema.sql (MySQL 8.0 DDL with 20 tables) and seed.sql (initial catalog, coupons, users, admin)"],
        ["scripts/*", "Automation Scripts", "generate_assets.py, seed_db.py (--verify/--reset), health_check.py, generate_docs.py"],
        ["tests/*", "Pytest Suite", "conftest.py + 5 integration test modules covering 15 critical flows"],
    ], [1.65 * inch, 1.55 * inch, 3.6 * inch], navy, light_bg, border_c, font_size=8.4))
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # PAGES 10-14: CHAPTER 5 — DATABASE DESIGN & COMPLETE DATA DICTIONARY
    # ------------------------------------------------------------------
    story.append(Paragraph("Chapter 5: MySQL Database Design & Data Dictionary", s_h1))
    story.append(Paragraph(
        "The relational database is engineered for MySQL 8.0 using the InnoDB storage engine and <b>utf8mb4_unicode_ci</b> "
        "character set to guarantee full Unicode support and ACID-compliant transactions during checkout and stock updates. "
        "Foreign key constraints (<b>CASCADE</b>, <b>RESTRICT</b>, <b>SET NULL</b>) preserve referential integrity across all 20 tables.",
        s_body,
    ))
    story.append(RLImage(str(diagrams["er"]), width=6.6 * inch, height=3.68 * inch))
    story.append(Spacer(1, 0.15 * inch))

    story.append(Paragraph("5.1 Identity, Access & Profile Tables", s_h2))
    story.append(_make_table([
        ["Table Name", "Primary & Foreign Keys", "Key Columns & Constraints"],
        ["users", "PK: id", "full_name VARCHAR(120), email VARCHAR(190) UNIQUE, phone, password_hash, role ENUM('customer','vip','staff','admin'), is_active, email_verified, last_login_at"],
        ["admins", "PK: id, FK: user_id -> users.id", "username VARCHAR(80) UNIQUE, email UNIQUE, full_name, password_hash, role ENUM('super_admin','catalog_manager','order_manager','support'), is_active"],
        ["addresses", "PK: id, FK: user_id -> users.id", "label, full_name, phone, address_line1, address_line2, city, state, postal_code, country, is_default_shipping, is_default_billing (CASCADE)"],
        ["password_reset_tokens", "PK: id, FK: user_id -> users.id", "token_hash VARCHAR(255) UNIQUE, expires_at DATETIME, used_at DATETIME NULL, created_at (CASCADE)"],
        ["notifications", "PK: id, FK: user_id, admin_id", "type, title, message, channel ENUM('in_app','email','both'), is_read, metadata_json JSON, created_at"],
    ], [1.45 * inch, 1.85 * inch, 3.5 * inch], navy, light_bg, border_c, font_size=8.4))
    story.append(Spacer(1, 0.14 * inch))

    story.append(Paragraph("5.2 Product Catalog, Gallery & Review Tables", s_h2))
    story.append(_make_table([
        ["Table Name", "Primary & Foreign Keys", "Key Columns & Constraints"],
        ["categories", "PK: id, FK: parent_id -> categories.id", "name, slug UNIQUE, description, image_url, icon_name, is_featured, sort_order, is_active (self-referential hierarchy)"],
        ["products", "PK: id, FK: category_id -> categories.id", "sku UNIQUE, name, slug UNIQUE, brand, price DECIMAL(10,2), discount_price, stock_quantity, low_stock_threshold, tags, specifications_json JSON, is_featured, is_bestseller, is_new_arrival, rating_avg, review_count, sales_count, views_count, FULLTEXT search index, CHECK(price>=0), CHECK(stock>=0)"],
        ["product_images", "PK: id, FK: product_id -> products.id", "image_url VARCHAR(500), alt_text, is_primary, sort_order (CASCADE on product delete)"],
        ["reviews", "PK: id, FK: product_id, user_id, order_id", "rating TINYINT CHECK(1..5), title, comment, is_verified_purchase, is_approved, created_at"],
    ], [1.35 * inch, 1.95 * inch, 3.5 * inch], navy, light_bg, border_c, font_size=8.4))
    story.append(PageBreak())

    story.append(Paragraph("5.3 Shopping Cart, Wishlist & Coupon Tables", s_h2))
    story.append(_make_table([
        ["Table Name", "Primary & Foreign Keys", "Key Columns & Constraints"],
        ["carts", "PK: id, FK: user_id -> users.id", "user_id UNIQUE (nullable for guests), session_token VARCHAR(128) INDEX, coupon_code, created_at, updated_at"],
        ["cart_items", "PK: id, FK: cart_id, product_id", "UNIQUE(cart_id, product_id), quantity INT CHECK(quantity>=1), unit_price DECIMAL(10,2) (CASCADE)"],
        ["wishlists", "PK: id, FK: user_id -> users.id", "user_id UNIQUE (nullable for guests), session_token INDEX, created_at, updated_at"],
        ["wishlist_items", "PK: id, FK: wishlist_id, product_id", "UNIQUE(wishlist_id, product_id), created_at (CASCADE)"],
        ["coupons", "PK: id", "code VARCHAR(50) UNIQUE, description, discount_type ENUM('percentage','fixed'), discount_value, min_order_amount, max_discount_amount, usage_limit, used_count, starts_at, expires_at, is_active"],
    ], [1.35 * inch, 1.95 * inch, 3.5 * inch], navy, light_bg, border_c, font_size=8.4))
    story.append(Spacer(1, 0.14 * inch))

    story.append(Paragraph("5.4 Orders, Tokenized Payments, Tracking & CMS Tables", s_h2))
    story.append(_make_table([
        ["Table Name", "Primary & Foreign Keys", "Key Columns & Constraints"],
        ["orders", "PK: id, FK: user_id -> users.id", "order_number UNIQUE, status ENUM('pending','processing','shipped','delivered','cancelled','return_requested','returned'), payment_status, payment_method, subtotal, discount_amount, shipping_cost, tax_amount, total_amount, shipping_* and billing_* snapshots, tracking_number, carrier, estimated_delivery, return_status, refund_status"],
        ["order_items", "PK: id, FK: order_id, product_id", "product_name, product_sku, product_image, quantity, unit_price, total_price (preserves historical pricing)"],
        ["payments", "PK: id, FK: order_id, user_id", "transaction_id UNIQUE, gateway, payment_method, card_brand, card_last4 (4 chars only — never raw PAN/CVV), amount, currency, status, gateway_response_json JSON, paid_at"],
        ["order_tracking_events", "PK: id, FK: order_id -> orders.id", "status, location VARCHAR(160), description VARCHAR(320), created_at (chronological shipment timeline)"],
        ["contact_messages", "PK: id, FK: user_id -> users.id", "name, email, phone, subject, message, status ENUM('new','in_progress','resolved'), admin_reply, replied_at"],
        ["site_contents", "PK: id", "content_key VARCHAR(80) UNIQUE, title, body, metadata_json, updated_at (CMS blocks for announcement bar, hero, about)"],
    ], [1.45 * inch, 1.85 * inch, 3.5 * inch], navy, light_bg, border_c, font_size=8.4))
    story.append(Spacer(1, 0.15 * inch))

    story.append(Paragraph("5.5 Seeded Catalog & Demonstration Dataset", s_h2))
    story.append(Paragraph(
        "Running <b>database/seed.sql</b> or <b>scripts/seed_db.py</b> populates 5 departments (Electronics & Audio, "
        "Fashion & Carry, Home & Living, Fitness & Wellness, Everyday Accessories), 16 products with dual gallery images "
        "(32 images total) and low-stock edge cases (e.g., SonicPods at 6 units, Aeroknit Sneakers at 7 units, CloudRest "
        "Chair at 9 units), 3 promo codes (WELCOME10, SAVE20, FLAT25), 6 verified reviews, 3 sample orders with tracking "
        "events, 3 customer/admin accounts, and 3 CMS content blocks.",
        s_body,
    ))
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # PAGES 15-17: CHAPTER 6 — STOREFRONT, CART, CHECKOUT & ORDERS
    # ------------------------------------------------------------------
    story.append(Paragraph("Chapter 6: Customer Storefront, Cart & Checkout Workflow", s_h1))
    story.append(Paragraph("6.1 Complete Customer Page Inventory (18+ Functional Pages)", s_h2))
    story.append(_make_table([
        ["Page / Route", "Endpoint", "Key Interactive Capabilities"],
        ["Home Page (/)", "main.home", "Hero banner (fetchpriority=high), trust strip, 4 featured categories, 8 featured products, Bestsellers/New Arrivals tabs, AI 'Picked For You', Recently Viewed"],
        ["Shop Page (/shop)", "main.shop", "Category filter, min/max price filter, in-stock & on-sale toggles, 5 sort modes, pagination, smart search interpretation banner"],
        ["Category Hub (/category/<slug>)", "main.category_page", "Department banner, breadcrumb navigation, sorting, filtered category grid"],
        ["Product Detail (/product/<slug>)", "main.product_detail", "Interactive image switcher, discount badge, live stock status, qty stepper, AJAX Add to Cart/Wishlist, specs table, Frequently Bought Together, reviews"],
        ["About, Contact & FAQ", "main.about/contact/faq", "Brand story from CMS, validated support form with email confirmation, WhatsApp link, Google Maps embed, Bootstrap 5 FAQ accordion"],
        ["Policy Pages", "main.privacy/terms/returns", "Privacy Policy, Terms & Conditions, and 30-Day Return & Refund Policy"],
        ["Auth & Profile", "auth.login/register/forgot/reset/profile", "Account registration, remember-me login, guest cart/wishlist merge on login, 1h password reset tokens, profile/password/address manager"],
        ["Cart & Wishlist", "cart.view_cart / view_wishlist", "Live +/- quantity updates, item removal, promo code apply/remove, free shipping progress bar, move-to-cart"],
        ["Checkout & Sandbox", "checkout.checkout / payment_gateway", "Saved address picker, 'Same as shipping' billing toggle, Card/UPI/Wallet/COD, Payment Success & Failure retry pages"],
        ["Orders & Tracking", "orders.my_orders / detail / track_order", "Order history, full item breakdown, shipment event timeline, customer cancellation (restores stock), return requests"],
    ], [1.6 * inch, 1.85 * inch, 3.35 * inch], navy, light_bg, border_c, font_size=8.3))
    story.append(Spacer(1, 0.14 * inch))

    story.append(Paragraph("6.2 Server-Side Cart, Coupon, Shipping & Tax Calculation Logic", s_h2))
    story.append(Paragraph(
        "All monetary calculations are executed authoritatively on the backend inside <b>calculate_cart_totals()</b> "
        "(<b>app/utils/commerce.py</b>) using current database prices and coupon constraints so client modifications cannot alter totals:",
        s_body,
    ))
    story.append(Paragraph(
        "1. Subtotal = SUM(product.effective_price * clamped_quantity)<br/>"
        "2. Discount = Percentage (capped at max_discount_amount) OR Fixed amount, validated against min_order_amount & expiry<br/>"
        "3. Net_Subtotal = MAX(0.00, Subtotal - Discount)<br/>"
        "4. Shipping = $0.00 if Net_Subtotal >= $100.00 (FREE_SHIPPING_THRESHOLD) else $12.00<br/>"
        "5. Tax = ROUND(Net_Subtotal * 0.08, 2)  [8% Sales Tax]<br/>"
        "6. Grand_Total = ROUND(Net_Subtotal + Shipping + Tax, 2)",
        s_code,
    ))

    story.append(Paragraph("6.3 End-to-End Checkout & Sandbox Payment Gateway", s_h2))
    story.append(RLImage(str(diagrams["flow"]), width=6.6 * inch, height=1.88 * inch))
    story.append(Spacer(1, 0.1 * inch))
    story.append(Paragraph(
        "Before persisting an order, <b>checkout()</b> verifies live stock for every cart line item. Cash on Delivery "
        "(COD) orders transition directly to <i>processing</i> with <i>payment_status='pending'</i>. Online payment selections "
        "(Card, UPI, Wallet) route to <b>/checkout/payment/&lt;order_number&gt;</b> where <b>process_sandbox_payment()</b> "
        "validates card/UPI format in memory, simulates issuer approval or decline (cards ending in <b>0002</b> or clicking "
        "'Simulate Declined Payment'), and stores only a generated <b>TXN-...</b> reference, <b>card_brand</b>, and "
        "<b>card_last4</b>. Upon success, inventory is decremented, coupon usage increments, an order confirmation email + "
        "in-app notification are generated, and the cart clears cleanly.",
        s_body,
    ))
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # PAGES 18-19: CHAPTER 7 — ADMIN CONSOLE & AI FEATURES
    # ------------------------------------------------------------------
    story.append(Paragraph("Chapter 7: Admin Console, Analytics & AI Capabilities", s_h1))
    story.append(Paragraph("7.1 Executive Admin Dashboard (/admin)", s_h2))
    story.append(Paragraph(
        "Administrators authenticate via a dedicated portal (<b>/admin/login</b>) checked against the <b>admins</b> table "
        "and enforced across every admin route with the <b>@admin_required</b> decorator. The dashboard displays 7 live KPI "
        "metrics (Total Revenue, Total Orders, Total Customers, Total Products, Pending Orders, Completed Orders, and "
        "Low Stock Count) alongside three Chart.js 4.4 visualizations: a 10-Day Revenue Trend area chart, an Order Status "
        "distribution doughnut chart, and a Department Sales bar chart.",
        s_body,
    ))
    story.append(_make_table([
        ["Admin Module", "Route", "Implemented Functionality"],
        ["Products CRUD", "/admin/products", "Search/filter catalog, add/edit/delete products, manage pricing, discounts, flags, SEO meta, and primary images"],
        ["Inventory Control", "/admin/inventory", "Stock health badges (Out/Low/Healthy) and inline quantity + alert threshold updates"],
        ["Categories", "/admin/categories", "Create departments with Bootstrap icons, toggle visibility, and safe delete check"],
        ["Orders & Returns", "/admin/orders", "Status filter tabs, update status/payment/carrier/tracking number, append tracking events, approve returns & refunds, notify customer"],
        ["Payments Ledger", "/admin/payments", "Inspect all sandbox transactions (masked card brand + last4) and trigger sandbox refunds"],
        ["Customers", "/admin/customers", "View customer order counts, switch roles (customer/vip/staff), suspend or activate accounts"],
        ["Coupons", "/admin/coupons", "Create percentage/fixed coupons with min-spend and caps, toggle active state, track usage counts"],
        ["Reviews & Messages", "/admin/reviews, /messages", "Approve/hide/delete reviews (auto-recomputes rating_avg); reply to support tickets with email notifications"],
        ["Site Content & Reports", "/admin/content, /reports", "Live edit announcement bar, hero banner, and about story; inspect top products and download CSV sales report"],
    ], [1.45 * inch, 1.55 * inch, 3.8 * inch], navy, light_bg, border_c, font_size=8.4))
    story.append(Spacer(1, 0.14 * inch))

    story.append(Paragraph("7.2 AI-Powered Commerce Engine (app/utils/ai_service.py)", s_h2))
    ai_items = [
        "<b>Smart Natural-Language Search:</b> Parses budget phrases like <i>'under $200'</i> or <i>'below 150'</i> via regex constraints and expands domain synonyms (e.g., <i>headphones → audio, earbuds, anc, wireless</i>) with weighted scoring across titles, brands, tags, and descriptions.",
        "<b>AI Shopping Concierge (/api/ai/assistant):</b> Floating chat drawer supporting quick prompt chips and conversational product discovery. Connects to Google Gemini API when <b>GEMINI_API_KEY</b> is provided, and falls back transparently to NexaCart's local catalog intelligence engine when offline.",
        "<b>Frequently Bought Together:</b> Queries co-occurring products across historical <b>order_items</b> via SQLAlchemy subqueries, supplemented by cross-category bestsellers when order history is sparse.",
        "<b>Personalized Suggestions ('Picked For You'):</b> Ranks active in-stock items by weighting categories from the shopper's session <b>recently_viewed</b> list and authenticated order history.",
        "<b>Admin Auto-Categorization (/admin/api/categorize):</b> Analyzes product name and description keywords to pre-select the optimal category and suggest search tags with a confidence score.",
    ]
    for item in ai_items:
        story.append(Paragraph(f"• {item}", s_bullet))
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # PAGES 20-21: CHAPTER 8 — SECURITY, SEO & REST API REFERENCE
    # ------------------------------------------------------------------
    story.append(Paragraph("Chapter 8: Security, SEO, Performance & API Reference", s_h1))
    story.append(Paragraph("8.1 Defense-in-Depth Security Controls", s_h2))
    story.append(_make_table([
        ["Security Threat", "Control Implemented in NexaCart"],
        ["Credential Compromise", "Salted PBKDF2-SHA256 hashing (1,000,000 iterations) via Werkzeug; SHA-256 hashed 1-hour password reset tokens"],
        ["Cross-Site Request Forgery", "Flask-WTF CSRFProtect enabled globally on all POST forms and verified via X-CSRFToken headers on Fetch API calls"],
        ["SQL Injection (SQLi)", "100% parameterized SQLAlchemy ORM queries; zero raw string-interpolated SQL statements"],
        ["Cross-Site Scripting (XSS)", "Automatic Jinja2 HTML escaping on templates + DOMPurify-style HTML escaping in dynamic JS toast/search rendering"],
        ["Session Hijacking", "HTTPOnly, SameSite=Lax cookies; configurable SESSION_COOKIE_SECURE=1 for HTTPS production deployments"],
        ["Privilege Escalation", "Separate admins table & session keys guarded by @admin_required; customer routes protected by @login_required"],
        ["Payment Card Exposure", "Raw PAN, expiry, and CVV are validated transiently in memory during sandbox simulation and never written to DB or logs"],
        ["HTTP Header Hardening", "after_request hook injects X-Content-Type-Options: nosniff, X-Frame-Options: SAMEORIGIN, and Referrer-Policy"],
    ], [1.9 * inch, 4.9 * inch], navy, light_bg, border_c, font_size=8.6))
    story.append(Spacer(1, 0.14 * inch))

    story.append(Paragraph("8.2 SEO, Accessibility & Performance Optimizations", s_h2))
    story.append(Paragraph(
        "Storefront pages feature SEO-friendly URL slugs (<b>/product/aether-anc-headphones</b>), dynamic meta titles "
        "and descriptions, Open Graph metadata, a live XML sitemap (<b>/sitemap.xml</b>), and <b>/robots.txt</b>. "
        "Following Modern Web Guidance, the hero banner uses <b>fetchpriority=\"high\"</b> for fast Largest Contentful Paint "
        "(LCP), below-the-fold product images use <b>loading=\"lazy\"</b> with explicit dimensions to prevent layout shift, "
        "and forms apply <b>:user-invalid</b> styling with synchronized <b>aria-invalid</b> states.",
        s_body,
    ))

    story.append(Paragraph("8.3 REST & AJAX API Endpoint Reference", s_h2))
    story.append(_make_table([
        ["Method & Path", "Auth", "Purpose & Payload"],
        ["GET /api/search-suggestions?q=", "Public", "Returns top 6 smart-search matches with prices, thumbnails, and URLs"],
        ["POST /api/ai/assistant", "Public", "Accepts JSON {message}; returns AI concierge reply and product cards"],
        ["GET /api/cart", "Public/Session", "Returns serialized cart items, subtotal, discount, shipping, tax, total"],
        ["POST /api/cart/add", "Public/Session", "Adds product_id + quantity; clamps to available stock_quantity"],
        ["POST /api/cart/update", "Public/Session", "Updates line quantity (0 removes item) and recalculates totals"],
        ["POST /api/cart/remove", "Public/Session", "Removes product_id from active cart and returns updated summary"],
        ["POST /api/cart/coupon", "Public/Session", "Applies or removes promo code after validating dates, min spend & limits"],
        ["POST /api/wishlist/toggle", "Public/Session", "Toggles product_id in wishlist and returns updated wishlist_count"],
        ["POST /api/products/<id>/reviews", "Login Required", "Saves 1–5 star review, checks verified purchase, recalculates rating_avg"],
        ["POST /admin/api/categorize", "Admin Required", "Suggests category_id, category_name, confidence, and tags from text"],
    ], [2.1 * inch, 1.15 * inch, 3.55 * inch], navy, light_bg, border_c, font_size=8.3))
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # PAGES 22-23: CHAPTER 9 — TESTING, DIAGNOSTICS & DEPLOYMENT
    # ------------------------------------------------------------------
    story.append(Paragraph("Chapter 9: Testing, Verification & Live Deployment", s_h1))
    story.append(Paragraph("9.1 Automated Pytest Integration Suite (15/15 Passed)", s_h2))
    story.append(_make_table([
        ["Test Module", "Test Function", "Verified Behavior", "Result"],
        ["test_auth.py", "test_register_and_password_hashing", "Registration creates PBKDF2 hash != plaintext", "PASSED"],
        ["test_auth.py", "test_login_invalid_and_valid", "Rejects wrong password; signs in valid user", "PASSED"],
        ["test_auth.py", "test_forgot_and_reset_password_flow", "Generates token, resets password, logs in with new", "PASSED"],
        ["test_catalog_search.py", "test_public_pages_render", "10 public routes + sitemap.xml + robots.txt return 200", "PASSED"],
        ["test_catalog_search.py", "test_category_and_product_detail_pages", "Category & product detail sections render DB data", "PASSED"],
        ["test_catalog_search.py", "test_search_suggestions_and_ai_assistant", "Search API & AI Concierge return budget matches", "PASSED"],
        ["test_catalog_search.py", "test_shop_price_filtering_and_sorting", "Price filter & ascending sort filter catalog accurately", "PASSED"],
        ["test_catalog_search.py", "test_contact_form_and_customer_review_submission", "Contact message saved; review updates product page", "PASSED"],
        ["test_cart_wishlist.py", "test_cart_add_update_coupon_remove", "Qty=2, SAVE20 $60 cap, free shipping, 8% tax, removal", "PASSED"],
        ["test_cart_wishlist.py", "test_wishlist_toggle_and_move_to_cart", "Wishlist toggle & move-to-cart flow succeed", "PASSED"],
        ["test_checkout_orders.py", "test_checkout_sandbox_payment_failure_and_success_and_tracking", "Card 0002 fails; retry 4242 succeeds; stock deducted; cancel restores stock", "PASSED"],
        ["test_admin.py", "test_admin_auth_guard_and_dashboard", "Unauthenticated /admin/ redirects; admin KPIs load", "PASSED"],
        ["test_admin.py", "test_admin_product_crud_and_ai_categorize", "AI categorizer predicts Electronics & creates SKU", "PASSED"],
        ["test_admin.py", "test_admin_coupon_and_csv_export", "Creates coupon & downloads text/csv sales report", "PASSED"],
        ["test_admin.py", "test_admin_all_management_pages_render_and_mutate", "All 11 admin management views load & mutate DB", "PASSED"],
    ], [1.45 * inch, 2.15 * inch, 2.45 * inch, 0.75 * inch], navy, light_bg, border_c, font_size=7.9))
    story.append(Spacer(1, 0.14 * inch))

    story.append(Paragraph("9.2 Runtime Health Diagnostics & Live Server Verification", s_h2))
    story.append(Paragraph(
        "• <b>scripts/health_check.py:</b> Verified database ping (OK), catalog counts (5 categories, 16 products), "
        "hero banner presence (OK), and all 32 product image files on disk.<br/>"
        "• <b>Live Network Server:</b> Verified HTTP 200 responses across desktop (127.0.0.1:5000) and mobile LAN browser "
        "requests over Wi-Fi (0.0.0.0:5000), confirming mobile-first responsiveness and asset delivery.<br/>"
        "• <b>Environment Transparency:</b> Automated tests ran against in-memory SQLite (TestingConfig), while MySQL 8.0 "
        "DDL (database/schema.sql), seed SQL (database/seed.sql), and PyMySQL connection strings are configured for production.",
        s_body,
    ))

    story.append(Paragraph("9.3 Production Deployment Workflow", s_h2))
    story.append(Paragraph(
        "1. Provision MySQL 8.0 and import <b>database/schema.sql</b> followed by <b>database/seed.sql</b>.<br/>"
        "2. Set production environment variables: <b>FLASK_ENV=production</b>, <b>USE_SQLITE_FALLBACK=0</b>, "
        "<b>DATABASE_URL=mysql+pymysql://...</b>, cryptographic <b>SECRET_KEY</b>, and <b>SESSION_COOKIE_SECURE=1</b>.<br/>"
        "3. Deploy via <b>docker compose up -d --build</b> (Docker + MySQL 8.0), Render Blueprint (<b>render.yaml</b>), "
        "or Gunicorn (<b>Procfile</b>: <i>gunicorn --bind 0.0.0.0:$PORT --workers 4 --threads 2 wsgi:app</i>) behind Nginx TLS.",
        s_body,
    ))
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # PAGE 24: CHAPTER 10 — CONCLUSION, FUTURE SCOPE & REFERENCES
    # ------------------------------------------------------------------
    story.append(Paragraph("Chapter 10: Conclusion, Future Scope & References", s_h1))
    story.append(Paragraph("10.1 Conclusion", s_h2))
    story.append(Paragraph(
        "NexaCart achieves every functional, architectural, security, and visual objective of a modern commercial "
        "e-commerce platform. By combining a modular Python Flask backend, a 20-table relational MySQL schema, verified "
        "server-side pricing and sandbox payment workflows, a responsive Bootstrap 5 UI, AI-assisted product discovery, "
        "and a data-rich Admin Console, the project delivers a complete system ready for academic demonstration and real-world deployment.",
        s_body,
    ))
    story.append(Paragraph("10.2 Future Enhancements", s_h2))
    future_items = [
        "<b>Live Payment Webhooks:</b> Connect production Stripe or Razorpay PaymentIntents and cryptographic webhook signature verification.",
        "<b>Real-Time WebSocket Support Chat:</b> Upgrade live chat using Flask-SocketIO for instant two-way agent/customer messaging.",
        "<b>Multi-Currency & Localization:</b> Add dynamic currency conversion, regional tax rules, and multi-language templates.",
        "<b>Redis Caching & Async Task Queue:</b> Offload SMTP emails and analytics aggregation to Celery + Redis under high traffic.",
        "<b>CI/CD Pipeline:</b> Configure GitHub Actions to run pytest, schema validation, and automated container deployment on push.",
    ]
    for fi in future_items:
        story.append(Paragraph(f"• {fi}", s_bullet))

    story.append(Paragraph("10.3 Technical References", s_h2))
    refs = [
        "Flask Documentation (Pallets Projects) — https://flask.palletsprojects.com/",
        "SQLAlchemy 2.0 ORM Documentation — https://docs.sqlalchemy.org/",
        "MySQL 8.0 Reference Manual (InnoDB & Full-Text Search) — https://dev.mysql.com/doc/",
        "Bootstrap 5.3 & Chart.js 4 Documentation — https://getbootstrap.com/ & https://www.chartjs.org/",
        "OWASP Top 10 Web Application Security Guidelines — https://owasp.org/www-project-top-ten/",
    ]
    for r in refs:
        story.append(Paragraph(f"• {r}", s_bullet))
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # APPENDIX A: UI/UX DESIGN SYSTEM & FRONTEND ARCHITECTURE
    # ------------------------------------------------------------------
    story.append(Paragraph("Appendix A: UI/UX Design System & Responsive Layout", s_h1))
    story.append(Paragraph(
        "The NexaCart storefront and Admin Console follow a unified visual design system defined in "
        "<b>app/static/css/style.css</b> and <b>app/static/css/admin.css</b>. Custom CSS variables establish high-contrast "
        "typography, tabular numeric alignment for currency values, and consistent interactive states across desktop, "
        "laptop, tablet, and mobile screens.",
        s_body,
    ))
    story.append(_make_table([
        ["Design Token / Rule", "Value / Implementation", "Purpose"],
        ["--nv-obsidian / --nv-surface", "#0F172A / #FFFFFF", "Primary dark navigation & high-contrast card surfaces"],
        ["--nv-gold-bright / --nv-gold", "#F59E0B / #D97706", "Primary CTA buttons, focus outlines, and featured badges"],
        ["--nv-emerald / --nv-crimson", "#059669 / #DC2626", "In-stock/success states and sale/error indicators"],
        ["Typography Pair", "Plus Jakarta Sans + Inter", "Geometric display headings paired with legible UI body copy"],
        [".tabular-nums", "font-variant-numeric: tabular-nums", "Prevents price/subtotal column jitter when quantities change"],
        ["Responsive Breakpoints", "Bootstrap 5 (<576, 768, 992, 1200px)", "2-column product grid on mobile, 3-col tablet, 4-col desktop"],
        ["Form Validation", ":user-invalid + aria-invalid sync", "Defers error styling until blur/submit and clears on valid input"],
        ["LCP & Media Priority", "fetchpriority='high' + loading='lazy'", "Prioritizes hero banner while deferring off-screen cards"],
    ], [1.8 * inch, 2.0 * inch, 3.0 * inch], navy, light_bg, border_c, font_size=8.4))
    story.append(Spacer(1, 0.14 * inch))

    story.append(Paragraph("A.1 Client-Side JavaScript Modules", s_h2))
    js_modules = [
        "<b>app/static/js/main.js:</b> Handles sticky header elevation on scroll, debounced 220ms live search suggestions (/api/search-suggestions), accessible aria-invalid synchronization, password unmask toggles, and Bootstrap toast notifications.",
        "<b>app/static/js/cart.js:</b> Manages AJAX Add-to-Cart, Wishlist heart toggles, live +/- quantity updates, item removal, promo code application/removal, and dynamic free-shipping progress text.",
        "<b>app/static/js/ai-assistant.js:</b> Controls the floating AI Shopping Concierge drawer, quick-prompt chips, message bubble rendering, and clickable product recommendation cards.",
        "<b>Admin Chart.js Integration:</b> Embedded inside app/templates/admin/dashboard.html to render live revenue line charts, order status doughnut charts, and department revenue bar charts from backend JSON aggregates.",
    ]
    for jm in js_modules:
        story.append(Paragraph(f"• {jm}", s_bullet))
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # APPENDIX B: AUTHENTICATION, PAYMENT SANDBOX & ORDER STATE MACHINE
    # ------------------------------------------------------------------
    story.append(Paragraph("Appendix B: Core Workflows & State Machines", s_h1))
    story.append(Paragraph("B.1 Authentication & Guest Session Merge Workflow", s_h2))
    story.append(Paragraph(
        "Unauthenticated visitors receive a cryptographic <b>guest_token</b> stored in their signed session cookie, "
        "allowing persistent database-backed carts and wishlists prior to sign-in. Immediately upon successful login or "
        "registration, <b>merge_guest_cart_and_wishlist(user)</b> reconciles guest items into the user's account cart, "
        "clamping merged quantities against available inventory and deleting orphaned guest records.",
        s_body,
    ))
    story.append(Paragraph("B.2 Password Reset Token Security", s_h2))
    story.append(Paragraph(
        "When a user submits <b>/forgot-password</b>, the backend generates a 32-byte URL-safe token via "
        "<b>secrets.token_urlsafe(32)</b>, stores only its SHA-256 digest in <b>password_reset_tokens.token_hash</b> with "
        "a 1-hour expiration timestamp, and invalidates the token immediately upon use (<b>used_at</b>).",
        s_body,
    ))
    story.append(Paragraph("B.3 Sandbox Payment Gateway Validation Rules", s_h2))
    story.append(_make_table([
        ["Payment Method", "Validation & Processing Rules", "Stored Database Fields"],
        ["Credit / Debit Card", "Strips non-digits (12–19 chars), validates MM/YY regex and 3–4 digit CVC; card ending in 0002 simulates issuer decline", "transaction_id, gateway, card_brand (Visa/MC/Amex), card_last4, status"],
        ["UPI / Instant Pay", "Validates handle format containing '@'; approves sandbox authorization unless failure simulation is triggered", "transaction_id, gateway, card_brand='UPI', gateway_response_json"],
        ["Digital Wallet", "Simulates sandbox wallet balance deduction and returns instant approval token", "transaction_id, gateway, card_brand='Wallet', status='succeeded'"],
        ["Cash on Delivery (COD)", "Skips online gateway redirect; marks order status='processing' with payment_status='pending'", "transaction_id, gateway='cod_offline', status='pending'"],
    ], [1.45 * inch, 3.05 * inch, 2.3 * inch], navy, light_bg, border_c, font_size=8.4))
    story.append(Spacer(1, 0.14 * inch))

    story.append(Paragraph("B.4 Order Lifecycle & Inventory Consistency", s_h2))
    story.append(Paragraph(
        "Orders progress through a tracked state lifecycle: <b>pending → processing → shipped → delivered</b>, with "
        "branch states <b>cancelled</b>, <b>return_requested</b>, and <b>returned</b>. Every state change appends an "
        "immutable record to <b>order_tracking_events</b> and triggers an email + in-app notification. Customers may cancel "
        "orders in <i>pending</i> or <i>processing</i> states, which automatically restores product <b>stock_quantity</b>. "
        "Delivered orders expose a return request form tracked alongside <b>return_status</b> and <b>refund_status</b>.",
        s_body,
    ))
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # APPENDIX C: SEEDED PRODUCT CATALOG & PROMO CODE REFERENCE
    # ------------------------------------------------------------------
    story.append(Paragraph("Appendix C: Seeded Catalog & Promotion Reference", s_h1))
    story.append(Paragraph(
        "The initial catalog seeded by <b>database/seed.sql</b> and <b>scripts/seed_db.py</b> comprises 16 studio "
        "products across 5 categories, purposefully calibrated with featured, bestseller, new-arrival, and low-stock items "
        "to demonstrate every storefront filter and Admin low-stock alert immediately upon setup.",
        s_body,
    ))
    story.append(_make_table([
        ["SKU", "Product Name", "Department", "Price", "Sale", "Stock"],
        ["NV-AUD-101", "Aether Studio ANC Wireless Headphones", "Electronics & Audio", "$299.00", "$249.00", "42"],
        ["NV-WRB-102", "Lumina Titanium Smartwatch Pro", "Electronics & Audio", "$389.00", "$339.00", "28"],
        ["NV-KBD-103", "KeyCraft 75% Gasket Mechanical Keyboard", "Electronics & Audio", "$179.00", "$149.00", "35"],
        ["NV-AUD-104", "SonicPods Ultra Spatial Earbuds", "Electronics & Audio", "$159.00", "—", "6 (Low)"],
        ["NV-CAM-105", "Nomad 4K HDR Studio Webcam", "Electronics & Audio", "$199.00", "$169.00", "19"],
        ["NV-BAG-201", "Meridian Full-Grain Leather Backpack", "Fashion & Carry", "$265.00", "$219.00", "24"],
        ["NV-APP-202", "Solstice Merino Wool Overshirt", "Fashion & Carry", "$185.00", "—", "31"],
        ["NV-FTW-203", "Aeroknit Carbon Everyday Sneakers", "Fashion & Carry", "$160.00", "$135.00", "7 (Low)"],
        ["NV-EYE-204", "Atelier Japanese Acetate Sunglasses", "Everyday Accessories", "$145.00", "$119.00", "40"],
        ["NV-KIT-301", "Barista Precision PID Espresso Machine", "Home & Living", "$549.00", "$479.00", "14"],
        ["NV-LGT-302", "Halo Architectural LED Desk Lamp", "Home & Living", "$139.00", "$115.00", "45"],
        ["NV-OFC-303", "CloudRest Adaptive Mesh Task Chair", "Home & Living", "$495.00", "$429.00", "9 (Low)"],
        ["NV-HOM-304", "Kuro Matte Ceramic Aroma Diffuser", "Home & Living", "$89.00", "—", "52"],
        ["NV-REC-401", "Pulse Pro Percussive Massager", "Fitness & Wellness", "$219.00", "$179.00", "27"],
        ["NV-YOG-402", "ZenFlow Natural Cork & Tree Rubber Mat", "Fitness & Wellness", "$95.00", "$79.00", "38"],
        ["NV-HYD-403", "Titan Copper-Lined Vacuum Flask (1L)", "Everyday Accessories", "$48.00", "$39.00", "64"],
    ], [0.9 * inch, 2.35 * inch, 1.35 * inch, 0.7 * inch, 0.7 * inch, 0.8 * inch], navy, light_bg, border_c, font_size=8.0))
    story.append(Spacer(1, 0.14 * inch))

    story.append(Paragraph("C.1 Active Promotional Coupons", s_h2))
    story.append(_make_table([
        ["Coupon Code", "Discount Rule", "Min Order", "Max Cap", "Usage Limit"],
        ["WELCOME10", "10% Percentage Off", "$25.00", "$50.00", "500 redemptions"],
        ["SAVE20", "20% Percentage Off", "$150.00", "$60.00", "250 redemptions"],
        ["FLAT25", "$25.00 Fixed Discount", "$120.00", "$25.00", "100 redemptions"],
    ], [1.2 * inch, 1.65 * inch, 1.1 * inch, 1.1 * inch, 1.75 * inch], navy, light_bg, border_c, font_size=8.5))
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # APPENDIX D: ENVIRONMENT CONFIGURATION, SETUP & TROUBLESHOOTING
    # ------------------------------------------------------------------
    story.append(Paragraph("Appendix D: Installation, Environment & Troubleshooting", s_h1))
    story.append(Paragraph("D.1 Environment Variables Reference (.env.example)", s_h2))
    story.append(_make_table([
        ["Variable", "Default / Example", "Description"],
        ["FLASK_ENV / FLASK_DEBUG", "development / 0", "Selects DevelopmentConfig or ProductionConfig profile"],
        ["SECRET_KEY", "64-char random string", "Signs session cookies and Flask-WTF CSRF tokens"],
        ["DATABASE_URL", "mysql+pymysql://user:pass@host:3306/nexacart_ecommerce", "Primary SQLAlchemy connection URI for MySQL 8.0"],
        ["USE_SQLITE_FALLBACK", "0 (1 for local preview)", "Switches to instance/nexacart_dev.db when MySQL is unavailable"],
        ["SESSION_COOKIE_SECURE", "0 (1 under HTTPS)", "Restricts session cookies exclusively to HTTPS transport"],
        ["PAYMENT_MODE", "sandbox", "Enables sandbox payment gateway simulator"],
        ["MAIL_ENABLED / MAIL_*", "0 / smtp.gmail.com:587", "Enables TLS SMTP email delivery (outbox logs always active)"],
        ["GEMINI_API_KEY", "(Optional)", "Activates live Gemini responses in AI Shopping Concierge"],
        ["WHATSAPP_NUMBER / GOOGLE_MAPS_API_KEY", "15550192834 / (Optional)", "Configures floating WhatsApp link and Contact page map"],
    ], [1.85 * inch, 2.25 * inch, 2.7 * inch], navy, light_bg, border_c, font_size=8.3))
    story.append(Spacer(1, 0.14 * inch))

    story.append(Paragraph("D.2 Step-by-Step Setup & Utility Scripts", s_h2))
    story.append(Paragraph(
        "1. <b>Create Virtual Environment:</b> python -m venv .venv &amp;&amp; .\\.venv\\Scripts\\pip install -r requirements.txt<br/>"
        "2. <b>Provision MySQL 8.0:</b> mysql -u root -p &lt; database/schema.sql &amp;&amp; mysql -u root -p &lt; database/seed.sql<br/>"
        "3. <b>Generate Studio Images:</b> .\\.venv\\Scripts\\python.exe scripts\\generate_assets.py<br/>"
        "4. <b>Verify Health &amp; Counts:</b> .\\.venv\\Scripts\\python.exe scripts\\health_check.py<br/>"
        "5. <b>Run Automated Tests:</b> .\\.venv\\Scripts\\python.exe -m pytest -v<br/>"
        "6. <b>Launch Server (PC + Phone LAN):</b> .\\.venv\\Scripts\\python.exe run.py",
        s_code,
    ))

    story.append(Paragraph("D.3 Common Troubleshooting Matrix", s_h2))
    story.append(_make_table([
        ["Symptom", "Root Cause", "Resolution"],
        ["Phone cannot open LAN URL", "Windows Firewall blocking port 5000 or different Wi-Fi", "Allow Python on Private network in Firewall; ensure same Wi-Fi/Hotspot"],
        ["MySQL connection refused", "MySQL service stopped or wrong credentials", "Start MySQL 8.0 service, verify DATABASE_URL, or set USE_SQLITE_FALLBACK=1"],
        ["400 Bad Request on AJAX POST", "Missing X-CSRFToken header or expired session", "Ensure meta[name='csrf-token'] is present and cookies are enabled"],
        ["Email not arriving in inbox", "MAIL_ENABLED=0 in development mode", "Inspect generated receipts in instance/outbox/ or configure SMTP credentials"],
    ], [1.75 * inch, 2.05 * inch, 3.0 * inch], navy, light_bg, border_c, font_size=8.4))
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # APPENDIX E: USER MANUAL & DEMONSTRATION WALKTHROUGH
    # ------------------------------------------------------------------
    story.append(Paragraph("Appendix E: User Manual & Demo Walkthrough", s_h1))
    story.append(Paragraph(
        "This walkthrough provides a complete evaluation script for academic viva demonstrations, QA reviewers, and "
        "business stakeholders testing both the Customer Storefront and the Admin Console.",
        s_body,
    ))
    story.append(_make_table([
        ["Role", "URL Path", "Username / Email", "Password"],
        ["Customer Account", "/login", "customer@nexacart.demo", "Customer@123"],
        ["VIP Customer", "/login", "marcus@nexacart.demo", "Customer@123"],
        ["Super Admin", "/admin/login", "admin@nexacart.demo (or admin)", "Admin@123"],
    ], [1.5 * inch, 1.5 * inch, 2.2 * inch, 1.6 * inch], navy, light_bg, border_c, font_size=8.8))
    story.append(Spacer(1, 0.14 * inch))

    story.append(Paragraph("E.1 Customer Storefront Evaluation Steps", s_h2))
    walkthrough_cust = [
        "<b>Step 1 — Home & AI Discovery:</b> Open <b>/</b> to inspect the hero showcase, featured categories, bestsellers, and personalized suggestions. Open the bottom-right <i>AI Concierge</i> drawer and ask <i>'wireless headphones under $260'</i> or <i>'active promo codes'</i>.",
        "<b>Step 2 — Live Search & Filtering:</b> Type <i>'head'</i> into the sticky header search bar to observe debounced dropdown suggestions, or visit <b>/shop</b> to filter by price range, in-stock status, and sort order.",
        "<b>Step 3 — Wishlist & Cart Math:</b> Click the heart icon to save items to <b>/wishlist</b>, move items into <b>/cart</b>, adjust quantities with +/- controls, and apply <b>WELCOME10</b> or <b>SAVE20</b> to observe live discount, free shipping ($100+ threshold), and 8% tax recalculation.",
        "<b>Step 4 — Checkout & Sandbox Decline/Retry:</b> Sign in as <i>customer@nexacart.demo</i>, proceed to <b>/checkout</b>, select Credit/Debit Card, enter card <b>4242 4242 4242 0002</b> to verify the Payment Failure flow, then click <i>Retry Payment</i> with <b>4242 4242 4242 4242</b> to confirm order placement.",
        "<b>Step 5 — Order Tracking & Cancellation:</b> Visit <b>/track-order</b> with <b>NV-2026-10042</b> or your newly created order number, then inspect <b>/orders</b> to test cancellation or return requests.",
    ]
    for wc in walkthrough_cust:
        story.append(Paragraph(f"• {wc}", s_bullet))

    story.append(Paragraph("E.2 Admin Console Evaluation Steps", s_h2))
    walkthrough_adm = [
        "<b>Step 1 — Executive Dashboard:</b> Sign in at <b>/admin/login</b> to inspect the 7 live KPI cards, 3 Chart.js analytics charts, and Low Stock Alerts table.",
        "<b>Step 2 — AI Auto-Categorize & Product CRUD:</b> Open <b>/admin/products/new</b>, enter a title and description, click <i>Auto</i> next to Category to test intelligent categorization, and save the new product.",
        "<b>Step 3 — Order Fulfillment & Notifications:</b> Open any order under <b>/admin/orders</b>, update its status to <i>Shipped</i> with a tracking note, and verify the customer notification in <b>instance/outbox/</b> and <b>/profile</b>.",
        "<b>Step 4 — Content Management & CSV Export:</b> Edit storefront copy in <b>/admin/content</b>, inspect <b>/admin/reports</b>, and download the live CSV ledger from <b>/admin/reports/export.csv</b>.",
    ]
    for wa in walkthrough_adm:
        story.append(Paragraph(f"• {wa}", s_bullet))

    doc.build(story, canvasmaker=NumberedCanvas)
    return out_pdf, page_tracker["count"]


def build_report_docx(diagrams: dict[str, Path]) -> Path:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Inches, Pt, RGBColor

    out_docx = DOCS_DIR / "NexaCart_Project_Report.docx"
    doc = Document()

    style_normal = doc.styles["Normal"]
    style_normal.font.name = "Calibri"
    style_normal.font.size = Pt(11)

    p_tag = doc.add_paragraph()
    p_tag.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_tag = p_tag.add_run("ACADEMIC & INDUSTRY SOFTWARE ENGINEERING PROJECT REPORT")
    r_tag.bold = True
    r_tag.font.color.rgb = RGBColor(0xD9, 0x77, 0x06)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_title = p_title.add_run("NEXACART\nAdvanced Full-Stack E-Commerce Shopping Website")
    r_title.bold = True
    r_title.font.size = Pt(22)
    r_title.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.add_run("Python Flask • MySQL 8.0 • Bootstrap 5 • Chart.js • Sandbox Payments • AI Shopping Concierge")

    hero_img = IMG_DIR / "hero-banner.png"
    if hero_img.exists():
        doc.add_picture(str(hero_img), width=Inches(6.0))

    doc.add_paragraph("\nSubmitted By: ____________________________    Roll No / ID: ________________")
    doc.add_paragraph("Department / College: ____________________    Guide Name: ___________________")
    doc.add_page_break()

    chapters = [
        ("Chapter 1: Abstract & Executive Summary",
         "NexaCart is a complete, production-ready full-stack e-commerce platform built with Python Flask, SQLAlchemy, MySQL 8.0, Bootstrap 5, and Chart.js. Every storefront workflow, calculation, authentication check, sandbox payment transaction, order tracking update, and admin management operation runs against a relational database with strict security validation."),
        ("Chapter 2: Problem Statement, Objectives & Feasibility",
         "Objectives:\n1) Deliver 18+ functional storefront, customer account, and policy pages.\n2) Enforce server-side pricing, coupon validation (WELCOME10, SAVE20, FLAT25), $100 free shipping threshold, and 8% sales tax.\n3) Design a normalized 20-table MySQL schema.\n4) Provide a role-based Admin Dashboard with KPIs, Chart.js analytics, and CSV reports.\n5) Integrate AI smart search, personalized recommendations, frequently bought together, AI shopping assistant, and auto-categorization.\n\nFeasibility: Technically, operationally, and economically viable using open-source Python, MySQL, Bootstrap 5, and Docker/Render deployment."),
        ("Chapter 3: Software Requirements & Technology Stack",
         "Frontend: HTML5, CSS3, ES6+ JavaScript, Bootstrap 5.3, Bootstrap Icons, Chart.js 4.4.\nBackend: Python 3.13, Flask 3.1, SQLAlchemy 2.0, Flask-Login, Flask-WTF CSRF, Gunicorn, ProxyFix.\nDatabase: MySQL 8.0 (PyMySQL) with SQLite local fallback mode.\nServices: Sandbox Payment Gateway, SMTP + In-App Email Outbox, Gemini AI + Local Semantic Engine, WhatsApp & Google Maps."),
        ("Chapter 4: System Architecture & Project Structure",
         "Follows a 3-Tier MVC + REST Application Factory architecture (app/__init__.py) with 7 blueprints (main, auth, cart, checkout, orders, api, admin) and modular services in app/utils/."),
    ]
    for heading, body in chapters:
        doc.add_heading(heading, level=1)
        doc.add_paragraph(body)

    doc.add_picture(str(diagrams["arch"]), width=Inches(6.2))
    doc.add_page_break()

    doc.add_heading("Chapter 5: MySQL Database Design (20 Tables)", level=1)
    doc.add_paragraph(
        "Core 17 tables: users, admins, addresses, categories, products, product_images, carts, cart_items, wishlists, "
        "wishlist_items, coupons, orders, order_items, payments, reviews, contact_messages, notifications.\n"
        "Supporting 3 tables: password_reset_tokens, order_tracking_events, site_contents."
    )
    doc.add_picture(str(diagrams["er"]), width=Inches(6.2))

    doc.add_heading("Chapter 6: Storefront, Cart & Checkout Workflow", level=1)
    doc.add_paragraph(
        "Covers Home, Shop (filters & sorting), Category, Product Detail, About, Contact, FAQ, Policy pages, Login, "
        "Register, Forgot/Reset Password, Profile, My Orders, Wishlist, Cart, Checkout, Order Tracking, Payment Success/Failure."
    )
    doc.add_picture(str(diagrams["flow"]), width=Inches(6.2))

    doc.add_heading("Chapter 7: Admin Console & AI Capabilities", level=1)
    doc.add_paragraph(
        "Admin Console (/admin) includes 7 KPIs, 3 Chart.js visualizations, Products CRUD, Inventory alerts, Categories, "
        "Customers, Orders/Returns/Refunds, Payments, Coupons, Reviews, Contact Messages, Website Content CMS, and CSV Export.\n"
        "AI capabilities include natural-language budget search, AI Concierge chat, Frequently Bought Together, Picked For You, and Admin Auto-Categorize."
    )

    doc.add_heading("Chapter 8: Security, SEO & REST API Reference", level=1)
    doc.add_paragraph(
        "Implements PBKDF2-SHA256 hashing, Flask-WTF CSRF tokens, parameterized SQLAlchemy queries, HTTP-only SameSite cookies, "
        "security headers, tokenized sandbox payments (never storing raw card PAN/CVV), XML sitemap, and robots.txt."
    )

    doc.add_heading("Chapter 9: Testing, Verification & Deployment", level=1)
    doc.add_paragraph(
        "All 15 automated pytest integration tests across test_auth.py, test_catalog_search.py, test_cart_wishlist.py, "
        "test_checkout_orders.py, and test_admin.py passed 100%. Configured for Docker Compose, Gunicorn (Procfile/wsgi.py), and Render (render.yaml)."
    )

    doc.add_heading("Chapter 10: Conclusion & Future Scope", level=1)
    doc.add_paragraph(
        "NexaCart delivers a scalable, secure e-commerce platform ready for academic demonstration and live deployment. "
        "Future enhancements include live Stripe/Razorpay webhooks, WebSocket chat, multi-currency localization, and CI/CD pipelines."
    )

    doc.add_page_break()
    doc.add_heading("Appendix A: UI/UX Design System & Client Scripts", level=1)
    doc.add_paragraph(
        "Uses Obsidian (#0F172A), Amber Gold (#F59E0B), Emerald (#059669), and Crimson (#DC2626) tokens with "
        "Plus Jakarta Sans + Inter fonts, tabular-nums pricing alignment, :user-invalid ARIA sync, fetchpriority='high' "
        "on the hero LCP banner, and loading='lazy' on off-screen product cards."
    )

    doc.add_heading("Appendix B: Core Workflows & Sandbox Gateway", level=1)
    doc.add_paragraph(
        "Guest carts and wishlists persist via signed session tokens and merge automatically on sign-in. Sandbox "
        "payments support Card (4242... approve, ...0002 decline), UPI, Digital Wallet, and Cash on Delivery while never "
        "storing raw card numbers or CVV codes."
    )

    doc.add_heading("Appendix C: Seeded Catalog & Promo Codes", level=1)
    doc.add_paragraph(
        "16 studio products across 5 departments (Electronics & Audio, Fashion & Carry, Home & Living, Fitness & Wellness, "
        "Everyday Accessories) plus active promo codes WELCOME10 (10% off $25+), SAVE20 (20% off $150+, max $60), and FLAT25 ($25 off $120+)."
    )

    doc.add_heading("Appendix D: Setup, Environment & Demo Credentials", level=1)
    doc.add_paragraph(
        "Customer Demo: customer@nexacart.demo / Customer@123\n"
        "Admin Console (/admin/login): admin@nexacart.demo / Admin@123\n"
        "Setup: python -m venv .venv && pip install -r requirements.txt && python run.py (or MySQL 8.0 via database/schema.sql + database/seed.sql)."
    )

    doc.save(out_docx)
    return out_docx


def build_presentation_pptx(diagrams: dict[str, Path]) -> Path:
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.util import Inches, Pt

    out_pptx = DOCS_DIR / "NexaCart_Project_Presentation.pptx"
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    NAVY = RGBColor(0x0F, 0x17, 0x2A)
    NAVY_SOFT = RGBColor(0x1E, 0x29, 0x3B)
    GOLD = RGBColor(0xF5, 0x9E, 0x0B)
    WHITE = RGBColor(0xFF, 0xFF, 0xFF)
    SLATE = RGBColor(0x33, 0x41, 0x55)
    LIGHT_BG = RGBColor(0xF8, 0xFA, 0xFC)
    EMERALD = RGBColor(0x05, 0x96, 0x69)

    def set_bg(slide, color):
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = color

    def add_header(slide, title: str, subtitle: str = "", dark: bool = False):
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
        bar.fill.solid()
        bar.fill.fore_color.rgb = GOLD
        bar.line.fill.background()

        tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.32), Inches(11.5), Inches(1.0))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = title
        r.font.size = Pt(28)
        r.font.bold = True
        r.font.color.rgb = WHITE if dark else NAVY
        if subtitle:
            p2 = tf.add_paragraph()
            r2 = p2.add_run()
            r2.text = subtitle
            r2.font.size = Pt(14)
            r2.font.color.rgb = GOLD if dark else SLATE

    def add_bullets(slide, left, top, width, height, items: list[str], dark: bool = False, font_size: int = 16):
        tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
        tf = tb.text_frame
        tf.word_wrap = True
        for i, text in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_after = Pt(10)
            r = p.add_run()
            r.text = f"•  {text}"
            r.font.size = Pt(font_size)
            r.font.color.rgb = WHITE if dark else SLATE

    def add_card(slide, left, top, width, height, title: str, body_lines: list[str], fill_color=WHITE, title_color=NAVY, text_color=SLATE):
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
        shape.line.color.rgb = GOLD
        shape.line.width = Pt(1.5)
        tf = shape.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.2)
        tf.margin_right = Inches(0.2)
        tf.margin_top = Inches(0.18)
        p0 = tf.paragraphs[0]
        r0 = p0.add_run()
        r0.text = title
        r0.font.size = Pt(16)
        r0.font.bold = True
        r0.font.color.rgb = title_color
        p0.space_after = Pt(8)
        for ln in body_lines:
            p = tf.add_paragraph()
            p.space_after = Pt(4)
            r = p.add_run()
            r.text = ln
            r.font.size = Pt(13)
            r.font.color.rgb = text_color

    # Slide 1
    s1 = prs.slides.add_slide(blank_layout)
    set_bg(s1, NAVY)
    hero_img = IMG_DIR / "hero-banner.png"
    if hero_img.exists():
        s1.shapes.add_picture(str(hero_img), Inches(6.6), Inches(1.4), width=Inches(6.1))
    tb1 = s1.shapes.add_textbox(Inches(0.75), Inches(1.5), Inches(5.6), Inches(4.5))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    r_ey = tf1.paragraphs[0].add_run()
    r_ey.text = "FULL-STACK E-COMMERCE PLATFORM"
    r_ey.font.size = Pt(13)
    r_ey.font.bold = True
    r_ey.font.color.rgb = GOLD
    p_t = tf1.add_paragraph()
    p_t.space_before = Pt(12)
    r_t = p_t.add_run()
    r_t.text = "NEXACART"
    r_t.font.size = Pt(42)
    r_t.font.bold = True
    r_t.font.color.rgb = WHITE
    p_d = tf1.add_paragraph()
    p_d.space_before = Pt(14)
    r_d = p_d.add_run()
    r_d.text = "Python Flask • MySQL 8.0 • Bootstrap 5 • Chart.js\nSandbox Payments • AI Shopping Concierge"
    r_d.font.size = Pt(17)
    r_d.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    # Slide 2
    s2 = prs.slides.add_slide(blank_layout)
    set_bg(s2, LIGHT_BG)
    add_header(s2, "Project Overview & Core Objectives", "Built as a real commercial platform — not a static mockup")
    add_card(s2, 0.65, 1.5, 3.85, 5.2, "Customer Experience", [
        "• 18+ functional storefront & account pages",
        "• Mega menu & live search suggestions",
        "• Category, price, stock & sort filters",
        "• Wishlist, reviews & recently viewed",
        "• Mobile-first responsive Bootstrap 5 UI",
    ])
    add_card(s2, 4.74, 1.5, 3.85, 5.2, "Commerce & Security", [
        "• Server-verified cart, coupons & 8% tax",
        "• Free shipping above $100 ($12 flat below)",
        "• Sandbox Gateway (Card, UPI, Wallet, COD)",
        "• PBKDF2-SHA256 hashing & CSRF tokens",
        "• Live order tracking, cancel & returns",
    ])
    add_card(s2, 8.83, 1.5, 3.85, 5.2, "Admin & AI Intelligence", [
        "• Protected /admin console with 7 KPIs",
        "• 3 Chart.js revenue & status charts",
        "• Product, inventory & coupon CRUD",
        "• AI Concierge & natural-language search",
        "• CSV sales report export & CMS editor",
    ])

    # Slide 3
    s3 = prs.slides.add_slide(blank_layout)
    set_bg(s3, LIGHT_BG)
    add_header(s3, "Technology Stack", "Modern full-stack architecture across UI, API, database, and deployment")
    add_card(s3, 0.65, 1.5, 5.85, 2.5, "Frontend & Visualization", [
        "• HTML5, CSS3, ES6+ JavaScript, AJAX / Fetch API",
        "• Bootstrap 5.3 + Bootstrap Icons + Google Fonts",
        "• Chart.js 4.4 for Admin executive analytics",
        "• Modern Web Guidance: :user-invalid, autofill, fetchpriority",
    ])
    add_card(s3, 6.83, 1.5, 5.85, 2.5, "Backend & Middleware", [
        "• Python 3.13 + Flask 3.1 Application Factory",
        "• 7 Blueprints (main, auth, cart, checkout, orders, api, admin)",
        "• Flask-Login, Flask-WTF CSRFProtect, Werkzeug ProxyFix",
        "• Gunicorn WSGI server for production hosting",
    ])
    add_card(s3, 0.65, 4.3, 5.85, 2.5, "Database & Data Layer", [
        "• MySQL 8.0 primary schema (database/schema.sql)",
        "• SQLAlchemy 2.0 ORM + PyMySQL driver",
        "• 20 relational tables with foreign keys & FULLTEXT index",
        "• Zero-config SQLite fallback for local preview",
    ])
    add_card(s3, 6.83, 4.3, 5.85, 2.5, "Integrations & AI", [
        "• Sandbox Payment Gateway (Card/UPI/Wallet/COD)",
        "• SMTP Email Service + In-App Notification Table",
        "• Gemini AI API + Local Semantic Commerce Engine",
        "• WhatsApp Support Link & Google Maps Embed",
    ])

    # Slide 4
    s4 = prs.slides.add_slide(blank_layout)
    set_bg(s4, LIGHT_BG)
    add_header(s4, "3-Tier System Architecture", "Clean separation of presentation, business logic, and relational data")
    s4.shapes.add_picture(str(diagrams["arch"]), Inches(0.65), Inches(1.4), width=Inches(12.0))

    # Slide 5
    s5 = prs.slides.add_slide(blank_layout)
    set_bg(s5, LIGHT_BG)
    add_header(s5, "MySQL Database Design (20 Tables)", "Normalized 3NF schema with foreign keys, check constraints, and indexes")
    s5.shapes.add_picture(str(diagrams["er"]), Inches(0.65), Inches(1.4), width=Inches(12.0))

    # Slide 6
    s6 = prs.slides.add_slide(blank_layout)
    set_bg(s6, LIGHT_BG)
    add_header(s6, "Customer Storefront & Catalog", "16 seeded products across 5 departments with real-time filtering")
    add_bullets(s6, 0.65, 1.5, 6.4, 5.3, [
        "Home Page: Hero showcase, trust pillars, featured categories, bestsellers, new arrivals, AI 'Picked For You', and recently viewed.",
        "Shop & Category Pages: Multi-criteria filtering (category, min/max price, in-stock, on-sale), sorting, and pagination.",
        "Product Detail Pages: Multi-angle gallery, technical specification table, stock badges, and verified customer reviews.",
        "SEO & Performance: Clean URL slugs, Open Graph tags, dynamic /sitemap.xml, /robots.txt, lazy loading, and LCP priority.",
    ])
    sample_prod = IMG_DIR / "products" / "aether-anc-headphones.png"
    if sample_prod.exists():
        s6.shapes.add_picture(str(sample_prod), Inches(7.5), Inches(1.55), width=Inches(5.0))

    # Slide 7
    s7 = prs.slides.add_slide(blank_layout)
    set_bg(s7, NAVY)
    add_header(s7, "Checkout & Sandbox Payment Flow", "Atomic stock checks, coupon validation, and failure/retry recovery", dark=True)
    s7.shapes.add_picture(str(diagrams["flow"]), Inches(0.65), Inches(1.5), width=Inches(12.0))
    add_bullets(s7, 0.65, 5.3, 12.0, 1.7, [
        "Supports WELCOME10 (10% off), SAVE20 (20% off $150+, max $60), and FLAT25 ($25 off $120+).",
        "Raw card numbers and CVVs are NEVER persisted — only gateway transaction ID, card brand, and last 4 digits.",
    ], dark=True, font_size=15)

    # Slide 8
    s8 = prs.slides.add_slide(blank_layout)
    set_bg(s8, LIGHT_BG)
    add_header(s8, "AI-Powered Commerce Features", "Dual-mode architecture: Gemini API with deterministic local fallback")
    add_card(s8, 0.65, 1.55, 5.85, 2.45, "1. Smart Natural-Language Search", [
        "Understands budget intent like 'wireless headphones under $260' and expands synonyms (earbuds, ANC, audio) across titles, brands, and tags.",
    ])
    add_card(s8, 6.83, 1.55, 5.85, 2.45, "2. AI Shopping Concierge", [
        "Floating chat widget answers budget, gift, promo code, and shipping questions with clickable product cards.",
    ])
    add_card(s8, 0.65, 4.3, 5.85, 2.45, "3. Recommendations & Co-Occurrence", [
        "'Frequently Bought Together' analyzes order_items co-purchases; 'Picked For You' weights recently viewed and past orders.",
    ])
    add_card(s8, 6.83, 4.3, 5.85, 2.45, "4. Intelligent Product Categorizer", [
        "Admin product form includes an 'Auto' AI button that predicts the best department and search tags from title + description.",
    ])

    # Slide 9
    s9 = prs.slides.add_slide(blank_layout)
    set_bg(s9, LIGHT_BG)
    add_header(s9, "Admin Console & Business Analytics", "Complete store control at /admin protected by dedicated admin auth")
    add_bullets(s9, 0.65, 1.5, 12.0, 5.3, [
        "Executive KPIs: Total Revenue, Total Orders, Total Customers, Total Products, Pending Orders, Completed Orders, and Low Stock Alerts.",
        "Interactive Chart.js Analytics: 10-Day Revenue Trend line chart, Order Status doughnut chart, and Revenue by Department bar chart.",
        "Operations Suite: Products CRUD, inline Inventory threshold updates, Categories, Customers RBAC, Orders/Tracking/Returns/Refunds.",
        "Marketing & Content: Coupons manager, Review moderation, Support Message replies with email notifications, Site Content CMS, and CSV Sales Export.",
    ])

    # Slide 10
    s10 = prs.slides.add_slide(blank_layout)
    set_bg(s10, LIGHT_BG)
    add_header(s10, "Application & Database Security", "Defense-in-depth across authentication, sessions, inputs, and payments")
    add_card(s10, 0.65, 1.55, 3.85, 5.1, "Auth & Access Control", [
        "• PBKDF2-SHA256 password hashing (1M iterations)",
        "• Separate admins table & @admin_required guard",
        "• SHA-256 hashed 1-hour password reset tokens",
        "• Role-based customer/VIP/staff/admin control",
    ])
    add_card(s10, 4.74, 1.55, 3.85, 5.1, "Web & Input Hardening", [
        "• Flask-WTF CSRF tokens on forms & AJAX requests",
        "• SQLAlchemy ORM parameterized queries (anti-SQLi)",
        "• Jinja2 auto-escaping + security response headers",
        "• HTTP-only SameSite=Lax session cookies",
    ])
    add_card(s10, 8.83, 1.55, 3.85, 5.1, "Payment Privacy", [
        "• Sandbox mode isolates card/UPI validation",
        "• Never persists raw PAN, CVV, or expiry",
        "• Stores only tokenized TXN ID & masked last4",
        "• Environment variables keep secrets out of Git",
    ])

    # Slide 11
    s11 = prs.slides.add_slide(blank_layout)
    set_bg(s11, LIGHT_BG)
    add_header(s11, "Automated Testing & Verification", "15/15 Pytest integration tests passing + live HTTP route checks")
    add_card(s11, 0.65, 1.55, 5.85, 5.1, "Automated Pytest Suite (15 Passed)", [
        "• test_auth.py: Registration, hashing, login, password reset (3/3)",
        "• test_catalog_search.py: All routes, AI search, filters, reviews (5/5)",
        "• test_cart_wishlist.py: Cart math, SAVE20 coupon, tax, wishlist (2/2)",
        "• test_checkout_orders.py: Decline 0002, retry success, cancel (1/1)",
        "• test_admin.py: Auth guard, CRUD, AI categorize, CSV export (4/4)",
    ], fill_color=WHITE, title_color=EMERALD)
    add_card(s11, 6.83, 1.55, 5.85, 5.1, "Environment & Diagnostics", [
        "• scripts/health_check.py verifies DB ping, catalog, and all 32 product images",
        "• Live HTTP 200 verified on storefront, product pages, API, and admin login",
        "• Tested over local Wi-Fi on mobile browser (responsive layout verified)",
        "• Ready for MySQL 8.0 via schema.sql + seed.sql",
    ])

    # Slide 12
    s12 = prs.slides.add_slide(blank_layout)
    set_bg(s12, NAVY)
    add_header(s12, "Deployment Readiness & Conclusion", "Ready for Docker, Render, Railway, or VPS hosting", dark=True)
    add_card(s12, 0.65, 1.6, 5.85, 4.7, "Production Artifacts Included", [
        "• Procfile & wsgi.py (Gunicorn multi-worker WSGI)",
        "• Dockerfile & docker-compose.yml (App + MySQL 8.0)",
        "• render.yaml (One-click Render Blueprint)",
        "• DEPLOYMENT.md & TESTING.md documentation",
    ], fill_color=NAVY_SOFT, title_color=GOLD, text_color=WHITE)
    add_card(s12, 6.83, 1.6, 5.85, 4.7, "Thank You & Live Demo Credentials", [
        "• Storefront Customer: customer@nexacart.demo / Customer@123",
        "• Admin Console (/admin/login): admin@nexacart.demo / Admin@123",
        "• Promo Codes: WELCOME10, SAVE20, FLAT25",
        "• Sandbox Cards: 4242... (Approve) | ...0002 (Decline Test)",
    ], fill_color=NAVY_SOFT, title_color=GOLD, text_color=WHITE)

    prs.save(out_pptx)
    return out_pptx


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Generate NexaCart diagrams, PDF/DOCX reports, and PPTX deck.")
    parser.add_argument("--report-only", action="store_true", help="Generate only PDF and DOCX reports (skip PPTX).")
    args = parser.parse_args()

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    diagrams = generate_diagrams()
    print(f"Diagrams generated: {list(diagrams.keys())}")
    pdf_path, pdf_pages = build_report_pdf(diagrams)
    print(f"PDF Report saved  : {pdf_path} ({pdf_pages} pages)")
    docx_path = build_report_docx(diagrams)
    print(f"DOCX Report saved : {docx_path}")
    if not args.report_only:
        try:
            pptx_path = build_presentation_pptx(diagrams)
            print(f"PPTX Slides saved : {pptx_path}")
        except PermissionError:
            print("PPTX skipped      : NexaCart_Project_Presentation.pptx is open in another app.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
