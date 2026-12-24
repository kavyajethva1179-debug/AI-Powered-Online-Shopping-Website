from app.models import Coupon, Product


def test_admin_auth_guard_and_dashboard(app, admin_client):
    anon_client = app.test_client()
    anon = anon_client.get("/admin/", follow_redirects=False)
    assert anon.status_code == 302
    assert "/admin/login" in anon.headers["Location"]

    dash = admin_client.get("/admin/")
    assert dash.status_code == 200
    assert b"Total Revenue" in dash.data
    assert b"Low Stock Alerts" in dash.data


def test_admin_product_crud_and_ai_categorize(admin_client, app):
    ai_res = admin_client.post(
        "/admin/api/categorize",
        json={"name": "Studio Wireless Earbuds", "description": "Noise cancelling bluetooth audio"},
    )
    assert ai_res.status_code == 200
    assert ai_res.get_json()["category_name"] == "Electronics & Audio"

    with app.app_context():
        cat_id = ai_res.get_json()["category_id"]

    create = admin_client.post(
        "/admin/products/new",
        data={
            "name": "Test Studio Speaker",
            "sku": "NV-TST-999",
            "category_id": cat_id,
            "brand": "NexaCart Sound",
            "short_description": "Compact reference monitor",
            "description": "Balanced desktop reference speaker.",
            "price": "199.00",
            "stock_quantity": "15",
            "low_stock_threshold": "5",
            "is_active": "on",
            "is_featured": "on",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200
    assert b"Test Studio Speaker" in create.data

    with app.app_context():
        p = Product.query.filter_by(sku="NV-TST-999").first()
        assert p is not None


def test_admin_coupon_and_csv_export(admin_client, app):
    res = admin_client.post(
        "/admin/coupons",
        data={
            "action": "create",
            "code": "AUTOTEST15",
            "discount_type": "percentage",
            "discount_value": "15",
            "min_order_amount": "50",
            "description": "Test promo",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    with app.app_context():
        assert Coupon.query.filter_by(code="AUTOTEST15").first() is not None

    csv_res = admin_client.get("/admin/reports/export.csv")
    assert csv_res.status_code == 200
    assert csv_res.mimetype == "text/csv"
    assert b"Order Number,Customer,Email" in csv_res.data


def test_admin_all_management_pages_render_and_mutate(admin_client, app):
    for path in [
        "/admin/products",
        "/admin/inventory",
        "/admin/categories",
        "/admin/orders",
        "/admin/payments",
        "/admin/customers",
        "/admin/coupons",
        "/admin/reviews",
        "/admin/messages",
        "/admin/content",
        "/admin/reports",
    ]:
        res = admin_client.get(path)
        assert res.status_code == 200, f"Admin page {path} failed"

    # Update inventory
    with app.app_context():
        p = Product.query.first()
        pid = p.id
    inv_res = admin_client.post(
        "/admin/inventory",
        data={"product_id": pid, "stock_quantity": 55, "low_stock_threshold": 12},
        follow_redirects=True,
    )
    assert inv_res.status_code == 200
    with app.app_context():
        from app.extensions import db
        assert db.session.get(Product, pid).stock_quantity == 55

    # Update website content
    cnt_res = admin_client.post(
        "/admin/content",
        data={
            "content_key": "announcement_bar",
            "title": "Summer Sale Live — Free Shipping Over $100",
            "body": "Updated announcement copy.",
        },
        follow_redirects=True,
    )
    assert cnt_res.status_code == 200
    assert b"Updated website content" in cnt_res.data


def test_admin_product_image_upload_gallery_and_stock_api(admin_client, app):
    import io
    from PIL import Image
    from app.extensions import db
    from app.models import ProductImage

    # 1. Stock photography API endpoint works without exposing secret API key values
    app.config["PEXELS_API_KEY"] = "secret_pexels_token_12345"
    stock_res = admin_client.get("/admin/api/stock-images?q=headphones&provider=local")
    assert stock_res.status_code == 200
    stock_data = stock_res.get_json()
    assert len(stock_data["results"]) >= 1
    assert "secret_pexels_token_12345" not in stock_res.get_data(as_text=True)

    # 2. Upload multi-image WebP files to an existing product
    with app.app_context():
        prod = Product.query.first()
        pid = prod.id
        orig_count = len(prod.images)

    img_buf1 = io.BytesIO()
    Image.new("RGB", (600, 600), "#1E293B").save(img_buf1, format="PNG")
    img_buf1.seek(0)
    img_buf2 = io.BytesIO()
    Image.new("RGB", (600, 600), "#D97706").save(img_buf2, format="JPEG")
    img_buf2.seek(0)

    up_res = admin_client.post(
        f"/admin/products/{pid}/edit",
        data={
            "name": prod.name,
            "sku": prod.sku,
            "category_id": prod.category_id,
            "price": str(prod.price),
            "stock_quantity": str(prod.stock_quantity),
            "description": prod.description,
            "image_url": prod.primary_image,
            "additional_image_urls": "/static/img/products/aether-anc-headphones.webp",
            "image_files": [
                (img_buf1, "angle1.png"),
                (img_buf2, "angle2.jpg"),
            ],
            "is_active": "on",
        },
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert up_res.status_code == 200

    uploaded_ids = []
    with app.app_context():
        p_after = db.session.get(Product, pid)
        assert len(p_after.images) >= orig_count + 2
        webp_uploads = [im for im in p_after.images if im.image_url.startswith("/static/img/uploads/") and im.image_url.endswith(".webp")]
        assert len(webp_uploads) >= 2
        uploaded_ids = [im.id for im in webp_uploads]

    # 3. Promote an uploaded image to primary, then delete it and clean up file
    set_res = admin_client.post(f"/admin/products/{pid}/images/set-primary/{uploaded_ids[0]}", follow_redirects=True)
    assert set_res.status_code == 200
    with app.app_context():
        assert db.session.get(ProductImage, uploaded_ids[0]).is_primary is True

    for img_id in uploaded_ids:
        del_res = admin_client.post(f"/admin/products/{pid}/images/delete/{img_id}", follow_redirects=True)
        assert del_res.status_code == 200

