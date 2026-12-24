import hashlib
import hmac
import json
from unittest.mock import patch

from app.extensions import db
from app.models import Admin, Notification, Order, Payment, Product, WebhookEvent


TEST_KEY_ID = "rzp_test_nexacart_demo"
TEST_KEY_SECRET = "rzp_test_secret_nexacart_987654"
TEST_WEBHOOK_SECRET = "whsec_nexacart_test_456789"


def _rzp_sig(order_id: str, payment_id: str, secret: str = TEST_KEY_SECRET) -> str:
    return hmac.new(
        secret.encode("utf-8"),
        f"{order_id}|{payment_id}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def _wh_sig(raw_body: bytes, secret: str = TEST_WEBHOOK_SECRET) -> str:
    return hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()


def _configure_razorpay(app):
    app.config["RAZORPAY_KEY_ID"] = TEST_KEY_ID
    app.config["RAZORPAY_KEY_SECRET"] = TEST_KEY_SECRET
    app.config["RAZORPAY_WEBHOOK_SECRET"] = TEST_WEBHOOK_SECRET
    app.config["PAYMENT_MODE"] = "test"


def _place_online_order_and_open_gateway(auth_client, app, rzp_order_id: str, method="razorpay"):
    with app.app_context():
        prod = Product.query.filter_by(slug="keycraft-mech-keyboard").first()
        pid = prod.id
        init_stock = prod.stock_quantity

    auth_client.post("/api/cart/add", json={"product_id": pid, "quantity": 1})
    res = auth_client.post(
        "/checkout",
        data={
            "shipping_full_name": "Sophia Carter",
            "shipping_email": "customer@nexacart.demo",
            "shipping_phone": "9876543210",
            "shipping_address_line1": "221B Residency Road",
            "shipping_city": "Bengaluru",
            "shipping_state": "KA",
            "shipping_postal_code": "560001",
            "shipping_country": "India",
            "same_as_shipping": "on",
            "payment_method": method,
        },
        follow_redirects=False,
    )
    assert res.status_code == 302
    gateway_url = res.headers["Location"]
    order_number = gateway_url.rsplit("/", 1)[-1]

    with app.app_context():
        order = Order.query.filter_by(order_number=order_number).first()
        expected_paise = int(round(float(order.total_amount) * 100))

    with patch(
        "app.blueprints.checkout.create_razorpay_order",
        return_value={"id": rzp_order_id, "amount": expected_paise, "currency": "INR", "status": "created"},
    ):
        gw_page = auth_client.get(gateway_url)
        assert gw_page.status_code == 200
        assert rzp_order_id.encode() in gw_page.data

    return order_number, pid, init_stock, expected_paise


def test_01_and_11_12_successful_razorpay_card_payment_confirmation_and_stock(auth_client, app):
    _configure_razorpay(app)
    order_number, pid, init_stock, expected_paise = _place_online_order_and_open_gateway(
        auth_client, app, "order_RzpCard001", method="card"
    )

    sig = _rzp_sig("order_RzpCard001", "pay_RzpCard001")
    with patch(
        "app.blueprints.checkout.fetch_razorpay_payment",
        return_value={
            "id": "pay_RzpCard001",
            "order_id": "order_RzpCard001",
            "status": "captured",
            "method": "card",
            "amount": expected_paise,
            "currency": "INR",
            "card": {"network": "Visa", "last4": "4242"},
        },
    ):
        v_res = auth_client.post(
            "/checkout/razorpay/verify",
            json={
                "order_number": order_number,
                "razorpay_order_id": "order_RzpCard001",
                "razorpay_payment_id": "pay_RzpCard001",
                "razorpay_signature": sig,
            },
        )
    assert v_res.status_code == 200
    v_data = v_res.get_json()
    assert v_data["success"] is True

    # Scenario 11: Order Confirmation page
    succ = auth_client.get(v_data["redirect_url"])
    assert succ.status_code == 200
    assert b"Order Confirmed!" in succ.data
    assert b"pay_RzpCard001" in succ.data

    # Scenario 12: Inventory deducted once + order confirmation notification
    with app.app_context():
        prod = db.session.get(Product, pid)
        assert prod.stock_quantity == init_stock - 1
        ord_obj = Order.query.filter_by(order_number=order_number).first()
        assert ord_obj.payment_status == "paid"
        assert ord_obj.status == "processing"
        assert ord_obj.inventory_deducted is True
        pay = Payment.query.filter_by(order_id=ord_obj.id, gateway_payment_id="pay_RzpCard001").first()
        assert pay is not None
        assert pay.status == "captured"
        assert pay.card_brand == "Visa"
        assert pay.card_last4 == "4242"
        assert Notification.query.filter_by(user_id=ord_obj.user_id, type="order_confirmation").count() >= 1


def test_02_successful_razorpay_upi_payment(auth_client, app):
    _configure_razorpay(app)
    order_number, pid, init_stock, expected_paise = _place_online_order_and_open_gateway(
        auth_client, app, "order_RzpUpi001", method="upi"
    )

    sig = _rzp_sig("order_RzpUpi001", "pay_RzpUpi001")
    with patch(
        "app.blueprints.checkout.fetch_razorpay_payment",
        return_value={
            "id": "pay_RzpUpi001",
            "order_id": "order_RzpUpi001",
            "status": "captured",
            "method": "upi",
            "amount": expected_paise,
            "currency": "INR",
            "vpa": "buyer@okicici",
        },
    ):
        res = auth_client.post(
            "/checkout/razorpay/verify",
            json={
                "order_number": order_number,
                "razorpay_order_id": "order_RzpUpi001",
                "razorpay_payment_id": "pay_RzpUpi001",
                "razorpay_signature": sig,
            },
        )
    assert res.status_code == 200
    assert res.get_json()["success"] is True
    with app.app_context():
        pay = Payment.query.filter_by(gateway_payment_id="pay_RzpUpi001").first()
        assert pay is not None
        assert pay.payment_method == "upi"
        assert pay.status == "captured"
        assert db.session.get(Product, pid).stock_quantity == init_stock - 1


def test_03_failed_payment_does_not_confirm_or_deduct_stock(auth_client, app):
    _configure_razorpay(app)
    order_number, pid, init_stock, expected_paise = _place_online_order_and_open_gateway(
        auth_client, app, "order_RzpFail001"
    )

    sig = _rzp_sig("order_RzpFail001", "pay_RzpFail001")
    with patch(
        "app.blueprints.checkout.fetch_razorpay_payment",
        return_value={
            "id": "pay_RzpFail001",
            "order_id": "order_RzpFail001",
            "status": "failed",
            "method": "card",
            "amount": expected_paise,
            "currency": "INR",
            "error_description": "Bank declined transaction",
        },
    ):
        res = auth_client.post(
            "/checkout/razorpay/verify",
            json={
                "order_number": order_number,
                "razorpay_order_id": "order_RzpFail001",
                "razorpay_payment_id": "pay_RzpFail001",
                "razorpay_signature": sig,
            },
        )
    assert res.status_code == 400
    with app.app_context():
        ord_obj = Order.query.filter_by(order_number=order_number).first()
        assert ord_obj.payment_status == "failed"
        assert ord_obj.status == "pending"
        assert ord_obj.inventory_deducted is False
        assert db.session.get(Product, pid).stock_quantity == init_stock


def test_04_customer_cancels_payment(auth_client, app):
    _configure_razorpay(app)
    order_number, pid, init_stock, _ = _place_online_order_and_open_gateway(
        auth_client, app, "order_RzpCancel01"
    )

    res = auth_client.post(f"/checkout/razorpay/cancel/{order_number}", follow_redirects=True)
    assert res.status_code == 200
    assert b"Payment Not Authorized" in res.data
    with app.app_context():
        ord_obj = Order.query.filter_by(order_number=order_number).first()
        assert ord_obj.payment_status == "cancelled"
        assert ord_obj.inventory_deducted is False
        assert db.session.get(Product, pid).stock_quantity == init_stock


def test_05_network_interruption_then_webhook_recovery(auth_client, client, app):
    from app.utils.payment_service import RazorpayGatewayError

    _configure_razorpay(app)
    order_number, pid, init_stock, expected_paise = _place_online_order_and_open_gateway(
        auth_client, app, "order_RzpNet01"
    )

    sig = _rzp_sig("order_RzpNet01", "pay_RzpNet01")
    # Simulate network timeout calling Razorpay API during browser verification
    with patch("app.blueprints.checkout.fetch_razorpay_payment", side_effect=RazorpayGatewayError("Connection timed out")):
        res = auth_client.post(
            "/checkout/razorpay/verify",
            json={
                "order_number": order_number,
                "razorpay_order_id": "order_RzpNet01",
                "razorpay_payment_id": "pay_RzpNet01",
                "razorpay_signature": sig,
            },
        )
    assert res.status_code == 502
    with app.app_context():
        assert Order.query.filter_by(order_number=order_number).first().payment_status == "pending"

    # Delayed Razorpay webhook arrives asynchronously and reconciles payment safely
    wh_payload = json.dumps({
        "event": "payment.captured",
        "payload": {
            "payment": {
                "entity": {
                    "id": "pay_RzpNet01",
                    "order_id": "order_RzpNet01",
                    "amount": expected_paise,
                    "currency": "INR",
                    "method": "upi",
                    "status": "captured",
                }
            }
        },
    }).encode("utf-8")
    wh_res = client.post(
        "/api/razorpay/webhook",
        data=wh_payload,
        content_type="application/json",
        headers={"X-Razorpay-Signature": _wh_sig(wh_payload), "X-Razorpay-Event-Id": "evt_net_rec_01"},
    )
    assert wh_res.status_code == 200
    assert wh_res.get_json()["status"] == "processed"
    with app.app_context():
        ord_obj = Order.query.filter_by(order_number=order_number).first()
        assert ord_obj.payment_status == "paid"
        assert ord_obj.status == "processing"
        assert db.session.get(Product, pid).stock_quantity == init_stock - 1


def test_06_and_07_duplicate_callback_and_duplicate_webhook_idempotency(auth_client, client, app):
    _configure_razorpay(app)
    order_number, pid, init_stock, expected_paise = _place_online_order_and_open_gateway(
        auth_client, app, "order_RzpDup01"
    )

    sig = _rzp_sig("order_RzpDup01", "pay_RzpDup01")
    payload = {
        "order_number": order_number,
        "razorpay_order_id": "order_RzpDup01",
        "razorpay_payment_id": "pay_RzpDup01",
        "razorpay_signature": sig,
    }
    mock_pay = {
        "id": "pay_RzpDup01",
        "order_id": "order_RzpDup01",
        "status": "captured",
        "method": "upi",
        "amount": expected_paise,
        "currency": "INR",
    }

    with patch("app.blueprints.checkout.fetch_razorpay_payment", return_value=mock_pay):
        r1 = auth_client.post("/checkout/razorpay/verify", json=payload)
        r2 = auth_client.post("/checkout/razorpay/verify", json=payload)

    assert r1.status_code == 200
    assert r2.status_code == 200
    assert r2.get_json()["success"] is True

    # Also send order.paid webhook twice -> inventory must still only drop once
    wh_raw = json.dumps({
        "event": "order.paid",
        "payload": {
            "payment": {"entity": mock_pay},
            "order": {"entity": {"id": "order_RzpDup01", "amount": expected_paise}},
        },
    }).encode("utf-8")
    headers = {"X-Razorpay-Signature": _wh_sig(wh_raw), "X-Razorpay-Event-Id": "evt_dup_test_01"}
    w1 = client.post("/api/razorpay-webhook.php", data=wh_raw, content_type="application/json", headers=headers)
    w2 = client.post("/api/razorpay-webhook.php", data=wh_raw, content_type="application/json", headers=headers)
    assert w1.status_code == 200
    assert w2.status_code == 200
    assert w2.get_json()["status"] == "duplicate_ignored"

    with app.app_context():
        assert db.session.get(Product, pid).stock_quantity == init_stock - 1
        assert WebhookEvent.query.filter_by(event_id="evt_dup_test_01").count() == 1


def test_08_invalid_signature_rejected_callback_and_webhook(auth_client, client, app):
    _configure_razorpay(app)
    order_number, _, _, _ = _place_online_order_and_open_gateway(
        auth_client, app, "order_RzpBadSig"
    )

    res = auth_client.post(
        "/checkout/razorpay/verify",
        json={
            "order_number": order_number,
            "razorpay_order_id": "order_RzpBadSig",
            "razorpay_payment_id": "pay_RzpBadSig",
            "razorpay_signature": "deadbeef_forged_signature",
        },
    )
    assert res.status_code == 400
    assert "Invalid" in res.get_json()["error"]

    wh_raw = json.dumps({"event": "payment.captured", "payload": {}}).encode("utf-8")
    wh_res = client.post(
        "/api/razorpay/webhook",
        data=wh_raw,
        content_type="application/json",
        headers={"X-Razorpay-Signature": "forged_webhook_sig", "X-Razorpay-Event-Id": "evt_bad_sig"},
    )
    assert wh_res.status_code == 401
    with app.app_context():
        ev = WebhookEvent.query.filter_by(event_id="evt_bad_sig").first()
        assert ev is not None
        assert ev.signature_valid is False


def test_09_incorrect_payment_amount_rejected(auth_client, app):
    _configure_razorpay(app)
    order_number, pid, init_stock, _ = _place_online_order_and_open_gateway(
        auth_client, app, "order_RzpAmtBad"
    )

    sig = _rzp_sig("order_RzpAmtBad", "pay_RzpAmtBad")
    with patch(
        "app.blueprints.checkout.fetch_razorpay_payment",
        return_value={
            "id": "pay_RzpAmtBad",
            "order_id": "order_RzpAmtBad",
            "status": "captured",
            "method": "card",
            "amount": 100,  # Manipulated INR 1.00 instead of real order total
            "currency": "INR",
        },
    ):
        res = auth_client.post(
            "/checkout/razorpay/verify",
            json={
                "order_number": order_number,
                "razorpay_order_id": "order_RzpAmtBad",
                "razorpay_payment_id": "pay_RzpAmtBad",
                "razorpay_signature": sig,
            },
        )
    assert res.status_code == 400
    assert "mismatch" in res.get_json()["error"].lower()
    with app.app_context():
        assert Order.query.filter_by(order_number=order_number).first().payment_status != "paid"
        assert db.session.get(Product, pid).stock_quantity == init_stock


def test_10_payment_retry_after_cancellation(auth_client, app):
    _configure_razorpay(app)
    order_number, _, _, expected_paise = _place_online_order_and_open_gateway(
        auth_client, app, "order_RzpRetry01"
    )

    # First attempt cancelled
    auth_client.post(f"/checkout/razorpay/cancel/{order_number}")

    # Re-open payment page for retry
    with patch(
        "app.blueprints.checkout.create_razorpay_order",
        return_value={"id": "order_RzpRetry01", "amount": expected_paise, "currency": "INR", "status": "created"},
    ):
        retry_page = auth_client.get(f"/checkout/payment/{order_number}")
        assert retry_page.status_code == 200
        assert b"order_RzpRetry01" in retry_page.data

    sig = _rzp_sig("order_RzpRetry01", "pay_RzpRetryOK")
    with patch(
        "app.blueprints.checkout.fetch_razorpay_payment",
        return_value={
            "id": "pay_RzpRetryOK",
            "order_id": "order_RzpRetry01",
            "status": "captured",
            "method": "netbanking",
            "amount": expected_paise,
            "currency": "INR",
        },
    ):
        res = auth_client.post(
            "/checkout/razorpay/verify",
            json={
                "order_number": order_number,
                "razorpay_order_id": "order_RzpRetry01",
                "razorpay_payment_id": "pay_RzpRetryOK",
                "razorpay_signature": sig,
            },
        )
    assert res.status_code == 200
    assert res.get_json()["success"] is True


def test_13_refund_processing_rbac_no_auto_refund_and_idempotency(auth_client, admin_client, app):
    _configure_razorpay(app)
    order_number, _, _, expected_paise = _place_online_order_and_open_gateway(
        auth_client, app, "order_RzpRfnd01"
    )

    sig = _rzp_sig("order_RzpRfnd01", "pay_RzpRfnd01")
    with patch(
        "app.blueprints.checkout.fetch_razorpay_payment",
        return_value={
            "id": "pay_RzpRfnd01",
            "order_id": "order_RzpRfnd01",
            "status": "captured",
            "method": "upi",
            "amount": expected_paise,
            "currency": "INR",
        },
    ):
        auth_client.post(
            "/checkout/razorpay/verify",
            json={
                "order_number": order_number,
                "razorpay_order_id": "order_RzpRfnd01",
                "razorpay_payment_id": "pay_RzpRfnd01",
                "razorpay_signature": sig,
            },
        )

    # Mark delivered, then customer submits return request -> MUST NOT auto-refund
    with app.app_context():
        ord_obj = Order.query.filter_by(order_number=order_number).first()
        ord_obj.status = "delivered"
        db.session.commit()
        pay_id = Payment.query.filter_by(order_id=ord_obj.id, gateway_payment_id="pay_RzpRfnd01").first().id

    ret_res = auth_client.post(
        f"/orders/{order_number}/return",
        data={"reason": "Size did not fit"},
        follow_redirects=True,
    )
    assert ret_res.status_code == 200
    with app.app_context():
        pay_check = db.session.get(Payment, pay_id)
        assert pay_check.status == "captured"
        assert pay_check.refund_id is None
        assert Order.query.filter_by(order_number=order_number).first().refund_status == "pending"

        analyst = Admin(username="analyst", email="analyst@nexacart.demo", full_name="Data Analyst", role="analyst")
        analyst.set_password("Analyst@123")
        db.session.add(analyst)
        db.session.commit()

    # Analyst cannot issue refund
    analyst_c = app.test_client()
    analyst_c.post("/admin/login", data={"identifier": "analyst@nexacart.demo", "password": "Analyst@123"})
    deny = analyst_c.post("/admin/payments", data={"payment_id": pay_id, "action": "refund"})
    assert deny.status_code == 403

    # Super Admin issues real Razorpay refund once
    with patch(
        "app.blueprints.admin.create_razorpay_refund",
        return_value={"id": "rfnd_RzpOK99", "status": "processed"},
    ) as mock_rfnd:
        ok_rfnd = admin_client.post(
            "/admin/payments",
            data={"payment_id": pay_id, "action": "refund"},
            follow_redirects=True,
        )
        assert ok_rfnd.status_code == 200
        assert b"rfnd_RzpOK99" in ok_rfnd.data
        assert mock_rfnd.call_count == 1

        # Second refund attempt blocked safely
        dup_rfnd = admin_client.post(
            "/admin/payments",
            data={"payment_id": pay_id, "action": "refund"},
            follow_redirects=True,
        )
        assert dup_rfnd.status_code == 200
        assert b"Refund already processed" in dup_rfnd.data
        assert mock_rfnd.call_count == 1


def test_14_cod_checkout_and_admin_collection(auth_client, admin_client, app):
    with app.app_context():
        prod = Product.query.filter_by(slug="keycraft-mech-keyboard").first()
        pid = prod.id
        init_stock = prod.stock_quantity

    auth_client.post("/api/cart/add", json={"product_id": pid, "quantity": 1})
    res = auth_client.post(
        "/checkout",
        data={
            "shipping_full_name": "Sophia Carter",
            "shipping_email": "customer@nexacart.demo",
            "shipping_phone": "9876543210",
            "shipping_address_line1": "221B Residency Road",
            "shipping_city": "Bengaluru",
            "shipping_state": "KA",
            "shipping_postal_code": "560001",
            "shipping_country": "India",
            "same_as_shipping": "on",
            "payment_method": "cod",
        },
        follow_redirects=False,
    )
    assert res.status_code == 302
    order_number = res.headers["Location"].rsplit("/", 1)[-1]

    with app.app_context():
        ord_obj = Order.query.filter_by(order_number=order_number).first()
        assert ord_obj.payment_method == "cod"
        assert ord_obj.payment_status == "pending"
        assert ord_obj.status == "processing"
        assert ord_obj.inventory_deducted is True
        assert db.session.get(Product, pid).stock_quantity == init_stock - 1
        pay_id = Payment.query.filter_by(order_id=ord_obj.id).first().id

    mark = admin_client.post(
        "/admin/payments",
        data={"payment_id": pay_id, "action": "mark_cod_paid"},
        follow_redirects=True,
    )
    assert mark.status_code == 200
    with app.app_context():
        assert db.session.get(Payment, pay_id).status == "paid"


def test_15_customer_payment_history_and_admin_search_csv_pdf_export(auth_client, admin_client):
    hist = auth_client.get("/payments")
    assert hist.status_code == 200
    assert b"Payment History" in hist.data

    search = admin_client.get("/admin/payments?status=paid")
    assert search.status_code == 200

    csv_res = admin_client.get("/admin/payments/export.csv")
    assert csv_res.status_code == 200
    assert b"Gateway Payment ID" in csv_res.data

    pdf_res = admin_client.get("/admin/payments/export.pdf")
    assert pdf_res.status_code == 200
    assert pdf_res.data.startswith(b"%PDF")
