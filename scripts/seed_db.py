"""Seed initial catalog, users, admin, coupons, reviews, orders, and site content."""
import argparse
import sys
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

load_dotenv(ROOT / ".env")

from app import create_app  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import (  # noqa: E402
    Address,
    Admin,
    Category,
    ContactMessage,
    Coupon,
    Notification,
    Order,
    OrderItem,
    OrderTrackingEvent,
    Payment,
    Product,
    ProductImage,
    Review,
    SiteContent,
    User,
)


def seed_database(force_reset: bool = False) -> None:
    if force_reset:
        db.drop_all()
    db.create_all()

    if Category.query.count() > 0 and not force_reset:
        print("Database already seeded. Skipping duplicate seed.")
        return

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    # 1. Users
    demo_customer = User(
        full_name="Sophia Carter",
        email="customer@nexacart.demo",
        phone="+1-555-014-8821",
        role="customer",
        is_active=True,
        email_verified=True,
    )
    demo_customer.set_password("Customer@123")

    vip_customer = User(
        full_name="Marcus Vance",
        email="marcus@nexacart.demo",
        phone="+1-555-019-3342",
        role="vip",
        is_active=True,
        email_verified=True,
    )
    vip_customer.set_password("Customer@123")

    admin_linked_user = User(
        full_name="Elena Rostova",
        email="admin@nexacart.demo",
        phone="+1-555-010-0001",
        role="admin",
        is_active=True,
        email_verified=True,
    )
    admin_linked_user.set_password("Admin@123")

    db.session.add_all([demo_customer, vip_customer, admin_linked_user])
    db.session.flush()

    # 2. Admin account
    super_admin = Admin(
        user_id=admin_linked_user.id,
        username="admin",
        email="admin@nexacart.demo",
        full_name="Elena Rostova",
        role="super_admin",
        is_active=True,
    )
    super_admin.set_password("Admin@123")
    db.session.add(super_admin)

    # 3. Saved Addresses
    db.session.add(Address(
        user_id=demo_customer.id,
        label="Home",
        full_name="Sophia Carter",
        phone="+1-555-014-8821",
        address_line1="742 Evergreen Terrace, Apt 4B",
        city="San Francisco",
        state="CA",
        postal_code="94107",
        country="United States",
        is_default_shipping=True,
        is_default_billing=True,
    ))

    # 4. Categories (6 flagship departments covering Electronics, Fashion, Home & Kitchen, Beauty, Sports & Accessories)
    cats_spec = [
        ("Electronics & Audio", "electronics", "Smartphones, pro laptops, flagship acoustics, and wearables.", "/static/img/categories/electronics.webp", "bi-cpu", True, 1),
        ("Fashion & Wear", "fashion", "Men's & women's tailoring, full-grain leather bags, and footwear.", "/static/img/categories/fashion.webp", "bi-bag", True, 2),
        ("Home & Kitchen", "home-living", "Architectural lighting, barista appliances, furniture, and kitchenware.", "/static/img/categories/home-living.webp", "bi-house-heart", True, 3),
        ("Beauty & Personal Care", "beauty-personal-care", "Clinical botanical skincare serums and ionic salon styling tools.", "/static/img/categories/beauty-personal-care.webp", "bi-droplet-half", True, 4),
        ("Sports & Fitness", "fitness-wellness", "Percussive recovery tech, cork mats, and active wellness essentials.", "/static/img/categories/fitness-wellness.webp", "bi-heart-pulse", True, 5),
        ("Accessories", "accessories", "Polarized eyewear, vacuum flasks, organizers, and travel gear.", "/static/img/categories/accessories.webp", "bi-stars", True, 6),
    ]
    cat_map = {}
    for name, slug, desc, img, icon, feat, order in cats_spec:
        c = Category(
            name=name, slug=slug, description=desc, image_url=img,
            icon_name=icon, is_featured=feat, sort_order=order, is_active=True
        )
        db.session.add(c)
        db.session.flush()
        cat_map[slug] = c

    # 5. Products (16 rich products across 5 categories)
    products_spec = [
        {
            "cat": "electronics", "sku": "NV-AUD-101", "slug": "aether-anc-headphones",
            "name": "Aether Studio ANC Wireless Headphones", "brand": "Aether Acoustics",
            "short": "45dB adaptive noise cancellation, 50-hour battery, spatial audio.",
            "desc": "Engineered with custom 40mm beryllium-coated drivers and dual-chip adaptive ANC, the Aether Studio delivers reference-grade clarity across every frequency. Crafted from anodized aluminum and memory-foam lambskin ear cushions for all-day comfort.",
            "price": "299.00", "discount": "249.00", "stock": 42, "low": 10,
            "tags": "headphones,wireless,anc,audio,bluetooth,studio",
            "specs": {"Driver": "40mm Dynamic", "Battery": "50 Hours", "Bluetooth": "5.4 Multipoint", "Weight": "258g"},
            "featured": True, "best": True, "new": False, "sales": 340,
        },
        {
            "cat": "electronics", "sku": "NV-WRB-102", "slug": "lumina-smartwatch-pro",
            "name": "Lumina Titanium Smartwatch Pro", "brand": "Lumina Tech",
            "short": "Grade-5 titanium bezel, sapphire AMOLED, dual-band GPS & ECG.",
            "desc": "Built for endurance and executive style, Lumina Pro pairs a 1.43-inch sapphire LTPO AMOLED display with 14-day battery autonomy, continuous HRV recovery tracking, and contactless NFC payments.",
            "price": "389.00", "discount": "339.00", "stock": 28, "low": 8,
            "tags": "smartwatch,watch,fitness,titanium,wearable,gps",
            "specs": {"Case": "45mm Grade-5 Titanium", "Water Resistance": "10 ATM", "Battery": "14 Days", "Sensors": "ECG, SpO2, Dual-GPS"},
            "featured": True, "best": True, "new": True, "sales": 215,
        },
        {
            "cat": "electronics", "sku": "NV-KBD-103", "slug": "keycraft-mech-keyboard",
            "name": "KeyCraft 75% Gasket Mechanical Keyboard", "brand": "KeyCraft",
            "short": "Hot-swappable tactile switches, CNC aluminum frame, tri-mode wireless.",
            "desc": "Precision CNC-machined 6063 aluminum chassis with triple-layer Poron acoustic dampening and PBT dye-sub keycaps. Switch effortlessly between 3 Bluetooth devices, 2.4GHz low-latency dongle, or USB-C.",
            "price": "179.00", "discount": "149.00", "stock": 35, "low": 10,
            "tags": "keyboard,mechanical,wireless,desk,laptop,workspace",
            "specs": {"Layout": "75% (84 Keys)", "Mount": "Poron Gasket", "Battery": "4000mAh", "Connectivity": "USB-C / 2.4G / BT 5.3"},
            "featured": True, "best": False, "new": True, "sales": 168,
        },
        {
            "cat": "electronics", "sku": "NV-AUD-104", "slug": "sonic-pocket-earbuds",
            "name": "SonicPods Ultra Spatial Earbuds", "brand": "Aether Acoustics",
            "short": "Lossless Hi-Res codec, wireless charging case, IPX5 sweatproof.",
            "desc": "Pocket-sized acoustic precision with hybrid active noise cancellation, 6-mic AI wind-noise reduction for crystal-clear calls, and 36 hours combined battery life.",
            "price": "159.00", "discount": None, "stock": 6, "low": 10,
            "tags": "earbuds,headphones,wireless,audio,bluetooth,compact",
            "specs": {"Drivers": "11mm Dual-Magnet", "ANC": "Hybrid -42dB", "Protection": "IPX5", "Charging": "USB-C & Qi"},
            "featured": False, "best": True, "new": False, "sales": 412,
        },
        {
            "cat": "electronics", "sku": "NV-CAM-105", "slug": "nomad-4k-webcam",
            "name": "Nomad 4K HDR Studio Webcam", "brand": "Optix Labs",
            "short": "Sony STARVIS 2 sensor, AI auto-framing, dual studio mics.",
            "desc": "Look razor-sharp in any lighting condition with a large 1/1.2-inch low-light sensor, true 4K60fps capture, magnetic privacy shutter, and hardware HDR.",
            "price": "199.00", "discount": "169.00", "stock": 19, "low": 8,
            "tags": "webcam,4k,creator,desk,laptop,streaming",
            "specs": {"Resolution": "4K 60fps / 1080p 120fps", "Sensor": "1/1.2\" STARVIS 2", "Field of View": "65°–90° Adjustable", "Mount": "Magnetic Monitor Clip"},
            "featured": False, "best": False, "new": True, "sales": 94,
        },
        {
            "cat": "fashion", "sku": "NV-BAG-201", "slug": "meridian-leather-backpack",
            "name": "Meridian Full-Grain Leather Backpack", "brand": "Meridian Atelier",
            "short": "16\" padded laptop vault, weatherproof Italian leather, luggage pass-through.",
            "desc": "Handcrafted from vegetable-tanned full-grain Italian leather with brushed gunmetal YKK AquaGuard zippers, microfiber tech pocket, and hidden passport sleeve.",
            "price": "265.00", "discount": "219.00", "stock": 24, "low": 8,
            "tags": "backpack,bag,leather,travel,laptop,commute",
            "specs": {"Material": "Full-Grain Italian Leather", "Capacity": "22 Liters", "Laptop Fit": "Up to 16\"", "Weight": "1.15 kg"},
            "featured": True, "best": True, "new": False, "sales": 275,
        },
        {
            "cat": "fashion", "sku": "NV-APP-202", "slug": "solstice-merino-overshirt",
            "name": "Solstice Merino Wool Overshirt", "brand": "Nordic Loom",
            "short": "Breathable 310gsm Australian Merino, tailored architectural drape.",
            "desc": "Temperature-regulating merino wool woven into a structured overshirt that transitions effortlessly from studio mornings to evening dinners. Naturally odor-resistant and wrinkle-recovering.",
            "price": "185.00", "discount": None, "stock": 31, "low": 10,
            "tags": "overshirt,jacket,merino,wool,fashion,apparel",
            "specs": {"Fabric": "100% Extra-Fine Merino", "Weight": "310 GSM", "Buttons": "Corozo Nut", "Fit": "Modern Tailored"},
            "featured": False, "best": False, "new": True, "sales": 110,
        },
        {
            "cat": "fashion", "sku": "NV-FTW-203", "slug": "aero-runner-sneakers",
            "name": "Aeroknit Carbon Everyday Sneakers", "brand": "Veloce",
            "short": "Dual-density Pebax midsole, breathable 3D knit upper.",
            "desc": "Engineered for 12-hour city comfort with an ultra-lightweight nitrogen-infused midsole, seamless recycled knit upper, and high-grip Vibram outsole.",
            "price": "160.00", "discount": "135.00", "stock": 7, "low": 10,
            "tags": "sneakers,shoes,running,everyday,fashion,footwear",
            "specs": {"Upper": "Recycled 3D Knit", "Midsole": "Nitrogen Pebax Foam", "Drop": "8mm", "Weight": "240g"},
            "featured": False, "best": True, "new": False, "sales": 298,
        },
        {
            "cat": "accessories", "sku": "NV-EYE-204", "slug": "atelier-polarized-shades",
            "name": "Atelier Japanese Acetate Sunglasses", "brand": "Meridian Atelier",
            "short": "CR-39 polarized UV400 lenses, Takiron cellulose acetate.",
            "desc": "Hand-polished Japanese acetate frames fitted with anti-reflective polarized lenses and five-barrel titanium hinges. Includes hard vegan-leather travel case.",
            "price": "145.00", "discount": "119.00", "stock": 40, "low": 10,
            "tags": "sunglasses,eyewear,accessories,polarized,travel",
            "specs": {"Frame": "Takiron Acetate", "Lens": "Polarized UV400", "Hinge": "5-Barrel Titanium", "Width": "142mm"},
            "featured": False, "best": False, "new": True, "sales": 132,
        },
        {
            "cat": "home-living", "sku": "NV-KIT-301", "slug": "barista-espresso-station",
            "name": "Barista Precision PID Espresso Machine", "brand": "CremaWorks",
            "short": "15-bar Italian pump, PID thermal control, commercial 58mm portafilter.",
            "desc": "Pull cafe-caliber espresso at home with dual-PID temperature stability, low-pressure pre-infusion, and a pro-grade articulating steam wand for silky microfoam.",
            "price": "549.00", "discount": "479.00", "stock": 14, "low": 6,
            "tags": "espresso,coffee,kitchen,home,barista",
            "specs": {"Portafilter": "58mm Stainless", "Heating": "Dual PID Thermoblock", "Tank": "2.0L Removable", "Pressure": "9-Bar OPV Regulated"},
            "featured": True, "best": True, "new": False, "sales": 189,
        },
        {
            "cat": "home-living", "sku": "NV-LGT-302", "slug": "halo-architectural-lamp",
            "name": "Halo Architectural LED Desk Lamp", "brand": "Studio Lumos",
            "short": "CRI 97+ glare-free optics, stepless dimming & warm-to-cool shift.",
            "desc": "Balanced cantilever aluminum arm with touch-capacitive dimming (2700K–6000K) and ambient bias lighting to reduce eye strain during late-night focus sessions.",
            "price": "139.00", "discount": "115.00", "stock": 45, "low": 10,
            "tags": "lamp,lighting,desk,office,home,led",
            "specs": {"CRI": "97+ True Color", "Color Temp": "2700K - 6000K", "Brightness": "950 Lumens", "Body": "CNC Aluminum"},
            "featured": True, "best": False, "new": True, "sales": 156,
        },
        {
            "cat": "home-living", "sku": "NV-OFC-303", "slug": "cloudrest-ergo-chair",
            "name": "CloudRest Adaptive Mesh Task Chair", "brand": "Forma Ergonomics",
            "short": "Dynamic 4D lumbar support, breathable elastomeric mesh, 135° recline.",
            "desc": "Designed with orthopedic specialists for 8+ hour posture alignment. Features weight-activated tilt tension, 4D armrests, and a cast-aluminum five-star base.",
            "price": "495.00", "discount": "429.00", "stock": 9, "low": 10,
            "tags": "chair,ergonomic,office,desk,home,seating",
            "specs": {"Support": "Dynamic 4D Lumbar", "Max Load": "150 kg", "Armrests": "4D Soft-Touch", "Warranty": "5 Years"},
            "featured": False, "best": True, "new": False, "sales": 204,
        },
        {
            "cat": "home-living", "sku": "NV-HOM-304", "slug": "kuro-ceramic-diffuser",
            "name": "Kuro Matte Ceramic Aroma Diffuser", "brand": "Sora Living",
            "short": "Ultrasonic whisper-quiet mist, handcrafted stoneware vessel.",
            "desc": "A sculptural stoneware centerpiece that disperses pure essential oils across rooms up to 400 sq ft with 4-hour/8-hour timers and warm ambient base glow.",
            "price": "89.00", "discount": None, "stock": 52, "low": 10,
            "tags": "diffuser,ceramic,home,wellness,aroma",
            "specs": {"Material": "Handcrafted Stoneware", "Capacity": "180ml", "Coverage": "400 sq ft", "Noise": "< 22 dB"},
            "featured": False, "best": False, "new": True, "sales": 122,
        },
        {
            "cat": "fitness-wellness", "sku": "NV-REC-401", "slug": "pulse-recovery-gun",
            "name": "Pulse Pro Percussive Massager", "brand": "Kinetix",
            "short": "60 lbs stall force, 5-speed brushless motor, 5 titanium-grade heads.",
            "desc": "Deep-tissue myofascial recovery engineered in a whisper-quiet aluminum shell. Relieves muscle soreness in minutes with OLED pressure indicator.",
            "price": "219.00", "discount": "179.00", "stock": 27, "low": 8,
            "tags": "massage,recovery,fitness,wellness,percussion",
            "specs": {"Amplitude": "14mm Deep Tissue", "Force": "60 lbs Stall", "Battery": "4 Hours", "Noise": "38 dB"},
            "featured": True, "best": True, "new": False, "sales": 265,
        },
        {
            "cat": "fitness-wellness", "sku": "NV-YOG-402", "slug": "zenflow-cork-yoga-mat",
            "name": "ZenFlow Natural Cork & Tree Rubber Mat", "brand": "Sora Living",
            "short": "5mm studio cushioning, antimicrobial Portuguese cork surface.",
            "desc": "Naturally grippier when wet, this 100% PVC-free mat pairs sustainable Portuguese cork with high-density natural tree rubber for rock-solid joint support.",
            "price": "95.00", "discount": "79.00", "stock": 38, "low": 10,
            "tags": "yoga,mat,fitness,cork,wellness,studio",
            "specs": {"Dimensions": "183cm x 66cm", "Thickness": "5mm", "Surface": "Portuguese Cork", "Base": "Natural Tree Rubber"},
            "featured": False, "best": False, "new": True, "sales": 147,
        },
        {
            "cat": "accessories", "sku": "NV-HYD-403", "slug": "titan-insulated-flask",
            "name": "Titan Copper-Lined Vacuum Flask (1L)", "brand": "Kinetix",
            "short": "36h cold / 18h hot, leakproof titanium-coated chug cap.",
            "desc": "Triple-wall copper-lined 18/8 stainless steel keeps beverages ice-cold for 36 hours or piping hot for 18 hours, finished in scratch-resistant powder coat.",
            "price": "48.00", "discount": "39.00", "stock": 64, "low": 15,
            "tags": "bottle,flask,hydration,travel,accessories,fitness",
            "specs": {"Volume": "1000ml / 34oz", "Insulation": "Triple-Wall Copper", "Steel": "18/8 BPA-Free", "Cap": "Leakproof Loop"},
            "featured": False, "best": True, "new": False, "sales": 518,
        },
        {
            "cat": "electronics", "sku": "NV-MOB-106", "slug": "nexaphone-15-pro",
            "name": "NexaPhone 15 Pro 5G Smartphone (256GB)", "brand": "Lumina Tech",
            "short": "6.7-inch 120Hz LTPO OLED display, 50MP triple camera, Titanium frame.",
            "desc": "Flagship 5G mobile engineered in aerospace titanium with a 120Hz ProMotion OLED screen, OIS triple-lens optical zoom, all-day silicon battery, and 65W fast charging.",
            "price": "799.00", "discount": "729.00", "stock": 22, "low": 6,
            "tags": "mobile,smartphone,5g,phone,oled,camera,electronics",
            "specs": {"Display": "6.7\" 120Hz AMOLED", "Storage": "256GB UFS 4.0", "Camera": "50MP Triple OIS", "Battery": "5000mAh / 65W"},
            "featured": True, "best": True, "new": True, "sales": 388,
        },
        {
            "cat": "electronics", "sku": "NV-LAP-107", "slug": "aerobook-14-pro",
            "name": "AeroBook Pro 14\" Ultrabook Laptop", "brand": "Lumina Tech",
            "short": "14-inch 2.8K OLED laptop, 16GB RAM, 1TB NVMe SSD, 16h battery.",
            "desc": "CNC-milled space-gray unibody ultrabook weighing just 1.24 kg, powered by next-gen 12-core silicon, dual Thunderbolt 4 ports, and factory-calibrated 2.8K color accuracy.",
            "price": "1199.00", "discount": "1099.00", "stock": 16, "low": 5,
            "tags": "laptop,ultrabook,computer,oled,workstation,electronics",
            "specs": {"Display": "14\" 2.8K OLED 120Hz", "Memory": "16GB LPDDR5X", "Storage": "1TB PCIe 4.0 SSD", "Weight": "1.24 kg"},
            "featured": True, "best": False, "new": True, "sales": 176,
        },
        {
            "cat": "fashion", "sku": "NV-WMN-205", "slug": "atelier-silk-trench",
            "name": "Atelier Tailored Gabardine Trench Coat", "brand": "Meridian Atelier",
            "short": "Water-repellent cotton gabardine women's trench with storm flap.",
            "desc": "Architectural double-breasted women's trench tailored from tightly woven Italian cotton gabardine with horn buttons, self-tie waist belt, and breathable cupro lining.",
            "price": "249.00", "discount": "209.00", "stock": 18, "low": 6,
            "tags": "women,coat,trench,fashion,outerwear,apparel",
            "specs": {"Shell": "100% Italian Gabardine", "Lining": "Breathable Cupro", "Fit": "Belted Relaxed", "Finish": "Water-Repellent"},
            "featured": False, "best": False, "new": True, "sales": 142,
        },
        {
            "cat": "beauty-personal-care", "sku": "NV-BTY-501", "slug": "botanica-vitamin-c-serum",
            "name": "Botanica 15% Vitamin C + Ferulic Glow Serum", "brand": "Sora Botanics",
            "short": "Brightening antioxidant facial serum in UV-protective amber glass.",
            "desc": "Dermatologist-formulated 15% stabilized L-ascorbic acid paired with Ferulic Acid and Vitamin E to visibly brighten dullness, smooth texture, and protect skin barrier hydration.",
            "price": "129.00", "discount": "99.00", "stock": 48, "low": 10,
            "tags": "serum,skincare,beauty,vitamin c,cosmetic,personal care",
            "specs": {"Active": "15% L-Ascorbic + Ferulic", "Volume": "30ml Amber Dropper", "Skin Type": "All Skin Types", "Formula": "Fragrance-Free Vegan"},
            "featured": True, "best": True, "new": True, "sales": 310,
        },
        {
            "cat": "beauty-personal-care", "sku": "NV-BTY-502", "slug": "lumiere-ionic-styler",
            "name": "Lumiere Supersonic Ionic Hair Dryer", "brand": "Sora Botanics",
            "short": "110,000 RPM brushless motor, negative-ion frizz control, magnetic nozzles.",
            "desc": "Ultra-fast salon drying without extreme heat damage. Measures air temperature 40 times per second while negative ions seal cuticles for luminous smoothness.",
            "price": "289.00", "discount": "249.00", "stock": 20, "low": 6,
            "tags": "hair dryer,styler,beauty,personal care,grooming,salon",
            "specs": {"Motor": "110,000 RPM Digital", "Heat Control": "40x/sec NTC Sensor", "Attachments": "3 Magnetic Nozzles", "Cable": "2.8m Salon Cord"},
            "featured": False, "best": True, "new": True, "sales": 195,
        },
    ]

    prod_map = {}
    for pdata in products_spec:
        cat = cat_map[pdata["cat"]]
        p = Product(
            category_id=cat.id,
            sku=pdata["sku"],
            name=pdata["name"],
            slug=pdata["slug"],
            brand=pdata["brand"],
            short_description=pdata["short"],
            description=pdata["desc"],
            price=Decimal(pdata["price"]),
            discount_price=Decimal(pdata["discount"]) if pdata["discount"] else None,
            stock_quantity=pdata["stock"],
            low_stock_threshold=pdata["low"],
            tags=pdata["tags"],
            specifications_json=pdata["specs"],
            is_featured=pdata["featured"],
            is_bestseller=pdata["best"],
            is_new_arrival=pdata["new"],
            is_active=True,
            rating_avg=Decimal("4.80"),
            review_count=2,
            sales_count=pdata["sales"],
            views_count=pdata["sales"] * 4,
            meta_title=f"{pdata['name']} | NexaCart",
            meta_description=pdata["short"],
        )
        db.session.add(p)
        db.session.flush()
        db.session.add(ProductImage(
            product_id=p.id,
            image_url=f"/static/img/products/{pdata['slug']}.webp",
            alt_text=pdata["name"],
            is_primary=True,
            sort_order=0,
        ))
        db.session.add(ProductImage(
            product_id=p.id,
            image_url=f"/static/img/products/{pdata['slug']}-alt.webp",
            alt_text=f"{pdata['name']} Alternate View",
            is_primary=False,
            sort_order=1,
        ))
        prod_map[pdata["slug"]] = p

    # 6. Coupons
    coupons_spec = [
        Coupon(
            code="WELCOME10",
            description="10% off your entire order for new and returning shoppers.",
            discount_type="percentage",
            discount_value=Decimal("10.00"),
            min_order_amount=Decimal("25.00"),
            max_discount_amount=Decimal("50.00"),
            usage_limit=500,
            used_count=18,
            starts_at=now - timedelta(days=30),
            expires_at=now + timedelta(days=365),
            is_active=True,
        ),
        Coupon(
            code="SAVE20",
            description="20% off orders over $150 (up to $60 discount).",
            discount_type="percentage",
            discount_value=Decimal("20.00"),
            min_order_amount=Decimal("150.00"),
            max_discount_amount=Decimal("60.00"),
            usage_limit=250,
            used_count=9,
            starts_at=now - timedelta(days=15),
            expires_at=now + timedelta(days=180),
            is_active=True,
        ),
        Coupon(
            code="FLAT25",
            description="Flat $25 instant credit on orders $120+.",
            discount_type="fixed",
            discount_value=Decimal("25.00"),
            min_order_amount=Decimal("120.00"),
            max_discount_amount=Decimal("25.00"),
            usage_limit=100,
            used_count=4,
            starts_at=now - timedelta(days=10),
            expires_at=now + timedelta(days=90),
            is_active=True,
        ),
    ]
    db.session.add_all(coupons_spec)

    # 7. Reviews
    sample_reviews = [
        ("aether-anc-headphones", demo_customer.id, 5, "Reference clarity and unbeatable ANC", "Blocked out an entire 9-hour transatlantic flight effortlessly. Plush cushions and zero ear fatigue.", True),
        ("aether-anc-headphones", vip_customer.id, 5, "Best wireless headphones I own", "Multipoint switching between my MacBook and phone is instant. Warm, balanced soundstage.", True),
        ("lumina-smartwatch-pro", vip_customer.id, 5, "Titanium build looks genuinely timeless", "Battery easily lasted 12 days with GPS runs included. The sapphire screen has zero scratches.", True),
        ("meridian-leather-backpack", demo_customer.id, 5, "Elevated everyday carry", "Smells like real Tuscan leather and keeps my 16-inch laptop suspended safely above the base.", True),
        ("barista-espresso-station", vip_customer.id, 5, "Cafe-quality crema in under 3 minutes", "PID thermal stability makes back-to-back lattes effortless. Worth every penny.", True),
        ("keycraft-mech-keyboard", demo_customer.id, 4, "Thocky acoustics out of the box", "Heavy CNC aluminum body feels planted on the desk. Wireless latency is imperceptible.", True),
    ]
    for slug, uid, rating, title, comment, verified in sample_reviews:
        p = prod_map[slug]
        db.session.add(Review(
            product_id=p.id, user_id=uid, rating=rating, title=title,
            comment=comment, is_verified_purchase=verified, is_approved=True,
        ))
    db.session.flush()

    # Sync accurate review counts
    for p in prod_map.values():
        revs = Review.query.filter_by(product_id=p.id, is_approved=True).all()
        p.review_count = len(revs)
        p.rating_avg = Decimal(f"{(sum(r.rating for r in revs) / len(revs)):.2f}") if revs else Decimal("4.70")

    # 8. Sample Orders + Payments + Tracking Events (so analytics & order tracking work immediately)
    o1 = Order(
        order_number="NV-2026-10042",
        user_id=demo_customer.id,
        status="shipped",
        payment_status="paid",
        payment_method="card",
        subtotal=Decimal("288.00"),
        discount_amount=Decimal("28.80"),
        shipping_cost=Decimal("0.00"),
        tax_amount=Decimal("20.74"),
        total_amount=Decimal("279.94"),
        coupon_code="WELCOME10",
        shipping_full_name="Sophia Carter",
        shipping_phone="+1-555-014-8821",
        shipping_email="customer@nexacart.demo",
        shipping_address_line1="742 Evergreen Terrace, Apt 4B",
        shipping_city="San Francisco",
        shipping_state="CA",
        shipping_postal_code="94107",
        shipping_country="United States",
        billing_full_name="Sophia Carter",
        billing_address_line1="742 Evergreen Terrace, Apt 4B",
        billing_city="San Francisco",
        billing_state="CA",
        billing_postal_code="94107",
        billing_country="United States",
        tracking_number="NVEXP-88492014",
        carrier="NexaCart Express",
        estimated_delivery=(now + timedelta(days=2)).date(),
        inventory_deducted=True,
        created_at=now - timedelta(days=2),
    )
    o2 = Order(
        order_number="NV-2026-10038",
        user_id=demo_customer.id,
        status="delivered",
        payment_status="paid",
        payment_method="card",
        subtotal=Decimal("219.00"),
        discount_amount=Decimal("0.00"),
        shipping_cost=Decimal("0.00"),
        tax_amount=Decimal("17.52"),
        total_amount=Decimal("236.52"),
        shipping_full_name="Sophia Carter",
        shipping_phone="+1-555-014-8821",
        shipping_email="customer@nexacart.demo",
        shipping_address_line1="742 Evergreen Terrace, Apt 4B",
        shipping_city="San Francisco",
        shipping_state="CA",
        shipping_postal_code="94107",
        shipping_country="United States",
        billing_full_name="Sophia Carter",
        billing_address_line1="742 Evergreen Terrace, Apt 4B",
        billing_city="San Francisco",
        billing_state="CA",
        billing_postal_code="94107",
        billing_country="United States",
        tracking_number="NVEXP-77410029",
        carrier="NexaCart Express",
        estimated_delivery=(now - timedelta(days=4)).date(),
        inventory_deducted=True,
        created_at=now - timedelta(days=8),
    )
    o3 = Order(
        order_number="NV-2026-10045",
        user_id=vip_customer.id,
        status="processing",
        payment_status="paid",
        payment_method="upi",
        subtotal=Decimal("479.00"),
        discount_amount=Decimal("60.00"),
        shipping_cost=Decimal("0.00"),
        tax_amount=Decimal("33.52"),
        total_amount=Decimal("452.52"),
        coupon_code="SAVE20",
        shipping_full_name="Marcus Vance",
        shipping_phone="+1-555-019-3342",
        shipping_email="marcus@nexacart.demo",
        shipping_address_line1="400 Market Street, Suite 1200",
        shipping_city="San Francisco",
        shipping_state="CA",
        shipping_postal_code="94105",
        shipping_country="United States",
        billing_full_name="Marcus Vance",
        billing_address_line1="400 Market Street, Suite 1200",
        billing_city="San Francisco",
        billing_state="CA",
        billing_postal_code="94105",
        billing_country="United States",
        tracking_number="NVEXP-99014211",
        carrier="NexaCart Express",
        estimated_delivery=(now + timedelta(days=4)).date(),
        inventory_deducted=True,
        created_at=now - timedelta(days=1),
    )
    db.session.add_all([o1, o2, o3])
    db.session.flush()

    p_anc = prod_map["aether-anc-headphones"]
    p_flask = prod_map["titan-insulated-flask"]
    p_bag = prod_map["meridian-leather-backpack"]
    p_esp = prod_map["barista-espresso-station"]

    db.session.add_all([
        OrderItem(order_id=o1.id, product_id=p_anc.id, product_name=p_anc.name, product_sku=p_anc.sku, product_image=p_anc.primary_image, quantity=1, unit_price=Decimal("249.00"), total_price=Decimal("249.00")),
        OrderItem(order_id=o1.id, product_id=p_flask.id, product_name=p_flask.name, product_sku=p_flask.sku, product_image=p_flask.primary_image, quantity=1, unit_price=Decimal("39.00"), total_price=Decimal("39.00")),
        OrderItem(order_id=o2.id, product_id=p_bag.id, product_name=p_bag.name, product_sku=p_bag.sku, product_image=p_bag.primary_image, quantity=1, unit_price=Decimal("219.00"), total_price=Decimal("219.00")),
        OrderItem(order_id=o3.id, product_id=p_esp.id, product_name=p_esp.name, product_sku=p_esp.sku, product_image=p_esp.primary_image, quantity=1, unit_price=Decimal("479.00"), total_price=Decimal("479.00")),
    ])

    db.session.add_all([
        Payment(order_id=o1.id, user_id=demo_customer.id, transaction_id="TXN-20261209-A1B2C3", gateway="nexacart_sandbox", payment_method="card", card_brand="Visa", card_last4="4242", amount=o1.total_amount, currency="INR", status="succeeded", paid_at=o1.created_at),
        Payment(order_id=o2.id, user_id=demo_customer.id, transaction_id="TXN-20261203-D4E5F6", gateway="nexacart_sandbox", payment_method="card", card_brand="Mastercard", card_last4="8812", amount=o2.total_amount, currency="INR", status="succeeded", paid_at=o2.created_at),
        Payment(order_id=o3.id, user_id=vip_customer.id, transaction_id="TXN-20261210-G7H8J9", gateway="nexacart_sandbox", payment_method="upi", card_brand="UPI", amount=o3.total_amount, currency="INR", status="succeeded", paid_at=o3.created_at),
    ])

    db.session.add_all([
        OrderTrackingEvent(order_id=o1.id, status="pending", location="San Francisco Fulfillment Hub", description="Order confirmed and payment authorized.", created_at=now - timedelta(days=2)),
        OrderTrackingEvent(order_id=o1.id, status="processing", location="San Francisco Fulfillment Hub", description="Items picked, quality-checked, and packed.", created_at=now - timedelta(days=1, hours=12)),
        OrderTrackingEvent(order_id=o1.id, status="shipped", location="Oakland Regional Sort Facility", description="Dispatched via NexaCart Express. In transit to destination.", created_at=now - timedelta(hours=10)),
        OrderTrackingEvent(order_id=o2.id, status="pending", location="San Francisco Fulfillment Hub", description="Order confirmed.", created_at=now - timedelta(days=8)),
        OrderTrackingEvent(order_id=o2.id, status="shipped", location="San Francisco Local Courier", description="Out for delivery.", created_at=now - timedelta(days=5)),
        OrderTrackingEvent(order_id=o2.id, status="delivered", location="San Francisco, CA 94107", description="Delivered to front reception.", created_at=now - timedelta(days=4)),
        OrderTrackingEvent(order_id=o3.id, status="processing", location="San Francisco Fulfillment Hub", description="Order verified and queued for express dispatch.", created_at=now - timedelta(days=1)),
    ])

    # 9. Sample Contact Message & Notification
    db.session.add(ContactMessage(
        user_id=demo_customer.id,
        name="Sophia Carter",
        email="customer@nexacart.demo",
        phone="+1-555-014-8821",
        subject="Bulk corporate gifting inquiry",
        message="Hi team, do you offer custom engraving on 25 Titan Insulated Flasks for our studio retreat?",
        status="new",
    ))
    db.session.add(Notification(
        user_id=demo_customer.id,
        type="order_shipped",
        title="Your order NV-2026-10042 has shipped!",
        message="Track your shipment live with tracking number NVEXP-88492014.",
        channel="in_app",
    ))

    # 10. Manageable Website Content Blocks
    db.session.add_all([
        SiteContent(
            content_key="announcement_bar",
            title="Free Express Shipping over $100 • Use WELCOME10 for 10% Off",
            body="Complimentary carbon-neutral express delivery on all orders above $100. Apply WELCOME10 or SAVE20 at checkout.",
        ),
        SiteContent(
            content_key="hero_banner",
            title="Objects Engineered for Modern Living.",
            body="Discover studio-grade acoustics, architectural homeware, and precision everyday carry crafted to endure.",
        ),
        SiteContent(
            content_key="about_story",
            title="Design-Forward Commerce Without Compromise",
            body="Founded in San Francisco, NexaCart curates high-craft essentials across electronics, apparel, home living, and recovery wellness—tested by specialists and backed by a 30-day no-questions guarantee.",
        ),
    ])

    db.session.commit()
    print("Seeded NexaCart database successfully.")


def print_seed_summary() -> dict[str, int]:
    """Return and print current row counts for core commerce tables."""
    counts = {
        "users": User.query.count(),
        "admins": Admin.query.count(),
        "categories": Category.query.count(),
        "products": Product.query.count(),
        "product_images": ProductImage.query.count(),
        "coupons": Coupon.query.count(),
        "reviews": Review.query.count(),
        "orders": Order.query.count(),
        "site_contents": SiteContent.query.count(),
    }
    print("Database Summary:")
    for table, total in counts.items():
        print(f"  - {table}: {total}")
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed or verify the NexaCart database.")
    parser.add_argument("--reset", action="store_true", help="Drop and recreate all tables before seeding (dev only).")
    parser.add_argument("--verify", action="store_true", help="Print table row counts without modifying data.")
    args = parser.parse_args()

    app = create_app()
    with app.app_context():
        if args.verify:
            print_seed_summary()
        else:
            seed_database(force_reset=args.reset)
            print_seed_summary()
