from app.models import Product


def test_cart_add_update_coupon_remove(client, app):
    with app.app_context():
        p = Product.query.filter_by(slug="aether-anc-headphones").first()
        pid = p.id

    # Add to cart
    res = client.post("/api/cart/add", json={"product_id": pid, "quantity": 2})
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert data["summary"]["item_count"] == 2
    assert data["summary"]["subtotal"] == 498.00
    assert data["summary"]["shipping"] == 0.00  # Free shipping >= $100
    assert data["summary"]["tax"] == round(498.00 * 0.08, 2)

    # Apply SAVE20 coupon (20% off, capped at $60)
    c_res = client.post("/api/cart/coupon", json={"code": "SAVE20", "action": "apply"})
    assert c_res.status_code == 200
    c_data = c_res.get_json()
    assert c_data["summary"]["discount"] == 60.00
    expected_net = 498.00 - 60.00
    assert c_data["summary"]["tax"] == round(expected_net * 0.08, 2)

    # Update quantity to 1
    u_res = client.post("/api/cart/update", json={"product_id": pid, "quantity": 1})
    assert u_res.status_code == 200
    assert u_res.get_json()["summary"]["item_count"] == 1

    # Remove
    r_res = client.post("/api/cart/remove", json={"product_id": pid})
    assert r_res.status_code == 200
    assert r_res.get_json()["summary"]["item_count"] == 0


def test_wishlist_toggle_and_move_to_cart(client, app):
    with app.app_context():
        p = Product.query.filter_by(slug="titan-insulated-flask").first()
        pid = p.id

    res = client.post("/api/wishlist/toggle", json={"product_id": pid})
    assert res.status_code == 200
    assert res.get_json()["added"] is True
    assert res.get_json()["wishlist_count"] == 1

    move = client.post(f"/wishlist/move-to-cart/{pid}", follow_redirects=True)
    assert move.status_code == 200
    assert b"Moved Titan Copper-Lined Vacuum Flask" in move.data
