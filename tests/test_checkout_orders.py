from app.extensions import db
from app.models import Order, Product


def test_checkout_sandbox_payment_failure_and_success_and_tracking(auth_client, app):
    with app.app_context():
        p = Product.query.filter_by(slug="keycraft-mech-keyboard").first()
        pid = p.id
        initial_stock = p.stock_quantity

    auth_client.post("/api/cart/add", json={"product_id": pid, "quantity": 1})

    # Submit checkout
    res_co = auth_client.post(
        "/checkout",
        data={
            "shipping_full_name": "Sophia Carter",
            "shipping_email": "customer@nexacart.demo",
            "shipping_phone": "+1-555-014-8821",
            "shipping_address_line1": "742 Evergreen Terrace",
            "shipping_city": "San Francisco",
            "shipping_state": "CA",
            "shipping_postal_code": "94107",
            "shipping_country": "United States",
            "same_as_shipping": "on",
            "payment_method": "card",
        },
        follow_redirects=False,
    )
    assert res_co.status_code == 302
    gateway_url = res_co.headers["Location"]
    order_number = gateway_url.rsplit("/", 1)[-1]

    # Test Payment Failure flow (card ending in 0002)
    fail_res = auth_client.post(
        gateway_url,
        data={
            "gateway_method": "card",
            "card_number": "4242 4242 4242 0002",
            "card_exp": "12/28",
            "card_cvc": "123",
            "simulate_outcome": "success",
        },
        follow_redirects=True,
    )
    assert fail_res.status_code == 200
    assert b"Payment Not Authorized" in fail_res.data

    # Retry with valid sandbox card
    ok_res = auth_client.post(
        gateway_url,
        data={
            "gateway_method": "card",
            "card_number": "4242 4242 4242 4242",
            "card_exp": "12/28",
            "card_cvc": "842",
            "simulate_outcome": "success",
        },
        follow_redirects=True,
    )
    assert ok_res.status_code == 200
    assert b"Order Confirmed!" in ok_res.data

    # Verify stock deducted & order tracking works
    with app.app_context():
        p_after = db.session.get(Product, pid)
        assert p_after.stock_quantity == initial_stock - 1
        ord_obj = Order.query.filter_by(order_number=order_number).first()
        assert ord_obj.payment_status == "paid"
        assert ord_obj.status == "processing"

    trk = auth_client.get(f"/track-order?code={order_number}")
    assert trk.status_code == 200
    assert order_number.encode() in trk.data

    # Cancel order and verify stock restored
    cancel = auth_client.post(
        f"/orders/{order_number}/cancel",
        data={"reason": "Ordered wrong color"},
        follow_redirects=True,
    )
    assert cancel.status_code == 200
    assert b"has been cancelled" in cancel.data
    with app.app_context():
        p_restored = db.session.get(Product, pid)
        assert p_restored.stock_quantity == initial_stock
