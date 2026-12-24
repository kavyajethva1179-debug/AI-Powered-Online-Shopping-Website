def test_public_pages_render(client):
    for path in ["/", "/shop", "/about", "/contact", "/faq", "/privacy-policy", "/terms-and-conditions", "/return-refund-policy", "/sitemap.xml", "/robots.txt"]:
        res = client.get(path)
        assert res.status_code == 200, f"Failed on {path}"


def test_category_and_product_detail_pages(client):
    res = client.get("/category/electronics")
    assert res.status_code == 200
    assert b"Aether Studio ANC Wireless Headphones" in res.data

    res_pd = client.get("/product/aether-anc-headphones")
    assert res_pd.status_code == 200
    assert b"Frequently Bought Together" in res_pd.data
    assert b"Customer Reviews" in res_pd.data


def test_search_suggestions_and_ai_assistant(client):
    res = client.get("/api/search-suggestions?q=headphones")
    assert res.status_code == 200
    data = res.get_json()
    assert len(data["suggestions"]) >= 1
    assert any("Headphones" in item["name"] for item in data["suggestions"])

    ai_res = client.post("/api/ai/assistant", json={"message": "wireless headphones under $260"})
    assert ai_res.status_code == 200
    ai_data = ai_res.get_json()
    assert "reply" in ai_data
    assert len(ai_data["products"]) >= 1


def test_shop_price_filtering_and_sorting(client):
    res = client.get("/shop?max_price=150&sort=price_asc")
    assert res.status_code == 200
    assert b"Titan Copper-Lined Vacuum Flask" in res.data


def test_contact_form_and_customer_review_submission(auth_client, app):
    c_res = auth_client.post(
        "/contact",
        data={
            "name": "Sophia Carter",
            "email": "customer@nexacart.demo",
            "phone": "+1-555-014-8821",
            "subject": "Product warranty question",
            "message": "Does the Lumina Smartwatch Pro include a 2-year international warranty?",
        },
        follow_redirects=True,
    )
    assert c_res.status_code == 200
    assert b"Your message has been sent" in c_res.data

    with app.app_context():
        from app.models import Product
        p = Product.query.filter_by(slug="lumina-smartwatch-pro").first()
        pid = p.id

    r_res = auth_client.post(
        f"/api/products/{pid}/reviews",
        data={
            "rating": 5,
            "title": "Outstanding sapphire display",
            "comment": "Two weeks of daily wear and battery is still at 40%.",
        },
        follow_redirects=True,
    )
    assert r_res.status_code == 200
    assert b"Outstanding sapphire display" in r_res.data

    # Check profile & my orders pages
    assert auth_client.get("/profile").status_code == 200
    assert auth_client.get("/orders").status_code == 200
