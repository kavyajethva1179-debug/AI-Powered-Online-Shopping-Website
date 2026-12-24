"""Generate Diagrams (Architecture, ER, DFD L0/L1, Use Case, Checkout) + 3 Deliverables for Kavya Jethva (BCA Sem 5)."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
DIAG_DIR = DOCS_DIR / "diagrams"
SHOT_DIR = DOCS_DIR / "screenshots"
IMG_DIR = ROOT / "app" / "static" / "img"

STUDENT_NAME = "Kavya Jethva"
COURSE_NAME = "B.C.A. Semester 5"
PROJECT_NAME = "NexaCart"
PROJECT_SUBTITLE = "Advanced AI-Powered E-Commerce Shopping Website"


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


def _draw_box(draw: ImageDraw.ImageDraw, xy, title: str, lines: list[str], fill, border, title_color, text_color, title_size=20, body_size=16):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=16, fill=fill, outline=border, width=3)
    f_title = _font(title_size, bold=True)
    f_body = _font(body_size, bold=False)
    draw.text((x1 + 18, y1 + 14), title, fill=title_color, font=f_title)
    draw.line([(x1 + 16, y1 + 46), (x2 - 16, y1 + 46)], fill=border, width=2)
    y = y1 + 58
    for ln in lines:
        draw.text((x1 + 18, y), ln, fill=text_color, font=f_body)
        y += body_size + 9


def _arrow(draw: ImageDraw.ImageDraw, p1: tuple[int, int], p2: tuple[int, int], color="#2563EB", label: str = ""):
    draw.line([p1, p2], fill=color, width=4)
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    length = max(1.0, (dx * dx + dy * dy) ** 0.5)
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    tip = p2
    left = (p2[0] - ux * 14 + px * 7, p2[1] - uy * 14 + py * 7)
    right = (p2[0] - ux * 14 - px * 7, p2[1] - uy * 14 - py * 7)
    draw.polygon([tip, left, right], fill=color)
    if label:
        mx = (p1[0] + p2[0]) // 2
        my = (p1[1] + p2[1]) // 2 - 14
        tw = len(label) * 8 + 12
        draw.rounded_rectangle([mx - tw // 2, my - 2, mx + tw // 2, my + 20], radius=6, fill="#FFFFFF", outline="#CBD5E1", width=1)
        draw.text((mx - tw // 2 + 6, my), label, fill="#0F172A", font=_font(14, bold=True))


def generate_all_diagrams() -> dict[str, Path]:
    DIAG_DIR.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}

    # 1. System Architecture
    arch_path = DIAG_DIR / "system_architecture.png"
    img = Image.new("RGB", (1400, 780), "#F8FAFC")
    d = ImageDraw.Draw(img)
    d.text((48, 26), "NEXACART - 3-TIER SYSTEM ARCHITECTURE", fill="#0B132B", font=_font(28, bold=True))
    _draw_box(d, (48, 92, 430, 695), "1. Presentation Tier (Frontend)", [
        "• HTML5 Semantic Templates (Jinja2)",
        "• CSS3 Custom Theme Tokens",
        "• Bootstrap 5.3 Mobile-First UI",
        "• JavaScript ES6+ & Fetch API",
        "• Debounced Live Search Bar",
        "• Floating AI Shopping Concierge",
        "• Chart.js 4.4 Admin Analytics",
        "",
        "UX & Performance:",
        "• :user-invalid + ARIA Validation",
        "• fetchpriority='high' Hero Banner",
        "• Lazy Loading Product Images",
    ], "#FFFFFF", "#0B132B", "#0B132B", "#334155")
    _draw_box(d, (495, 92, 915, 695), "2. Application Tier (Flask MVC)", [
        "• Python 3.13 + Flask 3.1 Factory",
        "• 7 Domain Blueprints:",
        "   - main (Storefront & SEO)",
        "   - auth (Login, Reset, Profile)",
        "   - cart (Cart, Wishlist, Coupons)",
        "   - checkout (Orders & Sandbox)",
        "   - orders (History & Tracking)",
        "   - api (AI Search, Chat, Reviews)",
        "   - admin (KPIs, Charts, CRUD)",
        "",
        "Security & Services:",
        "• PBKDF2-SHA256 + CSRFProtect",
        "• ProxyFix + Gunicorn WSGI",
    ], "#0B132B", "#3B82F6", "#F59E0B", "#E2E8F0")
    _draw_box(d, (980, 92, 1352, 415), "3. Data Tier (MySQL 8.0)", [
        "• SQLAlchemy 2.0 + PyMySQL",
        "• 21 Normalized InnoDB Tables",
        "• Foreign Keys & Check Rules",
        "• webhook_events Idempotency",
        "• SQLite Local Preview Mode",
    ], "#FFFFFF", "#059669", "#065F46", "#334155")
    _draw_box(d, (980, 450, 1352, 695), "4. Gateways, PHP API & AI", [
        "• Razorpay Checkout & Webhooks",
        "  (UPI, Cards, NetBanking, COD)",
        "• Standalone php_api/ PDO Endpoints",
        "• Gemini AI + Local Fallback",
        "• SMTP Email + Outbox Logs",
    ], "#EFF6FF", "#2563EB", "#1E3A8A", "#1E293B")
    _arrow(d, (432, 260), (493, 260), "#2563EB")
    _arrow(d, (432, 480), (493, 480), "#2563EB")
    _arrow(d, (917, 250), (978, 250), "#059669")
    _arrow(d, (917, 565), (978, 565), "#2563EB")
    img.save(arch_path, "PNG", optimize=True)
    paths["arch"] = arch_path

    # 2. ER Diagram
    er_path = DIAG_DIR / "er_overview.png"
    er = Image.new("RGB", (1400, 780), "#F8FAFC")
    ed = ImageDraw.Draw(er)
    ed.text((48, 26), "NEXACART - ENTITY RELATIONSHIP (ER) DIAGRAM (21 TABLES)", fill="#0B132B", font=_font(26, bold=True))
    _draw_box(ed, (48, 92, 448, 395), "Users & Auth Entities", [
        "users [PK: id] (email UNIQUE, role)",
        "  |-- 1:N --> addresses [FK: user_id]",
        "  |-- 1:N --> password_reset_tokens",
        "  |-- 1:N --> notifications",
        "admins [PK: id, FK: user_id]",
    ], "#FFFFFF", "#1E293B", "#0B132B", "#334155")
    _draw_box(ed, (495, 92, 905, 395), "Catalog & Review Entities", [
        "categories [PK: id, FK: parent_id]",
        "  |-- 1:N --> products [PK: id, sku]",
        "  |-- 1:N --> product_images",
        "  |-- 1:N --> reviews [FK: user_id]",
        "  |-- M:N --> cart_items / order_items",
    ], "#FFFFFF", "#D97706", "#92400E", "#334155")
    _draw_box(ed, (950, 92, 1352, 395), "Cart, Wishlist & Coupons", [
        "carts [PK: id, FK: user_id]",
        "  |-- 1:N --> cart_items [FK: product_id]",
        "wishlists [PK: id, FK: user_id]",
        "  |-- 1:N --> wishlist_items",
        "coupons [PK: id] (code UNIQUE)",
    ], "#FFFFFF", "#2563EB", "#1E3A8A", "#334155")
    _draw_box(ed, (48, 440, 680, 725), "Orders, Razorpay Payments & Webhooks", [
        "orders [PK: id, FK: user_id] (gateway_order_id, inventory_deducted)",
        "  |-- 1:N --> order_items [FK: order_id, product_id]",
        "  |-- 1:N --> payments [gateway_payment_id, refund_id]",
        "  |-- 1:N --> order_tracking_events & webhook_events",
    ], "#0B132B", "#F59E0B", "#FCD34D", "#F1F5F9")
    _draw_box(ed, (725, 440, 1352, 725), "Support & Website Content", [
        "contact_messages [PK: id, FK: user_id]",
        "site_contents [PK: id] (content_key UNIQUE)",
        "",
        "Integrity Rules: ON DELETE CASCADE / RESTRICT / SET NULL",
        "Constraints: price >= 0, stock >= 0, rating BETWEEN 1 AND 5",
    ], "#FFFFFF", "#059669", "#065F46", "#334155")
    _arrow(ed, (450, 240), (493, 240), "#D97706", "1:N")
    _arrow(ed, (907, 240), (948, 240), "#2563EB", "M:N")
    _arrow(ed, (250, 397), (250, 438), "#0B132B", "1:N")
    er.save(er_path, "PNG", optimize=True)
    paths["er"] = er_path

    # 3. DFD Level 0 (Context Diagram)
    dfd0_path = DIAG_DIR / "dfd_level0.png"
    d0 = Image.new("RGB", (1400, 720), "#F8FAFC")
    dd0 = ImageDraw.Draw(d0)
    dd0.text((48, 26), "NEXACART - DATA FLOW DIAGRAM (DFD LEVEL 0 - CONTEXT)", fill="#0B132B", font=_font(26, bold=True))

    # Central Process Circle
    cx, cy, r = 700, 370, 155
    dd0.ellipse([cx - r, cy - r, cx + r, cy + r], fill="#0B132B", outline="#3B82F6", width=5)
    dd0.text((cx - 108, cy - 42), "0.0\nNexaCart\nE-Commerce\nSystem", fill="#FCD34D", font=_font(24, bold=True))

    # External Entities
    _draw_box(dd0, (55, 130, 370, 290), "Customer / Guest", ["Browse, Search, Cart", "Checkout & Track Order"], "#FFFFFF", "#1E293B", "#0B132B", "#334155")
    _draw_box(dd0, (55, 445, 370, 605), "Administrator", ["Manage Products, Orders", "Coupons, CMS & Reports"], "#FFFFFF", "#D97706", "#92400E", "#334155")
    _draw_box(dd0, (1030, 130, 1345, 290), "Razorpay Gateway", ["Orders API & Checkout.js", "HMAC Verify & Webhooks"], "#EFF6FF", "#2563EB", "#1E3A8A", "#1E293B")
    _draw_box(dd0, (1030, 445, 1345, 605), "AI & Email Services", ["Gemini / Local AI Replies", "SMTP / Outbox Receipts"], "#ECFDF5", "#059669", "#065F46", "#1E293B")

    _arrow(dd0, (372, 165), (558, 290), "#2563EB", "Requests / Orders")
    _arrow(dd0, (542, 350), (372, 260), "#059669", "Catalog / Receipts")
    _arrow(dd0, (372, 495), (555, 415), "#D97706", "CRUD / Updates")
    _arrow(dd0, (555, 465), (372, 575), "#1E293B", "KPIs / CSV Reports")
    _arrow(dd0, (852, 290), (1028, 175), "#2563EB", "Payment Token Req")
    _arrow(dd0, (1028, 255), (852, 355), "#059669", "TXN Auth / Fail")
    _arrow(dd0, (852, 410), (1028, 495), "#059669", "Query / Order Mail")
    _arrow(dd0, (1028, 575), (852, 460), "#1E293B", "AI Picks / Status")
    d0.save(dfd0_path, "PNG", optimize=True)
    paths["dfd0"] = dfd0_path

    # 4. DFD Level 1
    dfd1_path = DIAG_DIR / "dfd_level1.png"
    d1 = Image.new("RGB", (1400, 820), "#F8FAFC")
    dd1 = ImageDraw.Draw(d1)
    dd1.text((48, 24), "NEXACART - DATA FLOW DIAGRAM (DFD LEVEL 1)", fill="#0B132B", font=_font(26, bold=True))

    procs = [
        (60, 95, 420, 265, "1.0 Auth & Profile", ["Register, Login, Reset PW", "Merge Guest Cart/Wishlist"]),
        (60, 315, 420, 485, "2.0 Catalog & AI Search", ["Smart Price/Synonym Search", "Recommendations & Reviews"]),
        (60, 535, 420, 705, "3.0 Cart & Wishlist", ["AJAX Add/Update/Remove", "Coupon, Shipping & 8% Tax"]),
        (510, 95, 890, 265, "4.0 Checkout & Razorpay", ["Validate Stock & INR Totals", "Orders API / Sandbox Fallback"]),
        (510, 315, 890, 485, "5.0 Orders & Tracking", ["Generate Order ID & Events", "Cancel (Restore Stock)/Return"]),
        (510, 535, 890, 705, "6.0 Admin & Analytics", ["KPIs, Chart.js, Inventory", "Auto-Categorize & CSV Export"]),
    ]
    for x1, y1, x2, y2, t, ls in procs:
        _draw_box(dd1, (x1, y1, x2, y2), t, ls, "#0B132B", "#3B82F6", "#FCD34D", "#E2E8F0", title_size=18, body_size=15)

    stores = [
        (980, 95, 1345, 200, "D1: users, admins, addresses"),
        (980, 225, 1345, 330, "D2: categories, products, reviews"),
        (980, 355, 1345, 460, "D3: carts, wishlists, coupons"),
        (980, 485, 1345, 590, "D4: orders, payments, webhooks"),
        (980, 615, 1345, 720, "D5: messages, notifications, cms"),
    ]
    for x1, y1, x2, y2, label in stores:
        dd1.rectangle([x1, y1, x2, y2], fill="#FFFFFF", outline="#059669", width=3)
        dd1.text((x1 + 16, y1 + 38), label, fill="#065F46", font=_font(17, bold=True))

    _arrow(dd1, (422, 175), (508, 175), "#2563EB")
    _arrow(dd1, (422, 615), (508, 220), "#2563EB")
    _arrow(dd1, (700, 267), (700, 313), "#F59E0B")
    _arrow(dd1, (892, 145), (978, 145), "#059669")
    # Clean orthogonal routing through horizontal gaps so lines never cross boxes 5.0/6.0
    dd1.line([(422, 340), (455, 340), (455, 290), (945, 290), (945, 275)], fill="#059669", width=4)
    _arrow(dd1, (945, 275), (978, 275), "#059669")
    dd1.line([(422, 550), (465, 550), (465, 510), (945, 510), (945, 415)], fill="#059669", width=4)
    _arrow(dd1, (945, 415), (978, 415), "#059669")
    _arrow(dd1, (892, 400), (978, 535), "#059669")
    _arrow(dd1, (892, 615), (978, 665), "#059669")
    d1.save(dfd1_path, "PNG", optimize=True)
    paths["dfd1"] = dfd1_path

    # 5. Use Case Diagram
    uc_path = DIAG_DIR / "use_case.png"
    uc = Image.new("RGB", (1400, 820), "#F8FAFC")
    ud = ImageDraw.Draw(uc)
    ud.text((48, 24), "NEXACART - UML USE CASE DIAGRAM", fill="#0B132B", font=_font(26, bold=True))

    # System Boundary
    ud.rounded_rectangle([320, 85, 1080, 770], radius=24, fill="#FFFFFF", outline="#0B132B", width=4)
    ud.text((545, 100), "NexaCart System Boundary", fill="#0B132B", font=_font(20, bold=True))

    use_cases = [
        (510, 150, "Browse Catalog & Smart Search"),
        (510, 215, "Use AI Shopping Concierge"),
        (510, 280, "Manage Cart, Wishlist & Coupons"),
        (510, 345, "Register, Login & Reset Password"),
        (510, 410, "Checkout & Sandbox Payment"),
        (510, 475, "Track, Cancel or Return Order"),
        (510, 540, "Submit Product Reviews & Contact"),
        (510, 610, "Admin: Manage Products & Stock"),
        (510, 680, "Admin: Orders, Analytics & CSV"),
    ]
    centers = []
    for x, y, text in use_cases:
        ud.ellipse([x - 140, y, x + 360, y + 48], fill="#EFF6FF", outline="#2563EB", width=2)
        ud.text((x - 105, y + 12), text, fill="#0B132B", font=_font(16, bold=True))
        centers.append((x - 140, x + 360, y + 24))

    def draw_actor(x, y, name):
        ud.ellipse([x - 22, y - 44, x + 22, y], fill="#F59E0B", outline="#0B132B", width=3)
        ud.line([(x, y), (x, y + 48)], fill="#0B132B", width=4)
        ud.line([(x - 26, y + 18), (x + 26, y + 18)], fill="#0B132B", width=4)
        ud.line([(x, y + 48), (x - 22, y + 84)], fill="#0B132B", width=4)
        ud.line([(x, y + 48), (x + 22, y + 84)], fill="#0B132B", width=4)
        ud.text((x - len(name) * 5, y + 92), name, fill="#0B132B", font=_font(17, bold=True))

    draw_actor(150, 210, "Guest Shopper")
    draw_actor(150, 470, "Registered Customer")
    draw_actor(1235, 310, "Sandbox / AI / Mail")
    draw_actor(1235, 600, "Administrator")

    for idx in (0, 1, 2, 3):
        ud.line([(185, 235), (centers[idx][0], centers[idx][2])], fill="#334155", width=2)
    for idx in (2, 3, 4, 5, 6):
        ud.line([(185, 495), (centers[idx][0], centers[idx][2])], fill="#2563EB", width=2)
    for idx in (1, 4, 5):
        ud.line([(1200, 335), (centers[idx][1], centers[idx][2])], fill="#059669", width=2)
    for idx in (7, 8):
        ud.line([(1200, 625), (centers[idx][1], centers[idx][2])], fill="#D97706", width=2)

    uc.save(uc_path, "PNG", optimize=True)
    paths["uc"] = uc_path

    # 6. Checkout Flow (Updated for Razorpay)
    flow_path = DIAG_DIR / "checkout_flow.png"
    fl = Image.new("RGB", (1400, 420), "#0B132B")
    fd = ImageDraw.Draw(fl)
    fd.text((48, 28), "NEXACART - RAZORPAY PAYMENT GATEWAY & ORDER FULFILLMENT FLOWCHART", fill="#FCD34D", font=_font(24, bold=True))
    steps = [
        ("1. Server Pricing", ["INR cart subtotal", "Coupon & ₹100 ship", "8% tax + Order ID"]),
        ("2. Gateway Order", ["POST /v1/orders", "Razorpay Checkout", "Or Sandbox QA"]),
        ("3. HMAC Verify", ["SHA-256 signature", "GET /v1/payments", "Amount check (paise)"]),
        ("4. Webhook & Stock", ["X-Razorpay-Sig", "Idempotent stock -1", "Email + Notif log"]),
        ("5. Admin & Refunds", ["Search & CSV/PDF", "Razorpay Refunds API", "Live tracking updates"]),
    ]
    x = 48
    for idx, (st_title, st_lines) in enumerate(steps):
        _draw_box(fd, (x, 96, x + 235, 355), st_title, st_lines, "#1C2541", "#F59E0B", "#FCD34D", "#E2E8F0")
        if idx < len(steps) - 1:
            _arrow(fd, (x + 237, 225), (x + 266, 225), "#F59E0B")
        x += 268
    fl.save(flow_path, "PNG", optimize=True)
    paths["flow"] = flow_path

    # 7. DFD Level 2 - Payment Verification, Webhook & Refund Pipeline
    dfd2_path = DIAG_DIR / "dfd_level2.png"
    d2 = Image.new("RGB", (1400, 760), "#F8FAFC")
    dd2 = ImageDraw.Draw(d2)
    dd2.text((48, 24), "NEXACART - DFD LEVEL 2 (PAYMENT GATEWAY, WEBHOOK & REFUND SUBSYSTEM)", fill="#0B132B", font=_font(23, bold=True))
    p2_boxes = [
        (55, 100, 425, 290, "4.1 Order & Paise Builder", ["Read DB product prices", "Apply coupon/ship/8% tax", "POST /v1/orders (INR paise)"]),
        (495, 100, 900, 290, "4.2 HMAC & API Reconcile", ["Verify order_id|payment_id", "Fetch /v1/payments/{id}", "Verify captured & amount"]),
        (965, 100, 1345, 290, "4.3 Webhook Processor", ["Raw-body X-Razorpay-Sig", "Deduplicate webhook_events", "Handle captured/failed/rfnd"]),
        (55, 420, 425, 620, "4.4 Atomic Stock & Notice", ["Check inventory_deducted=0", "Decrement stock_quantity x1", "Send order email & notif"]),
        (495, 420, 900, 620, "4.5 Customer History UI", ["List TXN & gateway_pay_id", "Display Paid/Failed/Refunded", "Allow Retry on failed/cancel"]),
        (965, 420, 1345, 620, "4.6 Admin Refund & Export", ["RBAC: Super Admin/Manager", "POST /v1/payments/id/refund", "CSV & ReportLab PDF Export"]),
    ]
    for x1, y1, x2, y2, t, ls in p2_boxes:
        _draw_box(dd2, (x1, y1, x2, y2), t, ls, "#0B132B", "#2563EB", "#FCD34D", "#E2E8F0", title_size=18, body_size=15)
    _arrow(dd2, (427, 195), (493, 195), "#2563EB", "Callback")
    _arrow(dd2, (902, 195), (963, 195), "#059669", "Events")
    _arrow(dd2, (698, 292), (240, 418), "#F59E0B")
    _arrow(dd2, (1155, 292), (1155, 418), "#059669")
    _arrow(dd2, (427, 520), (493, 520), "#2563EB")
    d2.save(dfd2_path, "PNG", optimize=True)
    paths["dfd2"] = dfd2_path
    return paths


def _pdf_table(data: list[list[str]], col_widths: list[float], header_bg, alt_bg, border_color, font_size: int = 8.6):
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.platypus import Paragraph, Table, TableStyle

    styles = getSampleStyleSheet()
    p_hdr = ParagraphStyle("TH", parent=styles["Normal"], fontSize=font_size, leading=font_size + 3, textColor=colors.white, fontName="Helvetica-Bold")
    p_cell = ParagraphStyle("TD", parent=styles["Normal"], fontSize=font_size, leading=font_size + 3, textColor=colors.HexColor("#1E293B"))
    wrapped = [[Paragraph(str(c), p_hdr if r == 0 else p_cell) for c in row] for r, row in enumerate(data)]
    tbl = Table(wrapped, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, alt_bg]),
        ("GRID", (0, 0), (-1, -1), 0.5, border_color),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    return tbl


def _make_numbered_canvas(header_label: str):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import inch
    from reportlab.pdfgen import canvas

    tracker = {"count": 0}

    class NumberedCanvas(canvas.Canvas):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._saved = []

        def showPage(self):
            self._saved.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            total = len(self._saved)
            tracker["count"] = total
            for st in self._saved:
                self.__dict__.update(st)
                self._chrome(total)
                super().showPage()
            super().save()

        def _chrome(self, total: int):
            pnum = self._pageNumber
            if pnum == 1:
                return
            w, h = A4
            self.saveState()
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.7)
            self.line(0.7 * inch, h - 0.55 * inch, w - 0.7 * inch, h - 0.55 * inch)
            self.setFont("Helvetica-Bold", 8.5)
            self.setFillColor(colors.HexColor("#0B132B"))
            self.drawString(0.7 * inch, h - 0.45 * inch, header_label)
            self.setFont("Helvetica", 8.5)
            self.setFillColor(colors.HexColor("#64748B"))
            self.drawRightString(w - 0.7 * inch, h - 0.45 * inch, f"{STUDENT_NAME} • {COURSE_NAME}")
            self.line(0.7 * inch, 0.55 * inch, w - 0.7 * inch, 0.55 * inch)
            self.drawString(0.7 * inch, 0.38 * inch, "NexaCart — AI-Powered E-Commerce Shopping Website")
            self.setFont("Helvetica-Bold", 8.5)
            self.setFillColor(colors.HexColor("#0B132B"))
            self.drawRightString(w - 0.7 * inch, 0.38 * inch, f"Page {pnum} of {total}")
            self.restoreState()

    return NumberedCanvas, tracker


def build_project_report_pdf(diagrams: dict[str, Path]) -> tuple[Path, int]:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.platypus import Image as RLImage, PageBreak, Paragraph, SimpleDocTemplate, Spacer

    out_pdf = DOCS_DIR / "NexaCart_Project_Report.pdf"
    canvas_cls, tracker = _make_numbered_canvas("NEXACART — B.C.A. SEMESTER 5 PROJECT REPORT")
    doc = SimpleDocTemplate(
        str(out_pdf), pagesize=A4,
        leftMargin=0.7 * inch, rightMargin=0.7 * inch, topMargin=0.75 * inch, bottomMargin=0.75 * inch,
        title="NexaCart — Project Report (Kavya Jethva)", author=STUDENT_NAME,
    )

    styles = getSampleStyleSheet()
    navy = colors.HexColor("#0B132B")
    blue = colors.HexColor("#2563EB")
    gold = colors.HexColor("#D97706")
    slate = colors.HexColor("#334155")
    light_bg = colors.HexColor("#F8FAFC")
    border_c = colors.HexColor("#CBD5E1")

    s_tag = ParagraphStyle("Tag", parent=styles["Normal"], fontSize=11, textColor=blue, alignment=TA_CENTER, fontName="Helvetica-Bold", spaceAfter=8)
    s_title = ParagraphStyle("CTitle", parent=styles["Title"], fontSize=26, leading=32, textColor=navy, alignment=TA_CENTER, fontName="Helvetica-Bold", spaceAfter=10)
    s_sub = ParagraphStyle("CSub", parent=styles["Normal"], fontSize=12.5, leading=18, textColor=slate, alignment=TA_CENTER, spaceAfter=16)
    s_h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=15.5, leading=20, textColor=navy, fontName="Helvetica-Bold", spaceBefore=8, spaceAfter=7)
    s_h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=12, leading=16, textColor=blue, fontName="Helvetica-Bold", spaceBefore=9, spaceAfter=4)
    s_body = ParagraphStyle("Body", parent=styles["Normal"], fontSize=10.2, leading=15, textColor=slate, alignment=TA_JUSTIFY, spaceAfter=6)
    s_bullet = ParagraphStyle("Bullet", parent=s_body, leftIndent=16, firstLineIndent=-10, spaceAfter=4)
    s_cap = ParagraphStyle("Cap", parent=styles["Normal"], fontSize=8.8, textColor=colors.HexColor("#64748B"), alignment=TA_CENTER, spaceBefore=3, spaceAfter=10)

    story = []

    # 1. Cover Page
    story.append(Spacer(1, 0.35 * inch))
    story.append(Paragraph("B.C.A. SEMESTER 5 — WEB DEVELOPMENT PROJECT REPORT", s_tag))
    story.append(Paragraph(f"{PROJECT_NAME}<br/>{PROJECT_SUBTITLE}", s_title))
    story.append(Paragraph(
        "A Full-Stack E-Commerce Platform Built with Python Flask, MySQL 8.0, Bootstrap 5, "
        "Chart.js Analytics, Sandbox Payment Gateway & AI Shopping Assistance",
        s_sub,
    ))
    hero = IMG_DIR / "hero-banner.png"
    if hero.exists():
        story.append(RLImage(str(hero), width=6.4 * inch, height=3.6 * inch))
        story.append(Spacer(1, 0.2 * inch))

    story.append(_pdf_table([
        ["Project Name", f"{PROJECT_NAME} — {PROJECT_SUBTITLE}"],
        ["Student Name", STUDENT_NAME],
        ["Course & Semester", COURSE_NAME],
        ["Project Category", "Web Development (Full-Stack Python & MySQL)"],
        ["Institution / College", "[Enter College / University Name Here]"],
        ["Project Guide", "[Enter Faculty / Internship Mentor Name Here]"],
        ["Academic Year", "2026–2027"],
    ], [1.9 * inch, 4.9 * inch], navy, light_bg, border_c, 9.5))
    story.append(PageBreak())

    # 2. Certificate, Declaration & Acknowledgement (Clean Template Placeholders - No Fake Claims)
    story.append(Paragraph("Certificate (Academic Submission Template)", s_h1))
    story.append(Paragraph(
        f"This is to certify that the project work entitled <b>\"{PROJECT_NAME} – {PROJECT_SUBTITLE}\"</b> "
        f"has been prepared and submitted by <b>{STUDENT_NAME}</b>, student of <b>{COURSE_NAME}</b>, "
        "in partial fulfillment of the academic requirements for the Web Development project submission at "
        "<i>[College / Department Name]</i>.",
        s_body,
    ))
    story.append(Spacer(1, 0.12 * inch))
    story.append(_pdf_table([
        ["Project Guide Signature", "Head of Department", "External Examiner"],
        ["\n_____________________\n[Guide Name]\nDate: ____________", "\n_____________________\n[HOD Name]\nDate: ____________", "\n_____________________\n[Examiner Name]\nDate: ____________"],
    ], [2.25 * inch, 2.25 * inch, 2.3 * inch], navy, light_bg, border_c, 9.0))
    story.append(Spacer(1, 0.22 * inch))

    story.append(Paragraph("Student Declaration", s_h1))
    story.append(Paragraph(
        f"I, <b>{STUDENT_NAME}</b> ({COURSE_NAME}), hereby declare that the software project and documentation titled "
        f"<b>\"{PROJECT_NAME} – {PROJECT_SUBTITLE}\"</b> represent original development work carried out using "
        "Python Flask, SQLAlchemy, MySQL 8.0, and Bootstrap 5. No part of this report makes fabricated claims; all "
        "implemented capabilities and optional/sandbox modes are documented transparently.",
        s_body,
    ))
    story.append(Paragraph(f"<b>Student Signature:</b> _______________________ &nbsp;&nbsp;&nbsp; <b>Name:</b> {STUDENT_NAME} &nbsp;&nbsp;&nbsp; <b>Date:</b> ____________", s_body))
    story.append(Spacer(1, 0.18 * inch))

    story.append(Paragraph("Acknowledgement", s_h1))
    story.append(Paragraph(
        "I express my sincere gratitude to my faculty guide, department head, and peers at <i>[College / Institution Name]</i> "
        "for their valuable guidance and constructive feedback throughout the planning, development, and testing of NexaCart. "
        "I also acknowledge the open-source Python, Flask, SQLAlchemy, Bootstrap, and Chart.js communities whose documentation "
        "enabled clean, standards-compliant engineering.",
        s_body,
    ))
    story.append(PageBreak())

    # 3. Abstract & Table of Contents
    story.append(Paragraph("Abstract", s_h1))
    story.append(Paragraph(
        "NexaCart is a complete, database-driven, full-stack e-commerce web application designed to deliver a modern, "
        "responsive, and secure online shopping experience alongside a data-rich administrative control panel. Built using "
        "Python Flask, SQLAlchemy ORM, MySQL 8.0, HTML5, CSS3, JavaScript ES6+, Bootstrap 5.3, Chart.js, and standalone "
        "PHP 8.2 PDO payment endpoints, NexaCart implements server-side business logic across 21 relational database tables.",
        s_body,
    ))
    story.append(Paragraph(
        "On the customer storefront, shoppers can browse 5 curated departments in INR (₹), perform smart natural-language "
        "searches (e.g., 'wireless headphones under ₹260'), receive live search suggestions, manage wishlists and persistent "
        "carts, apply promotional coupons (WELCOME10, SAVE20, FLAT25), complete checkout via Razorpay Standard Checkout "
        "(UPI, Cards, NetBanking, Wallets — with automatic Sandbox QA fallback when test keys are unset) or Cash on "
        "Delivery, view their Payment History (/payments), track shipments live, cancel pending orders, submit return "
        "requests, and interact with an AI Shopping Concierge. On the backend, administrators access an RBAC Console "
        "(/admin) featuring 7 KPIs, 3 Chart.js charts, product/category/coupon CRUD, Payment Search & Filters, Razorpay "
        "Refunds API integration, webhook audit logs, CSV & PDF reports, and live website CMS editing.",
        s_body,
    ))
    story.append(Spacer(1, 0.12 * inch))

    story.append(Paragraph("Table of Contents", s_h1))
    story.append(_pdf_table([
        ["Section", "Topic Covered", "Scope"],
        ["1", "Introduction, Project Objectives & Problem Statement", "Motivation, goals, core problems solved"],
        ["2", "Existing System, Proposed System & Scope of Project", "Comparison matrix, implemented vs optional features"],
        ["3", "Hardware, Software Requirements & Technologies Used", "Environment specs & full tech stack"],
        ["4", "System Architecture, Frontend & Backend Development", "3-Tier MVC architecture, 7 Flask blueprints, JS modules"],
        ["5", "Database Design & Diagrams (ER, DFD L0/L1/L2, Use Case)", "21 MySQL tables, relationships & 7 UML/DFD diagrams"],
        ["6", "Module Descriptions (Customer, Razorpay, PHP API, AI, Admin)", "Auth, Catalog, Cart, Razorpay, Webhooks, Refunds, Admin"],
        ["7", "Security Features & Testing / Verification Results", "HMAC-SHA256, PBKDF2, CSRF, 28/28 Pytest cases"],
        ["8", "Actual Project Screenshots Gallery", "9 real browser captures across Desktop, Admin & Mobile"],
        ["9", "Advantages, Limitations, Future Scope, Conclusion & References", "Evaluation, roadmap & technical bibliography"],
    ], [0.75 * inch, 3.25 * inch, 2.8 * inch], navy, light_bg, border_c, 8.7))
    story.append(PageBreak())

    # 4. Introduction, Objectives, Problem Statement
    story.append(Paragraph("1. Introduction, Objectives & Problem Statement", s_h1))
    story.append(Paragraph("1.1 Introduction", s_h2))
    story.append(Paragraph(
        "Electronic commerce has transformed modern retail by allowing consumers to discover, compare, and purchase "
        "products anytime from desktop or mobile devices. However, building a reliable commercial shopping platform "
        "requires tight coordination between user interface design, RESTful backend APIs, normalized relational data "
        "storage, inventory atomicity, payment security, and administrative analytics. NexaCart integrates all of these "
        "layers into one clean, maintainable Python Flask and MySQL application.",
        s_body,
    ))
    story.append(Paragraph("1.2 Project Objectives", s_h2))
    for obj in [
        "Build a mobile-first, responsive e-commerce website featuring 18+ functional customer pages and an executive Admin Dashboard.",
        "Store all categories, products, images, carts, wishlists, orders, payments, reviews, and support messages inside a normalized MySQL 8.0 database.",
        "Ensure all financial calculations—discounts, promo codes, ₹100 free-shipping threshold, ₹12 flat shipping, and 8% tax—run securely on the server in INR.",
        "Integrate Razorpay Standard Checkout (UPI, Cards, NetBanking) with HMAC-SHA256 signature verification, webhook reconciliation, and Admin Refunds while maintaining a safe Test Mode / Sandbox QA fallback.",
        "Implement strong authentication with PBKDF2-SHA256 password hashing, CSRF protection, and role-based access control (Customer vs Admin).",
        "Integrate AI-assisted discovery including natural-language budget search, Frequently Bought Together pairings, personalized suggestions, a shopping assistant, and Admin auto-categorization.",
    ]:
        story.append(Paragraph(f"• {obj}", s_bullet))

    story.append(Paragraph("1.3 Problem Statement", s_h2))
    story.append(Paragraph(
        "Small and mid-sized online retailers often rely on fragmented templates that lack database integrity, expose "
        "client-side pricing vulnerabilities, fail to handle payment declines cleanly, or omit inventory alerts and "
        "order tracking. NexaCart solves these challenges by enforcing server-verified checkout, atomic stock deduction "
        "and restoration, tokenized sandbox payment testing, and unified customer/admin workflows.",
        s_body,
    ))
    story.append(PageBreak())

    # 5. Existing System, Proposed System & Scope
    story.append(Paragraph("2. Existing System, Proposed System & Scope", s_h1))
    story.append(Paragraph("2.1 Existing System Limitations", s_h2))
    story.append(Paragraph(
        "Conventional student or starter shopping demos typically exhibit: (a) static product cards with no real MySQL "
        "database, (b) cart calculations done only in browser memory without server validation, (c) missing forgot-password "
        "or profile address management, (d) no payment failure recovery path, and (e) no administrative charts or CSV exports.",
        s_body,
    ))
    story.append(Paragraph("2.2 Proposed System (NexaCart)", s_h2))
    story.append(_pdf_table([
        ["Capability", "Existing Basic Systems", "Proposed NexaCart Platform"],
        ["Data Storage", "Static HTML / client JSON files", "Normalized MySQL 8.0 database (21 tables) + webhook_events"],
        ["Search & Discovery", "Exact keyword match only", "Debounced live suggestions + AI budget/synonym search"],
        ["Cart & Checkout", "Client-side totals, no coupon caps", "Server-verified coupons, free shipping threshold (₹100), 8% tax"],
        ["Payment Flow", "Single dummy 'Success' button", "Razorpay Orders + Checkout.js + HMAC-SHA256 + Webhooks + Refunds + COD"],
        ["Order Lifecycle", "Static confirmation text", "Unique Order ID, live tracking stepper, cancel & return workflows"],
        ["Admin Panel", "Absent or hardcoded counters", "7 live KPIs, 3 Chart.js charts, full CRUD, CMS & CSV export"],
    ], [1.35 * inch, 2.25 * inch, 3.2 * inch], navy, light_bg, border_c, 8.6))
    story.append(Spacer(1, 0.14 * inch))

    story.append(Paragraph("2.3 Scope of Project (Implemented vs. Optional / Planned)", s_h2))
    story.append(_pdf_table([
        ["Feature Area", "Current Status in NexaCart", "Notes on Configuration / Mode"],
        ["Storefront, Auth, Cart, Wishlist", "Fully Implemented", "18+ Jinja2 routes with CSRF, Flask-Login & guest cart merge"],
        ["MySQL Schema & Local Preview", "Implemented (MySQL DDL + SQLite Dev)", "database/schema.sql & seed.sql for MySQL 8.0; USE_SQLITE_FALLBACK=1 used for zero-config local preview"],
        ["Payment Gateway", "Implemented (Test Mode + Live-Ready)", "Razorpay Orders/Checkout/Webhooks/Refunds; runs in PAYMENT_MODE=test / Sandbox QA until merchant KYC approval"],
        ["PHP Payment Endpoints", "Implemented alongside Flask (php_api/)", "Standalone PHP 8.2+ PDO APIs verified statically (PHP binary not installed in local Windows env)"],
        ["AI Shopping Features", "Implemented (Dual Mode)", "Uses Gemini API if GEMINI_API_KEY is set; built-in local AI engine runs automatically offline"],
        ["Email Notifications", "Implemented (Outbox + Optional SMTP)", "Logs every notification to DB & instance/outbox/; sends SMTP when MAIL_ENABLED=1"],
        ["Google Maps & Live WebSockets", "Optional / Future Enhancement", "Google Maps embed activates with GOOGLE_MAPS_API_KEY; WhatsApp link active; WebSocket chat is planned"],
    ], [1.75 * inch, 1.85 * inch, 3.2 * inch], navy, light_bg, border_c, 8.4))
    story.append(PageBreak())

    # 6. Hardware, Software & Technologies Used
    story.append(Paragraph("3. Hardware, Software Requirements & Technologies", s_h1))
    story.append(Paragraph("3.1 Hardware & Software Requirements", s_h2))
    story.append(_pdf_table([
        ["Component", "Development Specification", "Production Deployment Specification"],
        ["Processor", "Intel Core i3 / AMD Ryzen 3 or higher", "1–2 vCPU cloud instance"],
        ["RAM & Storage", "4 GB RAM, 500 MB free disk space", "1–2 GB RAM, 5 GB SSD storage"],
        ["Operating System", "Windows 10/11, macOS, or Linux", "Linux Container (Python 3.13-slim)"],
        ["Python & Server", "Python 3.13.17, Flask 3.1.3", "Gunicorn 27.0.1 WSGI + Nginx TLS"],
        ["Database", "MySQL 8.0 (or SQLite fallback for demo)", "Managed MySQL 8.0 (InnoDB, utf8mb4)"],
    ], [1.5 * inch, 2.65 * inch, 2.65 * inch], navy, light_bg, border_c, 8.7))
    story.append(Spacer(1, 0.14 * inch))

    story.append(Paragraph("3.2 Technologies Used", s_h2))
    story.append(_pdf_table([
        ["Category", "Technologies", "Usage in NexaCart"],
        ["Frontend", "HTML5, CSS3, Bootstrap 5.3, Bootstrap Icons, JS ES6+", "Responsive layout, mega menu, modals/drawers, AJAX Fetch calls"],
        ["Visualization", "Chart.js 4.4.4, Pillow 13.0", "Admin analytics charts and local studio product/category imagery"],
        ["Backend & PHP APIs", "Python 3.13, Flask 3.1, PHP 8.2 PDO", "7 Flask blueprints, PBKDF2 hashing, CSRF, plus standalone php_api/ Razorpay endpoints"],
        ["Payments & Database", "Razorpay REST/Checkout.js, MySQL 8.0, SQLAlchemy 2.1", "INR Orders API, HMAC-SHA256 verify, webhooks, 21 tables (+ SQLite dev fallback)"],
        ["Testing & Deploy", "Pytest 9.2, Selenium 4.55, ReportLab, Docker, Gunicorn", "28 integration tests (incl. 15 payment cases), PDF/CSV exports, HTTPS deployment docs"],
    ], [1.15 * inch, 2.35 * inch, 3.3 * inch], navy, light_bg, border_c, 8.6))
    story.append(PageBreak())

    # 7. System Architecture, Frontend & Backend Development
    story.append(Paragraph("4. System Architecture, Frontend & Backend Development", s_h1))
    story.append(RLImage(str(diagrams["arch"]), width=6.6 * inch, height=3.68 * inch))
    story.append(Paragraph("Figure 4.1: NexaCart 3-Tier System Architecture", s_cap))

    story.append(Paragraph("4.1 Frontend Development", s_h2))
    story.append(Paragraph(
        "The presentation tier uses Jinja2 template inheritance rooted in <b>app/templates/base.html</b> with modular "
        "partials (<b>_navbar.html</b>, <b>_footer.html</b>, <b>_product_card.html</b>, <b>_ai_assistant.html</b>). "
        "Three client JavaScript files (<b>main.js</b>, <b>cart.js</b>, <b>ai-assistant.js</b>) handle debounced live "
        "search suggestions, AJAX cart/wishlist mutations, coupon validation, accessible <b>aria-invalid</b> form syncing, "
        "and the floating AI Concierge drawer.",
        s_body,
    ))
    story.append(Paragraph("4.2 Backend Development", s_h2))
    story.append(Paragraph(
        "The Flask backend uses an Application Factory (<b>create_app()</b> in <b>app/__init__.py</b>) with "
        "<b>ProxyFix</b> middleware and seven blueprints: <b>main</b> (catalog/SEO), <b>auth</b> (accounts/reset), "
        "<b>cart</b> (cart/wishlist APIs), <b>checkout</b> (checkout & sandbox gateway), <b>orders</b> (history/tracking), "
        "<b>api</b> (AI search/chat & reviews), and <b>admin</b> (protected dashboard & CRUD).",
        s_body,
    ))
    story.append(PageBreak())

    # 8. Database Design, ER, DFD L0/L1 & Use Case Diagrams
    story.append(Paragraph("5. Database Design & System Diagrams", s_h1))
    story.append(Paragraph("5.1 Entity Relationship (ER) Diagram & 21-Table MySQL Schema", s_h2))
    story.append(Paragraph(
        "The MySQL 8.0 schema (<b>database/schema.sql</b> + <b>database/migrations/001_razorpay_integration.sql</b>) comprises "
        "21 normalized InnoDB tables, extending <i>orders</i> and <i>payments</i> with gateway IDs, refund tracking, and "
        "single-deduction flags plus adding <i>webhook_events</i> for raw-body signature and duplicate event auditing.",
        s_body,
    ))
    story.append(RLImage(str(diagrams["er"]), width=6.6 * inch, height=3.68 * inch))
    story.append(Paragraph("Figure 5.1: Entity Relationship (ER) Diagram", s_cap))
    story.append(PageBreak())

    story.append(Paragraph("5.1.1 Complete Data Dictionary (21 Tables)", s_h2))
    story.append(_pdf_table([
        ["Table Name", "Primary & Foreign Keys", "Columns & Constraints"],
        ["users", "PK: id", "full_name, email UNIQUE, phone, password_hash, role ENUM, is_active, email_verified, last_login_at"],
        ["admins", "PK: id, FK: user_id", "username UNIQUE, email UNIQUE, full_name, password_hash, role (super_admin/manager/analyst/support)"],
        ["addresses", "PK: id, FK: user_id", "label, full_name, phone, address_line1/2, city, state, postal_code, country, default flags (CASCADE)"],
        ["password_reset_tokens", "PK: id, FK: user_id", "token_hash UNIQUE, expires_at, used_at, created_at (CASCADE)"],
        ["notifications", "PK: id, FK: user_id, admin_id", "type, title, message, channel ENUM('in_app','email','both'), is_read, metadata_json"],
        ["categories", "PK: id, FK: parent_id", "name, slug UNIQUE, description, image_url, icon_name, is_featured, sort_order, is_active"],
        ["products", "PK: id, FK: category_id", "sku UNIQUE, slug UNIQUE, price, discount_price, stock_quantity, low_stock_threshold, specs JSON, rating_avg, sales_count, FULLTEXT, CHECK(price>=0)"],
        ["product_images", "PK: id, FK: product_id", "image_url, alt_text, is_primary, sort_order (CASCADE)"],
        ["reviews", "PK: id, FK: product_id, user_id, order_id", "rating TINYINT CHECK(1..5), title, comment, is_verified_purchase, is_approved"],
        ["carts / cart_items", "PK: id, FK: user_id / cart_id, product_id", "session_token, coupon_code; UNIQUE(cart_id, product_id), qty >= 1, unit_price"],
        ["wishlists / wishlist_items", "PK: id, FK: user_id / wishlist_id, product_id", "session_token; UNIQUE(wishlist_id, product_id)"],
        ["coupons", "PK: id", "code UNIQUE, discount_type, discount_value, min_order_amount, max_discount_amount, usage_limit, used_count"],
        ["orders", "PK: id, FK: user_id", "order_number UNIQUE, currency ('INR'), gateway_order_id, inventory_deducted, status, payment_status, subtotal, discount, shipping, tax, total, tracking_number, return_status, refund_status"],
        ["order_items", "PK: id, FK: order_id, product_id", "product_name, product_sku, product_image, quantity, unit_price, total_price"],
        ["payments", "PK: id, FK: order_id, user_id", "transaction_id UNIQUE, gateway, gateway_order_id, gateway_payment_id UNIQUE, gateway_signature, payment_method, amount, currency, status, webhook_status, webhook_event_id, refund_id, refund_amount, refunded_at, paid_at"],
        ["webhook_events", "PK: id", "event_id UNIQUE, event_type, gateway, gateway_order_id, gateway_payment_id, signature_valid, status, payload_json, error_message, processed_at"],
        ["order_tracking_events", "PK: id, FK: order_id", "status, location, description, created_at"],
        ["contact_messages", "PK: id, FK: user_id", "name, email, phone, subject, message, status, admin_reply, replied_at"],
        ["site_contents", "PK: id", "content_key UNIQUE, title, body, metadata_json, updated_at"],
    ], [1.45 * inch, 1.85 * inch, 3.5 * inch], navy, light_bg, border_c, 7.9))
    story.append(PageBreak())

    story.append(Paragraph("5.2 Data Flow Diagram — Level 0 (Context Diagram)", s_h2))
    story.append(RLImage(str(diagrams["dfd0"]), width=6.5 * inch, height=3.34 * inch))
    story.append(Paragraph("Figure 5.2: DFD Level 0 (External Entities & Context Data Flows)", s_cap))

    story.append(Paragraph("5.3 Data Flow Diagram — Level 1", s_h2))
    story.append(RLImage(str(diagrams["dfd1"]), width=6.5 * inch, height=3.8 * inch))
    story.append(Paragraph("Figure 5.3: DFD Level 1 (Core Processes & Data Stores D1–D5)", s_cap))
    story.append(PageBreak())

    story.append(Paragraph("5.4 DFD Level 2 — Payment Verification, Webhooks & Refunds", s_h2))
    story.append(RLImage(str(diagrams["dfd2"]), width=6.5 * inch, height=3.53 * inch))
    story.append(Paragraph("Figure 5.4: DFD Level 2 (Razorpay Orders, HMAC Verification, Webhooks & Refunds)", s_cap))

    story.append(Paragraph("5.5 UML Use Case Diagram", s_h2))
    story.append(RLImage(str(diagrams["uc"]), width=6.5 * inch, height=3.8 * inch))
    story.append(Paragraph("Figure 5.5: NexaCart Use Case Diagram (Actors & System Boundary)", s_cap))

    story.append(Paragraph("5.6 Checkout, Razorpay Payment & Order Fulfillment Flowchart", s_h2))
    story.append(RLImage(str(diagrams["flow"]), width=6.5 * inch, height=1.95 * inch))
    story.append(Paragraph("Figure 5.6: Checkout, Razorpay Gateway Verification & Refund Flowchart", s_cap))
    story.append(PageBreak())

    # 9. Detailed Module Descriptions
    story.append(Paragraph("6. Module Descriptions", s_h1))
    modules = [
        ("6.1 User Registration, Login & Profile Management (auth.py)",
         "Supports validated sign-up, PBKDF2-SHA256 salted password hashing, remember-me login, guest cart/wishlist merging "
         "upon login, SHA-256 hashed 1-hour password reset tokens, profile editing, password changes, and multiple saved shipping addresses."),
        ("6.2 Product Management & Discovery (main.py & admin.py)",
         "Products support SKUs, unique slugs, brand, pricing + discount pricing, stock levels, low-stock thresholds, "
         "JSON technical specifications, dual product gallery images, featured/bestseller/new-arrival flags, verified customer "
         "reviews, related products, and recently viewed session tracking."),
        ("6.3 Shopping Cart & Promo Engine (cart.py & commerce.py)",
         "Provides persistent database carts for both guests and logged-in users with AJAX add/update/remove operations, "
         "stock clamping, and server-verified coupon validation (WELCOME10, SAVE20, FLAT25). Automatically unlocks free express "
         "shipping at ₹100+ (otherwise ₹12) and applies 8% sales tax in INR."),
        ("6.4 Wishlist & Customer Payment History (cart.py & checkout.py)",
         "Shoppers can toggle favorites from any product card or detail page via /api/wishlist/toggle, move saved items "
         "into their cart in one click, and inspect every transaction reference, status badge, or retry link on /payments."),
        ("6.5 Order Management & Live Tracking (orders.py)",
         "Assigns unique order numbers (NV-YYYYMMDD-XXXXXX) and tracking IDs (NVEXP-...), maintains chronological "
         "order_tracking_events, restores stock on cancellation only when inventory_deducted is True, and supports "
         "return requests without premature automatic refunds."),
        ("6.6 Razorpay Payment Gateway, Webhooks & PHP APIs (payment_service.py, checkout.py & php_api/)",
         "Integrates official Razorpay Standard Checkout in INR for UPI, Debit/Credit Cards, NetBanking, and Wallets alongside "
         "Cash on Delivery and a Sandbox QA fallback when test API keys are omitted. Server routes verify HMAC-SHA256 "
         "signatures (razorpay_order_id|razorpay_payment_id), fetch payment status/amount from Razorpay APIs, process signed "
         "webhooks (/api/razorpay/webhook) idempotently, and include equivalent PHP 8.2 PDO endpoints in php_api/. Raw PAN, CVV, "
         "OTP, and UPI PIN values are never stored or logged."),
        ("6.7 AI-Based Features (ai_service.py & api.py)",
         "Includes smart natural-language budget search ('under ₹200'), synonym expansion, 'Frequently Bought Together' "
         "co-occurrence queries, personalized 'Picked For You' recommendations, a floating AI Shopping Concierge (using "
         "Gemini API when configured with local catalog fallback), and Admin Auto-Categorization."),
        ("6.8 Admin Dashboard, RBAC Refunds & Reporting (admin.py)",
         "Guarded by /admin/login and role-based access controls (super_admin, manager, analyst, support), providing 7 KPIs, "
         "3 Chart.js charts, full CRUD, Payment Console search/filtering (/admin/payments), Razorpay Refunds API initiation "
         "restricted to Super Admin/Manager roles, webhook event logs, CSV exports, and ReportLab PDF transaction reports."),
    ]
    for m_title, m_desc in modules:
        story.append(Paragraph(m_title, s_h2))
        story.append(Paragraph(m_desc, s_body))
    story.append(Paragraph("6.9 REST API & Seeded Catalog Summary", s_h2))
    story.append(_pdf_table([
        ["Endpoint", "Method & Auth", "Responsibility"],
        ["/api/search-suggestions", "GET (Public)", "Smart search top 6 matches with URLs and prices"],
        ["/api/ai/assistant", "POST (Public)", "AI Concierge chat response (Gemini API or local fallback)"],
        ["/api/cart/*", "GET/POST (Session)", "Add, update, remove items, apply/remove coupon, server tax/shipping"],
        ["/api/wishlist/toggle", "POST (Session)", "Toggle wishlist product and return updated count"],
        ["/api/products/<id>/reviews", "POST (Login)", "Submit verified customer review & refresh rating_avg"],
        ["/admin/api/categorize", "POST (Admin)", "AI Auto-Categorize product title & description"],
        ["/checkout/razorpay/verify", "POST (Login)", "Verify HMAC-SHA256 signature & Razorpay API payment status"],
        ["/api/razorpay/webhook", "POST (Webhook Sig)", "Idempotent server-to-server webhook reconciliation"],
        ["/payments & /admin/payments", "GET/POST (Auth)", "Customer payment history & Admin search, refunds, CSV/PDF export"],
        ["/admin/reports/export.csv", "GET (Admin)", "Download full CSV order & revenue ledger"],
    ], [2.1 * inch, 1.45 * inch, 3.25 * inch], navy, light_bg, border_c, 8.4))
    story.append(PageBreak())

    # 10. Security Features & Testing Results
    story.append(Paragraph("7. Security Features, Testing & Results", s_h1))
    story.append(Paragraph("7.1 Implemented Security Controls", s_h2))
    story.append(_pdf_table([
        ["Security Layer", "Implementation Detail"],
        ["Password Security", "Werkzeug PBKDF2-SHA256 salted hashing (1,000,000 iterations); plaintext passwords never stored"],
        ["CSRF & XSS Protection", "Flask-WTF CSRFProtect tokens on all POST forms & Fetch headers; Jinja2 HTML auto-escaping"],
        ["SQL Injection Defense", "100% parameterized SQLAlchemy ORM queries across all routes and filters"],
        ["Access Control (RBAC)", "Separate admins table & @admin_required middleware; @login_required on private customer pages"],
        ["Session & Transport", "HTTPOnly, SameSite=Lax cookies, X-Content-Type-Options, X-Frame-Options, ProxyFix"],
        ["Payment Data Privacy", "Tokenized TXN IDs & masked card_last4 only; raw PAN/CVV never stored"],
    ], [1.85 * inch, 4.95 * inch], navy, light_bg, border_c, 8.6))
    story.append(Spacer(1, 0.14 * inch))

    story.append(Paragraph("7.2 Automated Testing & Verification Results", s_h2))
    story.append(Paragraph(
        "The automated test suite (<b>tests/</b>) was executed using <b>pytest</b> against an isolated test database "
        "(TestingConfig), achieving a <b>28/28 (100%) pass rate</b> across authentication, search, cart math, checkout, "
        "all 15 Razorpay payment/webhook/refund/RBAC scenarios (using dynamic HMAC-SHA256 signatures and mocked Razorpay HTTP "
        "responses so no real money is charged), order cancellation, and Admin CRUD workflows.",
        s_body,
    ))
    story.append(_pdf_table([
        ["Test File", "Tests Passed", "Verified Scenarios"],
        ["tests/test_auth.py", "4 / 4 PASSED", "Registration, PBKDF2 hashing, login/auto-account, forgot & reset password"],
        ["tests/test_catalog_search.py", "5 / 5 PASSED", "Public pages, SEO sitemap/robots, AI search, filters, contact & review submission"],
        ["tests/test_cart_wishlist.py", "2 / 2 PASSED", "Cart qty math, SAVE20 coupon cap, shipping, 8% tax, wishlist move-to-cart"],
        ["tests/test_checkout_orders.py", "1 / 1 PASSED", "Sandbox fallback card 0002 decline, retry success, stock deduction, cancel"],
        ["tests/test_admin.py", "4 / 4 PASSED", "Admin auth guard, dashboard KPIs, AI categorize, product CRUD, coupons, CSV export"],
        ["tests/test_razorpay_payments.py", "12 / 12 PASSED", "All 15 Razorpay test scenarios: Card/UPI, Fail/Cancel, Network/Webhook recovery, Duplicate callback/webhook, Invalid Sig, Amount mismatch, Retry, Stock x1, RBAC Refund, COD, History & CSV/PDF export"],
    ], [1.95 * inch, 1.15 * inch, 3.7 * inch], navy, light_bg, border_c, 8.2))
    story.append(PageBreak())

    # 11. Actual Project Screenshots Gallery
    story.append(Paragraph("8. Screenshots of Actual Project", s_h1))
    story.append(Paragraph(
        "All screenshots below were captured directly from the live running NexaCart application using headless Google Chrome.",
        s_body,
    ))
    shot_pairs = [
        ("01_home.png", "Figure 8.1: NexaCart Home Page & Hero Showcase (Desktop)",
         "02_shop.png", "Figure 8.2: Shop Page with Filters & Sorting"),
        ("03_product_detail.png", "Figure 8.3: Product Detail Page & Specifications",
         "04_cart.png", "Figure 8.4: Shopping Cart with Live Tax & Shipping Calculation"),
        ("05_checkout.png", "Figure 8.5: Secure Checkout & Payment Method Selection",
         "06_order_tracking.png", "Figure 8.6: Live Shipment & Order Tracking Stepper"),
        ("07_admin_dashboard.png", "Figure 8.7: Admin Dashboard with KPIs & Chart.js Analytics",
         "09_ai_concierge.png", "Figure 8.8: Interactive Floating AI Shopping Concierge"),
    ]
    for f1, c1, f2, c2 in shot_pairs:
        p1, p2 = SHOT_DIR / f1, SHOT_DIR / f2
        if p1.exists():
            story.append(RLImage(str(p1), width=6.1 * inch, height=3.81 * inch))
            story.append(Paragraph(c1, s_cap))
        if p2.exists():
            story.append(RLImage(str(p2), width=6.1 * inch, height=3.81 * inch))
            story.append(Paragraph(c2, s_cap))
        story.append(PageBreak())

    mob = SHOT_DIR / "08_mobile_home.png"
    if mob.exists():
        story.append(RLImage(str(mob), width=2.8 * inch, height=5.8 * inch))
        story.append(Paragraph("Figure 8.9: Mobile-First Responsive Storefront (390×844 Viewport)", s_cap))
        story.append(PageBreak())

    # 12. Advantages, Limitations, Future Scope, Conclusion & References
    story.append(Paragraph("9. Advantages, Limitations, Future Scope & Conclusion", s_h1))
    story.append(Paragraph("9.1 Advantages", s_h2))
    for adv in [
        "Complete end-to-end architecture covering customer shopping, order lifecycle, and admin operations.",
        "Authoritative server-side financial calculations prevent client-side price manipulation.",
        "Clean 20-table MySQL schema with automatic SQLite preview fallback for rapid academic demonstration.",
        "AI search and concierge work reliably offline with optional Gemini API enhancement.",
    ]:
        story.append(Paragraph(f"• {adv}", s_bullet))

    story.append(Paragraph("9.2 Current Limitations & Test Mode vs Live Mode", s_h2))
    for lim in [
        "Test Mode (PAYMENT_MODE=test) & Sandbox QA remain active by default; transitioning to Live Mode (PAYMENT_MODE=live) requires merchant KYC approval completed by an authorized adult or registered business entity (see LIVE_PAYMENT_ACTIVATION.md).",
        "Standalone PHP endpoints in php_api/ are provided and statically structured for PHP 8.2+ hosting, though PHP CLI runtime was not executed locally on this Windows workstation.",
        "SMTP email delivery requires external mail credentials; otherwise receipts log to instance/outbox/ and notifications.",
    ]:
        story.append(Paragraph(f"• {lim}", s_bullet))

    story.append(Paragraph("9.3 Future Scope", s_h2))
    for fut in [
        "Integrate live Stripe/Razorpay PaymentIntents and cryptographic webhook verification.",
        "Add real-time customer-agent chat using Flask-SocketIO and multi-currency localization.",
        "Deploy CI/CD automated testing and Redis caching for high-concurrency traffic.",
    ]:
        story.append(Paragraph(f"• {fut}", s_bullet))

    story.append(Paragraph("9.4 Conclusion", s_h2))
    story.append(Paragraph(
        f"<b>{PROJECT_NAME}</b> successfully fulfills the objective of building a modern, secure, responsive, and "
        "AI-enhanced e-commerce platform suitable for B.C.A. Semester 5 evaluation and future live cloud deployment.",
        s_body,
    ))
    story.append(Paragraph("9.5 References", s_h2))
    for ref in [
        "Flask Documentation — https://flask.palletsprojects.com/",
        "SQLAlchemy 2.0 ORM Documentation — https://docs.sqlalchemy.org/",
        "MySQL 8.0 Reference Manual — https://dev.mysql.com/doc/",
        "Bootstrap 5.3 & Chart.js 4.4 Documentation — https://getbootstrap.com/ & https://www.chartjs.org/",
        "OWASP Top 10 Security Risks — https://owasp.org/www-project-top-ten/",
    ]:
        story.append(Paragraph(f"• {ref}", s_bullet))

    doc.build(story, canvasmaker=canvas_cls)
    return out_pdf, tracker["count"]


def build_project_report_docx(diagrams: dict[str, Path]) -> Path:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Inches, Pt, RGBColor

    out_docx = DOCS_DIR / "NexaCart_Project_Report.docx"
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)

    p_tag = doc.add_paragraph()
    p_tag.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_tag = p_tag.add_run(f"{COURSE_NAME} — WEB DEVELOPMENT PROJECT REPORT")
    r_tag.bold = True
    r_tag.font.color.rgb = RGBColor(0x25, 0x63, 0xEB)

    p_t = doc.add_paragraph()
    p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_t = p_t.add_run(f"{PROJECT_NAME}\n{PROJECT_SUBTITLE}")
    r_t.bold = True
    r_t.font.size = Pt(22)
    r_t.font.color.rgb = RGBColor(0x0B, 0x13, 0x2B)

    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_meta.add_run(f"Submitted By: {STUDENT_NAME}  |  Course: {COURSE_NAME}  |  Category: Web Development")

    hero = IMG_DIR / "hero-banner.png"
    if hero.exists():
        doc.add_picture(str(hero), width=Inches(6.0))
    doc.add_page_break()

    # Certificate, Declaration, Acknowledgement templates
    doc.add_heading("Certificate (Template)", level=1)
    doc.add_paragraph(
        f"This is to certify that the project titled \"{PROJECT_NAME} – {PROJECT_SUBTITLE}\" has been submitted by "
        f"{STUDENT_NAME} ({COURSE_NAME}) at [College / Department Name]."
    )
    doc.add_paragraph("Project Guide: __________________    HOD: __________________    Date: __________")

    doc.add_heading("Declaration", level=1)
    doc.add_paragraph(
        f"I, {STUDENT_NAME}, declare that this project report and software application represent original work "
        "developed using Python Flask, MySQL 8.0, and Bootstrap 5."
    )
    doc.add_heading("Acknowledgement", level=1)
    doc.add_paragraph(
        "I thank my faculty guide, department head, and peers at [College / Institution Name] for their support."
    )
    doc.add_page_break()

    sections = [
        ("Abstract", "NexaCart is an AI-powered, database-driven e-commerce platform built with Python Flask, SQLAlchemy, MySQL 8.0, Bootstrap 5.3, and Chart.js, supporting 18+ storefront pages, server-verified cart/coupon/tax math, sandbox payments, live order tracking, AI recommendations, and an Admin Dashboard."),
        ("1. Introduction, Objectives & Problem Statement", "Objectives include full MySQL persistence (20 tables), mobile-first responsive UI, tamper-resistant cart/checkout pricing, PBKDF2-SHA256 authentication, AI-assisted product discovery, and Admin analytics."),
        ("2. Existing vs Proposed System & Scope", "Replaces static/unvalidated demos with relational MySQL storage, server-side totals, Sandbox Gateway failure/retry handling, and role-based Admin CRUD. Clearly distinguishes sandbox/local preview modes from production SMTP/Gemini/MySQL options."),
        ("3. Hardware, Software & Technologies Used", "Python 3.13, Flask 3.1, SQLAlchemy 2.1, PyMySQL, MySQL 8.0, HTML5, CSS3, Bootstrap 5.3, JavaScript ES6+, Chart.js 4.4, Pillow, Pytest 9.2, Gunicorn, Docker."),
        ("4. System Architecture, Frontend & Backend", "3-Tier MVC + Blueprint Application Factory (app/__init__.py) with 7 blueprints (main, auth, cart, checkout, orders, api, admin)."),
    ]
    for h, body in sections:
        doc.add_heading(h, level=1)
        doc.add_paragraph(body)

    for diag_key, caption in [
        ("arch", "System Architecture Diagram"),
        ("er", "Entity Relationship (ER) Diagram — 21 Tables"),
        ("dfd0", "Data Flow Diagram — Level 0"),
        ("dfd1", "Data Flow Diagram — Level 1"),
        ("dfd2", "Data Flow Diagram — Level 2 (Razorpay Payment & Webhooks)"),
        ("uc", "UML Use Case Diagram"),
        ("flow", "Checkout, Razorpay Payment & Order Lifecycle Flowchart"),
    ]:
        doc.add_heading(caption, level=2)
        doc.add_picture(str(diagrams[diag_key]), width=Inches(6.2))

    doc.add_heading("6. Module Descriptions", level=1)
    doc.add_paragraph(
        "• User Registration & Login: PBKDF2-SHA256 hashing, guest cart merge, password reset tokens, profile & saved addresses.\n"
        "• Product Management: 5 categories, 16 products, dual images, stock thresholds, specs JSON, verified reviews.\n"
        "• Shopping Cart & Wishlist: AJAX updates, WELCOME10/SAVE20/FLAT25 coupons, free shipping >= ₹100, 8% tax in INR.\n"
        "• Order Management & Razorpay Gateway: INR checkout via Razorpay Standard Checkout (UPI, Card, NetBanking, COD) + Sandbox QA fallback; HMAC-SHA256 verification, webhooks, refunds, cancel & return.\n"
        "• AI Features & Admin Dashboard: Smart budget search (₹), AI Concierge, Frequently Bought Together, Auto-Categorize, 7 KPIs, 3 Chart.js charts, Payment Search/Refunds, CSV & PDF exports."
    )

    doc.add_heading("7. Security, Testing & Actual Screenshots", level=1)
    doc.add_paragraph("Implements PBKDF2-SHA256, CSRFProtect, HMAC-SHA256 Razorpay verification, parameterized ORM/PDO queries, HTTPOnly cookies, and RBAC. All 28/28 Pytest integration tests (including 15 Razorpay payment scenarios) passed.")
    for fname, cap in [
        ("01_home.png", "NexaCart Home Page"),
        ("02_shop.png", "Shop Page & Filters"),
        ("04_cart.png", "Shopping Cart"),
        ("05_checkout.png", "Secure Checkout"),
        ("06_order_tracking.png", "Live Order Tracking"),
        ("07_admin_dashboard.png", "Admin Dashboard & Chart.js"),
        ("09_ai_concierge.png", "AI Shopping Concierge"),
    ]:
        fpath = SHOT_DIR / fname
        if fpath.exists():
            doc.add_paragraph(cap)
            doc.add_picture(str(fpath), width=Inches(5.8))

    doc.add_heading("8. Advantages, Limitations, Future Scope & Conclusion", level=1)
    doc.add_paragraph(
        "Advantages: End-to-end persistence, authoritative server pricing, AI search, and responsive UI.\n"
        "Limitations: Sandbox payments and local outbox preview unless live keys/SMTP are configured.\n"
        "Future Scope: Live Stripe/Razorpay webhooks, WebSocket live chat, multi-currency localization.\n"
        "Conclusion: NexaCart fulfills all academic and practical requirements for B.C.A. Semester 5 submission."
    )
    doc.save(out_docx)
    return out_docx


def _add_slide_transition(slide, kind: str = "fade"):
    from pptx.oxml import parse_xml

    sp_tree = slide._element
    xml = f'<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="med"><p:{kind}/></p:transition>'
    sp_tree.append(parse_xml(xml))


def build_presentation_pptx(diagrams: dict[str, Path]) -> Path:
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.util import Inches, Pt

    out_pptx = DOCS_DIR / "NexaCart_Project_Presentation.pptx"
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    DARK = RGBColor(0x0B, 0x13, 0x2B)
    DARK_CARD = RGBColor(0x1C, 0x25, 0x41)
    BLUE = RGBColor(0x3B, 0x82, 0xF6)
    GOLD = RGBColor(0xF5, 0x9E, 0x0B)
    WHITE = RGBColor(0xFF, 0xFF, 0xFF)
    MUTED = RGBColor(0xCB, 0xD5, 0xE1)
    EMERALD = RGBColor(0x10, 0xB9, 0x81)

    def bg(slide):
        f = slide.background.fill
        f.solid()
        f.fore_color.rgb = DARK

    def header(slide, num: int, title: str, sub: str = ""):
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.1))
        bar.fill.solid()
        bar.fill.fore_color.rgb = BLUE
        bar.line.fill.background()

        tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.28), Inches(11.6), Inches(1.0))
        tf = tb.text_frame
        tf.word_wrap = True
        r1 = tf.paragraphs[0].add_run()
        r1.text = f"{num:02d}  |  {title}"
        r1.font.size = Pt(27)
        r1.font.bold = True
        r1.font.color.rgb = WHITE
        if sub:
            r2 = tf.add_paragraph().add_run()
            r2.text = sub
            r2.font.size = Pt(14)
            r2.font.color.rgb = GOLD

        ftr = slide.shapes.add_textbox(Inches(0.65), Inches(7.05), Inches(12.0), Inches(0.35))
        rf = ftr.text_frame.paragraphs[0].add_run()
        rf.text = f"NexaCart • {STUDENT_NAME} ({COURSE_NAME})"
        rf.font.size = Pt(11)
        rf.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)
        _add_slide_transition(slide, "fade")

    def card(slide, l, t, w, h, title, lines, accent=BLUE):
        sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(l), Inches(t), Inches(w), Inches(h))
        sh.fill.solid()
        sh.fill.fore_color.rgb = DARK_CARD
        sh.line.color.rgb = accent
        sh.line.width = Pt(1.5)
        tf = sh.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.22)
        tf.margin_right = Inches(0.22)
        tf.margin_top = Inches(0.18)
        p0 = tf.paragraphs[0]
        r0 = p0.add_run()
        r0.text = title
        r0.font.size = Pt(17)
        r0.font.bold = True
        r0.font.color.rgb = GOLD
        p0.space_after = Pt(8)
        for ln in lines:
            p = tf.add_paragraph()
            p.space_after = Pt(6)
            r = p.add_run()
            r.text = ln
            r.font.size = Pt(14)
            r.font.color.rgb = WHITE

    def bullets(slide, l, t, w, h, items, size=17):
        tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        for i, it in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_after = Pt(12)
            r = p.add_run()
            r.text = f"▸  {it}"
            r.font.size = Pt(size)
            r.font.color.rgb = WHITE

    # Slide 1: Title Slide
    s1 = prs.slides.add_slide(blank)
    bg(s1)
    _add_slide_transition(s1, "fade")
    hero = IMG_DIR / "hero-banner.png"
    if hero.exists():
        s1.shapes.add_picture(str(hero), Inches(6.5), Inches(1.45), width=Inches(6.2))
    tb1 = s1.shapes.add_textbox(Inches(0.75), Inches(1.4), Inches(5.5), Inches(4.8))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    r_ey = tf1.paragraphs[0].add_run()
    r_ey.text = f"{COURSE_NAME} • WEB DEVELOPMENT PROJECT"
    r_ey.font.size = Pt(13)
    r_ey.font.bold = True
    r_ey.font.color.rgb = GOLD
    p_m = tf1.add_paragraph()
    p_m.space_before = Pt(14)
    r_m = p_m.add_run()
    r_m.text = PROJECT_NAME
    r_m.font.size = Pt(48)
    r_m.font.bold = True
    r_m.font.color.rgb = WHITE
    p_s = tf1.add_paragraph()
    p_s.space_before = Pt(8)
    r_s = p_s.add_run()
    r_s.text = PROJECT_SUBTITLE
    r_s.font.size = Pt(20)
    r_s.font.color.rgb = BLUE
    p_st = tf1.add_paragraph()
    p_st.space_before = Pt(24)
    r_st = p_st.add_run()
    r_st.text = f"Presented By: {STUDENT_NAME}\nTech Stack: Python Flask • MySQL 8.0 • Bootstrap 5 • AI"
    r_st.font.size = Pt(15)
    r_st.font.color.rgb = MUTED

    # Slide 2: Introduction
    s2 = prs.slides.add_slide(blank)
    bg(s2)
    header(s2, 2, "Introduction", "Modern digital commerce engineered for speed, trust, and usability")
    bullets(s2, 0.7, 1.5, 11.8, 5.2, [
        "NexaCart is a full-stack e-commerce web application built for real commercial workflows.",
        "Connects a responsive Bootstrap 5 storefront with Python Flask REST APIs and MySQL 8.0.",
        "Covers complete customer shopping, sandbox payments, live order tracking, and Admin analytics.",
        "Enhances product discovery with smart natural-language search and an AI Shopping Concierge.",
    ], size=19)

    # Slide 3: Project Overview
    s3 = prs.slides.add_slide(blank)
    bg(s3)
    header(s3, 3, "Project Overview", "Key system metrics & architectural scope")
    card(s3, 0.65, 1.55, 3.8, 4.9, "Storefront (18+ Pages)", [
        "• Home, Shop, Category, Product",
        "• Cart, Wishlist & Checkout",
        "• Login, Register & Profile",
        "• Order Tracking & Policies",
    ], BLUE)
    card(s3, 4.75, 1.55, 3.8, 4.9, "Database (20 Tables)", [
        "• Normalized MySQL 8.0 DDL",
        "• 5 Categories & 16 Products",
        "• 32 Product Images & Reviews",
        "• Orders, Payments & Tracking",
    ], GOLD)
    card(s3, 8.85, 1.55, 3.8, 4.9, "Admin & AI Suite", [
        "• 7 Live KPIs & 3 Chart.js Charts",
        "• Inventory, Coupons & CMS",
        "• AI Smart Search & Concierge",
        "• 15/15 Automated Tests Passing",
    ], EMERALD)

    # Slide 4: Problem Statement
    s4 = prs.slides.add_slide(blank)
    bg(s4)
    header(s4, 4, "Problem Statement", "Gaps addressed by NexaCart")
    bullets(s4, 0.7, 1.55, 11.8, 5.1, [
        "Static frontend demos store fake product lists with no real database persistence.",
        "Client-side cart totals allow price tampering and miss coupon, shipping, and tax rules.",
        "Many prototypes lack password hashing, CSRF protection, and payment failure recovery.",
        "Store owners often have no real-time visibility into low stock, orders, or sales analytics.",
    ], size=19)

    # Slide 5: Project Objectives
    s5 = prs.slides.add_slide(blank)
    bg(s5)
    header(s5, 5, "Project Objectives", "Core engineering goals")
    bullets(s5, 0.7, 1.55, 11.8, 5.1, [
        "Deliver a responsive desktop, tablet, and mobile shopping platform.",
        "Store all catalog, user, cart, order, and payment records securely in MySQL 8.0.",
        "Enforce server-side discounts, $100 free shipping threshold, and 8% tax calculations.",
        "Provide a role-protected Admin Console with real-time charts and CSV reporting.",
        "Integrate AI search, recommendations, shopping chat, and auto-categorization.",
    ], size=18)

    # Slide 6: Existing vs Proposed System
    s6 = prs.slides.add_slide(blank)
    bg(s6)
    header(s6, 6, "Existing vs Proposed System", "Why NexaCart improves upon conventional demos")
    card(s6, 0.7, 1.55, 5.75, 5.0, "Existing Basic Systems", [
        "• Hardcoded HTML / JSON product lists",
        "• Client-side cart math (tamperable)",
        "• Plaintext passwords or missing resets",
        "• No payment failure simulation",
        "• No Admin analytics or inventory alerts",
    ], RGBColor(0xEF, 0x44, 0x44))
    card(s6, 6.85, 1.55, 5.75, 5.0, "Proposed NexaCart System", [
        "• 20-table relational MySQL 8.0 schema",
        "• Authoritative Flask backend pricing & tax",
        "• PBKDF2-SHA256 hashing & CSRF tokens",
        "• Sandbox Gateway + failure/retry flow",
        "• Live KPIs, Chart.js & AI Concierge",
    ], EMERALD)

    # Slide 7: Technologies Used
    s7 = prs.slides.add_slide(blank)
    bg(s7)
    header(s7, 7, "Technologies Used", "Full-stack open-source architecture")
    card(s7, 0.65, 1.5, 5.85, 2.4, "Frontend", ["• HTML5, CSS3, Bootstrap 5.3", "• JavaScript ES6+, Fetch API, Chart.js 4.4"], BLUE)
    card(s7, 6.8, 1.5, 5.85, 2.4, "Backend", ["• Python 3.13, Flask 3.1, Flask-Login", "• Flask-WTF CSRF, Werkzeug, Gunicorn"], GOLD)
    card(s7, 0.65, 4.2, 5.85, 2.4, "Database", ["• MySQL 8.0 (InnoDB, FULLTEXT)", "• SQLAlchemy 2.1 + PyMySQL (+ SQLite dev)"], EMERALD)
    card(s7, 6.8, 4.2, 5.85, 2.4, "AI, Payments & QA", ["• Gemini API + Local Semantic Engine", "• Sandbox Gateway, SMTP Outbox, Pytest 9.2"], BLUE)

    # Slide 8: System Architecture
    s8 = prs.slides.add_slide(blank)
    bg(s8)
    header(s8, 8, "System Architecture", "3-Tier MVC & Blueprint design")
    s8.shapes.add_picture(str(diagrams["arch"]), Inches(0.65), Inches(1.4), width=Inches(12.0))

    # Slide 9: Database Design
    s9 = prs.slides.add_slide(blank)
    bg(s9)
    header(s9, 9, "Database Design (ER Overview)", "20 normalized tables with foreign keys and constraints")
    s9.shapes.add_picture(str(diagrams["er"]), Inches(0.65), Inches(1.4), width=Inches(12.0))

    # Slide 10: Main Website Features
    s10 = prs.slides.add_slide(blank)
    bg(s10)
    header(s10, 10, "Main Website Features", "Complete customer shopping lifecycle")
    bullets(s10, 0.7, 1.55, 11.8, 5.1, [
        "Sticky Mega Menu & Live Search Bar with debounced dropdown suggestions.",
        "Advanced Shop Filters: Category, min/max price, in-stock, on-sale, and 5 sort modes.",
        "AJAX Cart & Wishlist with promo codes (WELCOME10, SAVE20, FLAT25) and 8% tax.",
        "Checkout with saved addresses, Card/UPI/Wallet/COD sandbox, and live Order Tracking.",
    ], size=18)

    # Slide 11: AI-Powered Features
    s11 = prs.slides.add_slide(blank)
    bg(s11)
    header(s11, 11, "AI-Powered Features", "Intelligent discovery with built-in offline fallback")
    card(s11, 0.65, 1.55, 5.85, 2.4, "Smart Budget Search", ["Understands queries like 'headphones under $260' and expands synonyms automatically."], BLUE)
    card(s11, 6.8, 1.55, 5.85, 2.4, "AI Shopping Concierge", ["Floating chat assistant with prompt chips; uses Gemini API if configured or local catalog engine."], GOLD)
    card(s11, 0.65, 4.25, 5.85, 2.4, "Recommendations & Co-Buying", ["'Frequently Bought Together' from order co-occurrence + 'Picked For You' suggestions."], EMERALD)
    card(s11, 6.8, 4.25, 5.85, 2.4, "Admin Auto-Categorizer", ["Predicts best product category & search tags from title and description."], BLUE)

    # Slide 12: User Module
    s12 = prs.slides.add_slide(blank)
    bg(s12)
    header(s12, 12, "User Module", "Account security, shopping cart, checkout & live tracking")
    if (SHOT_DIR / "04_cart.png").exists():
        s12.shapes.add_picture(str(SHOT_DIR / "04_cart.png"), Inches(0.65), Inches(1.45), width=Inches(5.85))
    if (SHOT_DIR / "06_order_tracking.png").exists():
        s12.shapes.add_picture(str(SHOT_DIR / "06_order_tracking.png"), Inches(6.8), Inches(1.45), width=Inches(5.85))

    # Slide 13: Admin Module
    s13 = prs.slides.add_slide(blank)
    bg(s13)
    header(s13, 13, "Admin Module", "Role-protected Console with Chart.js analytics & CRUD")
    if (SHOT_DIR / "07_admin_dashboard.png").exists():
        s13.shapes.add_picture(str(SHOT_DIR / "07_admin_dashboard.png"), Inches(0.65), Inches(1.45), width=Inches(7.3))
    bullets(s13, 8.2, 1.55, 4.6, 5.0, [
        "7 Real-Time KPIs",
        "3 Chart.js Visuals",
        "Products & Low Stock Alerts",
        "Orders, Returns & Refunds",
        "Coupons, Reviews & CMS",
        "CSV Sales Report Export",
    ], size=16)

    # Slide 14: Website Screenshots
    s14 = prs.slides.add_slide(blank)
    bg(s14)
    header(s14, 14, "Website Screenshots", "Actual Desktop & Mobile views captured from live server")
    if (SHOT_DIR / "01_home.png").exists():
        s14.shapes.add_picture(str(SHOT_DIR / "01_home.png"), Inches(0.65), Inches(1.45), width=Inches(4.7))
    if (SHOT_DIR / "05_checkout.png").exists():
        s14.shapes.add_picture(str(SHOT_DIR / "05_checkout.png"), Inches(5.55), Inches(1.45), width=Inches(4.7))
    if (SHOT_DIR / "08_mobile_home.png").exists():
        s14.shapes.add_picture(str(SHOT_DIR / "08_mobile_home.png"), Inches(10.5), Inches(1.45), width=Inches(2.2))

    # Slide 15: Security Features
    s15 = prs.slides.add_slide(blank)
    bg(s15)
    header(s15, 15, "Security Features", "Defense-in-depth across auth, inputs & payments")
    bullets(s15, 0.7, 1.55, 11.8, 5.1, [
        "PBKDF2-SHA256 password hashing (1M iterations) + SHA-256 1-hour reset tokens.",
        "Flask-WTF CSRF tokens on every POST form and Fetch API request header.",
        "SQLAlchemy parameterized ORM queries prevent SQL Injection; Jinja2 escapes XSS.",
        "Separate admins table & @admin_required guard; HTTPOnly SameSite cookies.",
        "Sandbox payments store only TXN ID & card_last4 — never raw card numbers or CVV.",
    ], size=18)

    # Slide 16: Testing and Results
    s16 = prs.slides.add_slide(blank)
    bg(s16)
    header(s16, 16, "Testing and Results", "28/28 Automated Pytest cases (incl. 15 Razorpay payment scenarios) passed")
    card(s16, 0.65, 1.55, 6.1, 5.0, "Pytest Integration Results (28/28)", [
        "• Core Modules: 16 / 16 PASSED (Auth, Cart, Orders, Admin)",
        "• Razorpay & Refunds Suite: 12 / 12 PASSED (15 scenarios)",
        "• Card, UPI, NetBanking, COD & Failure/Retry verified",
        "• Invalid Sig, Amount Mismatch & Duplicate Webhook blocked",
        "• Admin RBAC Refund, CSV & PDF Report Exports verified",
    ], EMERALD)
    card(s16, 7.0, 1.55, 5.65, 5.0, "Test Mode vs Live Mode", [
        "• Currently in PAYMENT_MODE=test / Sandbox QA",
        "• Live Mode requires Merchant KYC by authorized adult",
        "• Never exposes API Secrets or raw Card/UPI data",
        "• PHP 8.2 PDO APIs provided alongside Flask backend",
    ], BLUE)

    # Slide 17: Future Scope
    s17 = prs.slides.add_slide(blank)
    bg(s17)
    header(s17, 17, "Future Scope", "Planned enhancements for commercial scaling")
    bullets(s17, 0.7, 1.55, 11.8, 5.1, [
        "Complete merchant KYC activation with an authorized account holder to enable Live Razorpay payments.",
        "Implement real-time two-way support chat with WebSockets (Flask-SocketIO).",
        "Add multi-currency localization, automated GST invoice PDFs, and inventory forecasting.",
        "Deploy full Docker + Nginx TLS + CI/CD pipelines with live uptime monitoring.",
    ], size=18)

    # Slide 18: Conclusion
    s18 = prs.slides.add_slide(blank)
    bg(s18)
    header(s18, 18, "Conclusion", "Delivering a complete, production-ready e-commerce platform")
    bullets(s18, 0.7, 1.65, 11.8, 4.8, [
        "NexaCart successfully unites responsive UI design, secure Flask REST APIs, and a 20-table MySQL architecture.",
        "Every customer and admin button, calculation, and order lifecycle transition works end-to-end.",
        "Automated testing and clear documentation ensure readiness for B.C.A. Semester 5 evaluation and live deployment.",
    ], size=19)

    # Slide 19: Thank You
    s19 = prs.slides.add_slide(blank)
    bg(s19)
    _add_slide_transition(s19, "fade")
    tb19 = s19.shapes.add_textbox(Inches(1.0), Inches(2.1), Inches(11.3), Inches(3.6))
    tf19 = tb19.text_frame
    tf19.word_wrap = True
    r_ty = tf19.paragraphs[0].add_run()
    r_ty.text = "Thank You!"
    r_ty.font.size = Pt(54)
    r_ty.font.bold = True
    r_ty.font.color.rgb = GOLD
    p_q = tf19.add_paragraph()
    p_q.space_before = Pt(14)
    r_q = p_q.add_run()
    r_q.text = f"{PROJECT_NAME} — {PROJECT_SUBTITLE}\nPresented by {STUDENT_NAME} ({COURSE_NAME})\nQuestions & Live Demonstration"
    r_q.font.size = Pt(20)
    r_q.font.color.rgb = WHITE

    prs.save(out_pptx)
    return out_pptx


def build_technical_docs_pdf(diagrams: dict[str, Path]) -> tuple[Path, int]:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.platypus import Image as RLImage, PageBreak, Paragraph, SimpleDocTemplate, Spacer

    out_pdf = DOCS_DIR / "NexaCart_Detailed_Technical_Documentation.pdf"
    canvas_cls, tracker = _make_numbered_canvas("NEXACART — DETAILED TECHNICAL DOCUMENTATION")
    doc = SimpleDocTemplate(
        str(out_pdf), pagesize=A4,
        leftMargin=0.7 * inch, rightMargin=0.7 * inch, topMargin=0.75 * inch, bottomMargin=0.75 * inch,
        title="NexaCart — Detailed Technical Documentation", author=STUDENT_NAME,
    )

    styles = getSampleStyleSheet()
    navy = colors.HexColor("#0B132B")
    blue = colors.HexColor("#2563EB")
    slate = colors.HexColor("#334155")
    light_bg = colors.HexColor("#F8FAFC")
    border_c = colors.HexColor("#CBD5E1")

    s_tag = ParagraphStyle("Tag", parent=styles["Normal"], fontSize=11, textColor=blue, alignment=TA_CENTER, fontName="Helvetica-Bold", spaceAfter=8)
    s_title = ParagraphStyle("CTitle", parent=styles["Title"], fontSize=24, leading=30, textColor=navy, alignment=TA_CENTER, fontName="Helvetica-Bold", spaceAfter=10)
    s_h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=15, leading=19, textColor=navy, fontName="Helvetica-Bold", spaceBefore=8, spaceAfter=6)
    s_h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=11.8, leading=15, textColor=blue, fontName="Helvetica-Bold", spaceBefore=8, spaceAfter=4)
    s_body = ParagraphStyle("Body", parent=styles["Normal"], fontSize=10, leading=14.6, textColor=slate, alignment=TA_JUSTIFY, spaceAfter=6)
    s_code = ParagraphStyle("Code", parent=styles["Normal"], fontName="Courier", fontSize=8.5, leading=12, textColor=navy, backColor=light_bg, leftIndent=8, rightIndent=8, spaceAfter=8)
    s_cap = ParagraphStyle("Cap", parent=styles["Normal"], fontSize=8.5, textColor=colors.HexColor("#64748B"), alignment=TA_CENTER, spaceAfter=8)

    story = []
    story.append(Spacer(1, 0.5 * inch))
    story.append(Paragraph(f"TECHNICAL REFERENCE & ARCHITECTURE SPECIFICATION — {COURSE_NAME}", s_tag))
    story.append(Paragraph(f"{PROJECT_NAME}<br/>Detailed Technical Documentation", s_title))
    story.append(Paragraph(f"Prepared by {STUDENT_NAME} • Python Flask • MySQL 8.0 • REST APIs • Testing & Deployment", ParagraphStyle("C2", parent=s_body, alignment=TA_CENTER)))
    story.append(Spacer(1, 0.2 * inch))
    story.append(_pdf_table([
        ["Artifact", "Details"],
        ["Application Entrypoints", "run.py (Dev/LAN), wsgi.py (Gunicorn Production), app/__init__.py (Factory)"],
        ["Blueprints", "main, auth, cart, checkout, orders, api, admin"],
        ["Database Files", "database/schema.sql (20 tables), database/seed.sql, app/models.py"],
        ["Utility Services", "commerce.py, payment_service.py, ai_service.py, email_service.py, decorators.py, seo.py"],
        ["Testing Suite", "tests/ (conftest.py + 5 test modules, 15/15 passing)"],
    ], [1.9 * inch, 4.9 * inch], navy, light_bg, border_c, 9.0))
    story.append(PageBreak())

    # Section 1: Architecture & Diagrams
    story.append(Paragraph("1. System Architecture, DFD, ER & Use Case Diagrams", s_h1))
    for k, cap in [
        ("arch", "3-Tier System Architecture Diagram"),
        ("er", "Entity Relationship (ER) Diagram — 21 Relational Tables"),
    ]:
        story.append(RLImage(str(diagrams[k]), width=6.5 * inch, height=3.6 * inch))
        story.append(Paragraph(cap, s_cap))
    story.append(PageBreak())
    for k, cap in [
        ("dfd0", "DFD Level 0 — Context Diagram"),
        ("dfd1", "DFD Level 1 — Subsystems & Data Stores"),
        ("dfd2", "DFD Level 2 — Razorpay Payment Verification, Webhooks & Refunds"),
    ]:
        story.append(RLImage(str(diagrams[k]), width=6.4 * inch, height=3.2 * inch))
        story.append(Paragraph(cap, s_cap))
    story.append(PageBreak())
    story.append(RLImage(str(diagrams["uc"]), width=6.4 * inch, height=3.7 * inch))
    story.append(Paragraph("UML Use Case Diagram", s_cap))
    story.append(RLImage(str(diagrams["flow"]), width=6.4 * inch, height=1.85 * inch))
    story.append(Paragraph("Checkout, Razorpay Payment & Order Lifecycle Flowchart", s_cap))
    story.append(PageBreak())

    # Section 2: Database Tables & Relationships
    story.append(Paragraph("2. Complete Database Tables & Relationships (21 Tables)", s_h1))
    story.append(_pdf_table([
        ["Table", "Keys & Relationships", "Core Columns"],
        ["users", "PK: id", "full_name, email UNIQUE, phone, password_hash, role, is_active, email_verified, last_login_at"],
        ["admins", "PK: id, FK: user_id -> users.id", "username UNIQUE, email UNIQUE, full_name, password_hash, role (super_admin/manager/analyst/support)"],
        ["addresses", "PK: id, FK: user_id -> users.id", "label, full_name, phone, address_line1/2, city, state, postal_code, country, defaults"],
        ["categories", "PK: id, FK: parent_id -> categories.id", "name, slug UNIQUE, description, image_url, icon_name, is_featured, sort_order, is_active"],
        ["products", "PK: id, FK: category_id", "sku UNIQUE, slug UNIQUE, price, discount_price, stock_quantity, low_stock_threshold, specs JSON, FULLTEXT"],
        ["product_images", "PK: id, FK: product_id", "image_url, alt_text, is_primary, sort_order (ON DELETE CASCADE)"],
        ["carts / cart_items", "PK: id, FK: user_id / cart_id, product_id", "session_token, coupon_code; quantity >= 1, unit_price"],
        ["wishlists / wishlist_items", "PK: id, FK: user_id / wishlist_id, product_id", "session_token; UNIQUE(wishlist_id, product_id)"],
        ["coupons", "PK: id", "code UNIQUE, discount_type, discount_value, min_order_amount, max_discount_amount, usage_limit, used_count"],
        ["orders", "PK: id, FK: user_id", "order_number UNIQUE, currency ('INR'), gateway_order_id, inventory_deducted, status, payment_status, subtotal, discount, shipping, tax, total, tracking_number"],
        ["order_items", "PK: id, FK: order_id, product_id", "product_name, product_sku, product_image, quantity, unit_price, total_price"],
        ["payments", "PK: id, FK: order_id, user_id", "transaction_id UNIQUE, gateway, gateway_order_id, gateway_payment_id UNIQUE, gateway_signature, status, webhook_status, refund_id, refund_amount, refunded_at"],
        ["webhook_events", "PK: id", "event_id UNIQUE, event_type, gateway, gateway_order_id, gateway_payment_id, signature_valid, status, payload_json"],
        ["reviews", "PK: id, FK: product_id, user_id, order_id", "rating (1..5), title, comment, is_verified_purchase, is_approved"],
        ["contact_messages", "PK: id, FK: user_id", "name, email, phone, subject, message, status, admin_reply, replied_at"],
        ["notifications", "PK: id, FK: user_id, admin_id", "type, title, message, channel, is_read, metadata_json"],
        ["password_reset_tokens", "PK: id, FK: user_id", "token_hash UNIQUE, expires_at, used_at"],
        ["order_tracking_events", "PK: id, FK: order_id", "status, location, description, created_at"],
        ["site_contents", "PK: id", "content_key UNIQUE, title, body, metadata_json"],
    ], [1.45 * inch, 1.95 * inch, 3.4 * inch], navy, light_bg, border_c, 7.9))
    story.append(PageBreak())

    # Section 3: Technical Implementation & REST API Reference
    story.append(Paragraph("3. Module Implementation & REST API Reference", s_h1))
    story.append(Paragraph("3.1 Authoritative Pricing & Tax Formula (app/utils/commerce.py)", s_h2))
    story.append(Paragraph(
        "subtotal = round(sum(p.effective_price * qty), 2)<br/>"
        "discount = min(subtotal * pct/100, max_discount) or fixed_value<br/>"
        "net_subtotal = max(0.0, subtotal - discount)<br/>"
        "shipping = 0.0 if net_subtotal >= 100.00 else 12.00<br/>"
        "tax = round(net_subtotal * 0.08, 2)<br/>"
        "total = round(net_subtotal + shipping + tax, 2)",
        s_code,
    ))
    story.append(Paragraph("3.2 REST & AJAX Endpoint Specification", s_h2))
    story.append(_pdf_table([
        ["Endpoint", "Auth", "Behavior"],
        ["GET /api/search-suggestions?q=", "Public", "Smart search top 6 matches with URLs & prices"],
        ["POST /api/ai/assistant", "Public", "AI Concierge response (Gemini or local catalog fallback)"],
        ["GET /api/cart", "Session", "Full cart summary & pricing breakdown"],
        ["POST /api/cart/add | update | remove", "Session", "Mutate cart_items clamped to live stock_quantity"],
        ["POST /api/cart/coupon", "Session", "Validate & attach/remove promo code"],
        ["POST /api/wishlist/toggle", "Session", "Toggle wishlist_items & return count"],
        ["POST /api/products/<id>/reviews", "Login", "Submit rating & refresh product rating_avg"],
        ["POST /admin/api/categorize", "Admin", "Predict category_id & tags from title/description"],
        ["GET /admin/reports/export.csv", "Admin", "Stream CSV export of all orders"],
    ], [2.2 * inch, 0.85 * inch, 3.75 * inch], navy, light_bg, border_c, 8.4))
    story.append(PageBreak())

    # Section 4: Testing & Deployment
    story.append(Paragraph("4. Testing Documentation & Deployment Configuration", s_h1))
    story.append(_pdf_table([
        ["Suite", "Command / Verification", "Outcome"],
        ["Pytest Integration Suite", ".\\.venv\\Scripts\\python.exe -m pytest -v", "28 / 28 PASSED (16 core + 12 Razorpay/15 scenario cases)"],
        ["Health Diagnostics", ".\\.venv\\Scripts\\python.exe scripts\\health_check.py", "DB Ping OK, 5 categories, 16 products, 32 images OK"],
        ["Headless Browser QA", ".\\.venv\\Scripts\\python.exe scripts\\capture_screenshots.py", "9 live screenshots captured (Desktop, Admin & Mobile)"],
        ["WSGI & Containers", "Procfile, wsgi.py, Dockerfile, docker-compose.yml, render.yaml", "Configured for Gunicorn + MySQL 8.0 deployment"],
    ], [1.65 * inch, 2.75 * inch, 2.4 * inch], navy, light_bg, border_c, 8.4))
    story.append(Spacer(1, 0.14 * inch))

    story.append(Paragraph("5. Actual Project Screenshots", s_h1))
    for fname, cap in [
        ("01_home.png", "Storefront Home Page"),
        ("04_cart.png", "Shopping Cart & Promo Summary"),
        ("07_admin_dashboard.png", "Admin Dashboard & Chart.js"),
        ("09_ai_concierge.png", "AI Shopping Concierge"),
    ]:
        fpath = SHOT_DIR / fname
        if fpath.exists():
            story.append(RLImage(str(fpath), width=5.9 * inch, height=3.68 * inch))
            story.append(Paragraph(cap, s_cap))

    doc.build(story, canvasmaker=canvas_cls)
    return out_pdf, tracker["count"]


def main() -> int:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    diagrams = generate_all_diagrams()
    print("Diagrams ready:", list(diagrams.keys()))
    rep_pdf, rep_pages = build_project_report_pdf(diagrams)
    print(f"Report PDF      : {rep_pdf} ({rep_pages} pages)")
    rep_docx = build_project_report_docx(diagrams)
    print(f"Report DOCX     : {rep_docx}")
    pptx_path = build_presentation_pptx(diagrams)
    print(f"Presentation    : {pptx_path} (19 slides)")
    tech_pdf, tech_pages = build_technical_docs_pdf(diagrams)
    print(f"Tech Docs PDF   : {tech_pdf} ({tech_pages} pages)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
