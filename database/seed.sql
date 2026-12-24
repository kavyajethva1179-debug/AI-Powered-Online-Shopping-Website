-- =============================================================================
-- NEXACART - Production MySQL 8.0 Seed Data
-- Demo Customer: customer@nexacart.demo / Customer@123
-- Demo Admin:    admin@nexacart.demo    / Admin@123
-- =============================================================================
USE nexacart_ecommerce;

INSERT INTO users (id, full_name, email, phone, password_hash, role, is_active, email_verified) VALUES
(1, 'Sophia Carter', 'customer@nexacart.demo', '+1-555-014-8821', 'pbkdf2:sha256:1000000$Hk4D6ubgGXSGsPHS$69535aa4f8b56acfcc79e6b2332f92b61d4ae156258bb49deca9739ba05e642b', 'customer', 1, 1),
(2, 'Marcus Vance', 'marcus@nexacart.demo', '+1-555-019-3342', 'pbkdf2:sha256:1000000$Hk4D6ubgGXSGsPHS$69535aa4f8b56acfcc79e6b2332f92b61d4ae156258bb49deca9739ba05e642b', 'vip', 1, 1),
(3, 'Elena Rostova', 'admin@nexacart.demo', '+1-555-010-0001', 'pbkdf2:sha256:1000000$Dc9Y9qGBEPgw6TZk$341d1a6107a02e3d4a76c8cdebe82f6293a6cec93c89d8d5b5da260ed86b0a6c', 'admin', 1, 1);

INSERT INTO admins (id, user_id, username, email, full_name, password_hash, role, is_active) VALUES
(1, 3, 'admin', 'admin@nexacart.demo', 'Elena Rostova', 'pbkdf2:sha256:1000000$Dc9Y9qGBEPgw6TZk$341d1a6107a02e3d4a76c8cdebe82f6293a6cec93c89d8d5b5da260ed86b0a6c', 'super_admin', 1);

INSERT INTO addresses (user_id, label, full_name, phone, address_line1, city, state, postal_code, country, is_default_shipping, is_default_billing) VALUES
(1, 'Home', 'Sophia Carter', '+1-555-014-8821', '742 Evergreen Terrace, Apt 4B', 'San Francisco', 'CA', '94107', 'United States', 1, 1);

INSERT INTO categories (id, name, slug, description, image_url, icon_name, is_featured, sort_order, is_active) VALUES
(1, 'Electronics & Audio', 'electronics', 'Flagship acoustic gear, wireless tech, and precision creator tools.', '/static/img/categories/electronics.png', 'bi-cpu', 1, 1, 1),
(2, 'Fashion & Carry', 'fashion', 'Architectural outerwear, full-grain leather goods, and engineered footwear.', '/static/img/categories/fashion.png', 'bi-bag', 1, 2, 1),
(3, 'Home & Living', 'home-living', 'Sculptural lighting, barista essentials, and ergonomic workspace seating.', '/static/img/categories/home-living.png', 'bi-house-heart', 1, 3, 1),
(4, 'Fitness & Wellness', 'fitness-wellness', 'Recovery tech, sustainable mats, and insulated hydration gear.', '/static/img/categories/fitness-wellness.png', 'bi-heart-pulse', 1, 4, 1),
(5, 'Everyday Accessories', 'accessories', 'Minimalist organizers, sleeves, and modular travel companions.', '/static/img/categories/accessories.png', 'bi-stars', 0, 5, 1);

INSERT INTO products (id, category_id, sku, name, slug, brand, short_description, description, price, discount_price, stock_quantity, low_stock_threshold, tags, is_featured, is_bestseller, is_new_arrival, is_active, rating_avg, review_count, sales_count) VALUES
(1, 1, 'NV-AUD-101', 'Aether Studio ANC Wireless Headphones', 'aether-anc-headphones', 'Aether Acoustics', '45dB adaptive noise cancellation, 50-hour battery, spatial audio.', 'Engineered with custom 40mm beryllium-coated drivers and dual-chip adaptive ANC.', 299.00, 249.00, 42, 10, 'headphones,wireless,anc,audio,bluetooth', 1, 1, 0, 1, 5.00, 2, 340),
(2, 1, 'NV-WRB-102', 'Lumina Titanium Smartwatch Pro', 'lumina-smartwatch-pro', 'Lumina Tech', 'Grade-5 titanium bezel, sapphire AMOLED, dual-band GPS & ECG.', 'Built for endurance and executive style with 14-day battery autonomy.', 389.00, 339.00, 28, 8, 'smartwatch,watch,fitness,titanium', 1, 1, 1, 1, 5.00, 1, 215),
(3, 1, 'NV-KBD-103', 'KeyCraft 75% Gasket Mechanical Keyboard', 'keycraft-mech-keyboard', 'KeyCraft', 'Hot-swappable tactile switches, CNC aluminum frame, tri-mode wireless.', 'Precision CNC-machined 6063 aluminum chassis with Poron dampening.', 179.00, 149.00, 35, 10, 'keyboard,mechanical,wireless,desk', 1, 0, 1, 1, 4.00, 1, 168),
(4, 1, 'NV-AUD-104', 'SonicPods Ultra Spatial Earbuds', 'sonic-pocket-earbuds', 'Aether Acoustics', 'Lossless Hi-Res codec, wireless charging case, IPX5 sweatproof.', 'Pocket-sized acoustic precision with hybrid active noise cancellation.', 159.00, NULL, 6, 10, 'earbuds,headphones,wireless,audio', 0, 1, 0, 1, 4.70, 0, 412),
(5, 1, 'NV-CAM-105', 'Nomad 4K HDR Studio Webcam', 'nomad-4k-webcam', 'Optix Labs', 'Sony STARVIS 2 sensor, AI auto-framing, dual studio mics.', 'True 4K60fps capture with magnetic privacy shutter and hardware HDR.', 199.00, 169.00, 19, 8, 'webcam,4k,creator,desk', 0, 0, 1, 1, 4.70, 0, 94),
(6, 2, 'NV-BAG-201', 'Meridian Full-Grain Leather Backpack', 'meridian-leather-backpack', 'Meridian Atelier', '16" padded laptop vault, weatherproof Italian leather.', 'Handcrafted from vegetable-tanned full-grain Italian leather.', 265.00, 219.00, 24, 8, 'backpack,bag,leather,travel', 1, 1, 0, 1, 5.00, 1, 275),
(7, 2, 'NV-APP-202', 'Solstice Merino Wool Overshirt', 'solstice-merino-overshirt', 'Nordic Loom', 'Breathable 310gsm Australian Merino, tailored architectural drape.', 'Temperature-regulating merino wool woven into a structured overshirt.', 185.00, NULL, 31, 10, 'overshirt,jacket,merino,apparel', 0, 0, 1, 1, 4.70, 0, 110),
(8, 2, 'NV-FTW-203', 'Aeroknit Carbon Everyday Sneakers', 'aero-runner-sneakers', 'Veloce', 'Dual-density Pebax midsole, breathable 3D knit upper.', 'Engineered for 12-hour city comfort with Vibram outsole.', 160.00, 135.00, 7, 10, 'sneakers,shoes,running,footwear', 0, 1, 0, 1, 4.70, 0, 298),
(9, 5, 'NV-EYE-204', 'Atelier Japanese Acetate Sunglasses', 'atelier-polarized-shades', 'Meridian Atelier', 'CR-39 polarized UV400 lenses, Takiron cellulose acetate.', 'Hand-polished Japanese acetate frames with five-barrel titanium hinges.', 145.00, 119.00, 40, 10, 'sunglasses,eyewear,accessories,polarized', 0, 0, 1, 1, 4.70, 0, 132),
(10, 3, 'NV-KIT-301', 'Barista Precision PID Espresso Machine', 'barista-espresso-station', 'CremaWorks', '15-bar Italian pump, PID thermal control, 58mm portafilter.', 'Pull cafe-caliber espresso at home with dual-PID temperature stability.', 549.00, 479.00, 14, 6, 'espresso,coffee,kitchen,home', 1, 1, 0, 1, 5.00, 1, 189),
(11, 3, 'NV-LGT-302', 'Halo Architectural LED Desk Lamp', 'halo-architectural-lamp', 'Studio Lumos', 'CRI 97+ glare-free optics, stepless dimming & warm-to-cool shift.', 'Balanced cantilever aluminum arm with touch-capacitive dimming.', 139.00, 115.00, 45, 10, 'lamp,lighting,desk,office', 1, 0, 1, 1, 4.70, 0, 156),
(12, 3, 'NV-OFC-303', 'CloudRest Adaptive Mesh Task Chair', 'cloudrest-ergo-chair', 'Forma Ergonomics', 'Dynamic 4D lumbar support, breathable elastomeric mesh.', 'Designed with orthopedic specialists for 8+ hour posture alignment.', 495.00, 429.00, 9, 10, 'chair,ergonomic,office,desk', 0, 1, 0, 1, 4.70, 0, 204),
(13, 3, 'NV-HOM-304', 'Kuro Matte Ceramic Aroma Diffuser', 'kuro-ceramic-diffuser', 'Sora Living', 'Ultrasonic whisper-quiet mist, handcrafted stoneware vessel.', 'Sculptural stoneware centerpiece for rooms up to 400 sq ft.', 89.00, NULL, 52, 10, 'diffuser,ceramic,home,wellness', 0, 0, 1, 1, 4.70, 0, 122),
(14, 4, 'NV-REC-401', 'Pulse Pro Percussive Massager', 'pulse-recovery-gun', 'Kinetix', '60 lbs stall force, 5-speed brushless motor, 5 heads.', 'Deep-tissue myofascial recovery engineered in an aluminum shell.', 219.00, 179.00, 27, 8, 'massage,recovery,fitness,wellness', 1, 1, 0, 1, 4.70, 0, 265),
(15, 4, 'NV-YOG-402', 'ZenFlow Natural Cork & Tree Rubber Mat', 'zenflow-cork-yoga-mat', 'Sora Living', '5mm studio cushioning, antimicrobial Portuguese cork surface.', '100% PVC-free mat pairing sustainable Portuguese cork with tree rubber.', 95.00, 79.00, 38, 10, 'yoga,mat,fitness,cork', 0, 0, 1, 1, 4.70, 0, 147),
(16, 5, 'NV-HYD-403', 'Titan Copper-Lined Vacuum Flask (1L)', 'titan-insulated-flask', 'Kinetix', '36h cold / 18h hot, leakproof titanium-coated chug cap.', 'Triple-wall copper-lined 18/8 stainless steel flask.', 48.00, 39.00, 64, 15, 'bottle,flask,hydration,travel', 0, 1, 0, 1, 4.70, 0, 518);

INSERT INTO product_images (product_id, image_url, alt_text, is_primary, sort_order) VALUES
(1, '/static/img/products/aether-anc-headphones.png', 'Aether Studio ANC Wireless Headphones', 1, 0),
(2, '/static/img/products/lumina-smartwatch-pro.png', 'Lumina Titanium Smartwatch Pro', 1, 0),
(3, '/static/img/products/keycraft-mech-keyboard.png', 'KeyCraft 75% Gasket Mechanical Keyboard', 1, 0),
(4, '/static/img/products/sonic-pocket-earbuds.png', 'SonicPods Ultra Spatial Earbuds', 1, 0),
(5, '/static/img/products/nomad-4k-webcam.png', 'Nomad 4K HDR Studio Webcam', 1, 0),
(6, '/static/img/products/meridian-leather-backpack.png', 'Meridian Full-Grain Leather Backpack', 1, 0),
(7, '/static/img/products/solstice-merino-overshirt.png', 'Solstice Merino Wool Overshirt', 1, 0),
(8, '/static/img/products/aero-runner-sneakers.png', 'Aeroknit Carbon Everyday Sneakers', 1, 0),
(9, '/static/img/products/atelier-polarized-shades.png', 'Atelier Japanese Acetate Sunglasses', 1, 0),
(10, '/static/img/products/barista-espresso-station.png', 'Barista Precision PID Espresso Machine', 1, 0),
(11, '/static/img/products/halo-architectural-lamp.png', 'Halo Architectural LED Desk Lamp', 1, 0),
(12, '/static/img/products/cloudrest-ergo-chair.png', 'CloudRest Adaptive Mesh Task Chair', 1, 0),
(13, '/static/img/products/kuro-ceramic-diffuser.png', 'Kuro Matte Ceramic Aroma Diffuser', 1, 0),
(14, '/static/img/products/pulse-recovery-gun.png', 'Pulse Pro Percussive Massager', 1, 0),
(15, '/static/img/products/zenflow-cork-yoga-mat.png', 'ZenFlow Natural Cork & Tree Rubber Mat', 1, 0),
(16, '/static/img/products/titan-insulated-flask.png', 'Titan Copper-Lined Vacuum Flask (1L)', 1, 0);

INSERT INTO coupons (code, description, discount_type, discount_value, min_order_amount, max_discount_amount, usage_limit, used_count, is_active) VALUES
('WELCOME10', '10% off your entire order.', 'percentage', 10.00, 25.00, 50.00, 500, 18, 1),
('SAVE20', '20% off orders over $150 (up to $60 discount).', 'percentage', 20.00, 150.00, 60.00, 250, 9, 1),
('FLAT25', 'Flat $25 instant credit on orders $120+.', 'fixed', 25.00, 120.00, 25.00, 100, 4, 1);

INSERT INTO site_contents (content_key, title, body) VALUES
('announcement_bar', 'Free Express Shipping over $100 • Use WELCOME10 for 10% Off', 'Complimentary carbon-neutral express delivery on all orders above $100.'),
('hero_banner', 'Objects Engineered for Modern Living.', 'Discover studio-grade acoustics, architectural homeware, and precision everyday carry crafted to endure.'),
('about_story', 'Design-Forward Commerce Without Compromise', 'Founded in San Francisco, NexaCart curates high-craft essentials across electronics, apparel, home living, and recovery wellness.');
