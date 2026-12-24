import hashlib
import json
import secrets
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from flask import Blueprint, current_app, flash, jsonify, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required
from sqlalchemy import func

from app.extensions import csrf, db
from app.models import (
    Address,
    Cart,
    Coupon,
    Order,
    OrderItem,
    OrderTrackingEvent,
    Payment,
    Product,
    WebhookEvent,
)
from app.utils.commerce import calculate_cart_totals, get_or_create_cart
from app.utils.email_service import send_notification_email, send_order_confirmation
from app.utils.payment_service import (
    RazorpayGatewayError,
    create_razorpay_order,
    fetch_razorpay_payment,
    is_razorpay_configured,
    process_sandbox_payment,
    to_paise,
    verify_razorpay_signature,
    verify_razorpay_webhook_signature,
)

checkout_bp = Blueprint("checkout", __name__)


def _generate_order_number() -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    suffix = secrets.token_hex(3).upper()
    return f"NV-{stamp}-{suffix}"


def _deduct_inventory_once(order: Order) -> None:
    """Idempotently deduct product stock and increment sales/coupon counters exactly once per order."""
    if order.inventory_deducted:
        return
    for oi in order.items:
        if oi.product_id:
            prod = db.session.get(Product, oi.product_id)
            if prod:
                prod.stock_quantity = max(0, prod.stock_quantity - oi.quantity)
                prod.sales_count = (prod.sales_count or 0) + oi.quantity
    if order.coupon_code:
        coupon = Coupon.query.filter(func.upper(Coupon.code) == order.coupon_code.upper()).first()
        if coupon:
            coupon.used_count = (coupon.used_count or 0) + 1
    order.inventory_deducted = True


def _clear_user_cart(user_id: int) -> None:
    cart = Cart.query.filter_by(user_id=user_id).first()
    if cart:
        for ci in list(cart.items):
            db.session.delete(ci)
        cart.coupon_code = None


@checkout_bp.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    cart = get_or_create_cart(create=False)
    summary = calculate_cart_totals(cart)
    if not summary["items"]:
        flash("Your cart is empty. Add products before checking out.", "warning")
        return redirect(url_for("main.shop"))

    addresses = current_user.addresses.order_by(Address.is_default_shipping.desc()).all()
    default_addr = addresses[0] if addresses else None
    razorpay_ready = is_razorpay_configured()

    if request.method == "POST":
        shipping_full_name = (request.form.get("shipping_full_name") or "").strip()
        shipping_email = (request.form.get("shipping_email") or current_user.email).strip()
        shipping_phone = (request.form.get("shipping_phone") or "").strip()
        shipping_address_line1 = (request.form.get("shipping_address_line1") or "").strip()
        shipping_address_line2 = (request.form.get("shipping_address_line2") or "").strip()
        shipping_city = (request.form.get("shipping_city") or "").strip()
        shipping_state = (request.form.get("shipping_state") or "").strip()
        shipping_postal_code = (request.form.get("shipping_postal_code") or "").strip()
        shipping_country = (request.form.get("shipping_country") or "India").strip()

        same_as_shipping = request.form.get("same_as_shipping") == "on"
        if same_as_shipping:
            billing_full_name = shipping_full_name
            billing_address_line1 = shipping_address_line1
            billing_city = shipping_city
            billing_state = shipping_state
            billing_postal_code = shipping_postal_code
            billing_country = shipping_country
        else:
            billing_full_name = (request.form.get("billing_full_name") or "").strip()
            billing_address_line1 = (request.form.get("billing_address_line1") or "").strip()
            billing_city = (request.form.get("billing_city") or "").strip()
            billing_state = (request.form.get("billing_state") or "").strip()
            billing_postal_code = (request.form.get("billing_postal_code") or "").strip()
            billing_country = (request.form.get("billing_country") or "India").strip()

        payment_method = (request.form.get("payment_method") or ("razorpay" if razorpay_ready else "card")).strip()
        customer_notes = (request.form.get("customer_notes") or "").strip()

        required_fields = [
            shipping_full_name, shipping_email, shipping_phone,
            shipping_address_line1, shipping_city, shipping_state, shipping_postal_code,
            billing_full_name, billing_address_line1, billing_city, billing_state, billing_postal_code,
        ]
        if any(not f for f in required_fields):
            flash("Please complete all required shipping and billing fields.", "danger")
            return render_template(
                "checkout/checkout.html", summary=summary, addresses=addresses,
                default_addr=default_addr, razorpay_ready=razorpay_ready,
            )

        for item in summary["items"]:
            prod = db.session.get(Product, item["product_id"])
            if not prod or prod.stock_quantity < item["quantity"]:
                flash(f"Insufficient stock for {item['name']}. Please adjust quantity.", "danger")
                return redirect(url_for("cart.view_cart"))

        if request.form.get("save_address") == "on":
            db.session.add(Address(
                user_id=current_user.id,
                label="Checkout",
                full_name=shipping_full_name[:120],
                phone=shipping_phone[:30],
                address_line1=shipping_address_line1[:255],
                address_line2=shipping_address_line2[:255] or None,
                city=shipping_city[:100],
                state=shipping_state[:100],
                postal_code=shipping_postal_code[:30],
                country=shipping_country[:80],
            ))

        valid_methods = ("cod", "card", "upi", "netbanking", "wallet", "razorpay", "sandbox_gateway")
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        order = Order(
            order_number=_generate_order_number(),
            user_id=current_user.id,
            status="pending",
            payment_status="pending",
            payment_method=payment_method if payment_method in valid_methods else "razorpay",
            currency=current_app.config.get("CURRENCY", "INR"),
            subtotal=Decimal(f"{summary['subtotal']:.2f}"),
            discount_amount=Decimal(f"{summary['discount']:.2f}"),
            shipping_cost=Decimal(f"{summary['shipping']:.2f}"),
            tax_amount=Decimal(f"{summary['tax']:.2f}"),
            total_amount=Decimal(f"{summary['total']:.2f}"),
            coupon_code=summary["coupon_code"],
            shipping_full_name=shipping_full_name[:120],
            shipping_phone=shipping_phone[:30],
            shipping_email=shipping_email[:190],
            shipping_address_line1=shipping_address_line1[:255],
            shipping_address_line2=shipping_address_line2[:255] or None,
            shipping_city=shipping_city[:100],
            shipping_state=shipping_state[:100],
            shipping_postal_code=shipping_postal_code[:30],
            shipping_country=shipping_country[:80],
            billing_full_name=billing_full_name[:120],
            billing_address_line1=billing_address_line1[:255],
            billing_city=billing_city[:100],
            billing_state=billing_state[:100],
            billing_postal_code=billing_postal_code[:30],
            billing_country=billing_country[:80],
            tracking_number=f"NVEXP-{secrets.randbelow(90000000) + 10000000}",
            carrier="NexaCart Express",
            estimated_delivery=(now + timedelta(days=4)).date(),
            customer_notes=customer_notes[:1000] if customer_notes else None,
        )
        db.session.add(order)
        db.session.flush()

        for item in summary["items"]:
            db.session.add(OrderItem(
                order_id=order.id,
                product_id=item["product_id"],
                product_name=item["name"],
                product_sku=item["sku"],
                product_image=item["image"],
                quantity=item["quantity"],
                unit_price=Decimal(f"{item['unit_price']:.2f}"),
                total_price=Decimal(f"{item['line_total']:.2f}"),
            ))

        db.session.add(OrderTrackingEvent(
            order_id=order.id,
            status="pending",
            location="Order Intake System",
            description="Order created and awaiting payment verification.",
        ))
        db.session.commit()

        # Cash on Delivery completes immediately without online gateway
        if payment_method == "cod":
            gw_res = process_sandbox_payment(float(order.total_amount), "cod")
            _finalize_sandbox_order(order, cart, gw_res, paid=False)
            return redirect(url_for("checkout.payment_success", order_number=order.order_number))

        session["pending_order_id"] = order.id
        return redirect(url_for("checkout.payment_gateway", order_number=order.order_number))

    return render_template(
        "checkout/checkout.html",
        summary=summary,
        addresses=addresses,
        default_addr=default_addr,
        razorpay_ready=razorpay_ready,
    )


def _finalize_sandbox_order(order: Order, cart, gw_res: dict, paid: bool) -> None:
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    order.status = "processing"
    order.payment_status = "paid" if paid else "pending"

    payment = Payment(
        order_id=order.id,
        user_id=order.user_id,
        transaction_id=gw_res["transaction_id"],
        gateway=gw_res["gateway"],
        payment_method=order.payment_method,
        card_brand=gw_res.get("card_brand"),
        card_last4=gw_res.get("card_last4"),
        amount=order.total_amount,
        currency=order.currency or "INR",
        status=gw_res["status"],
        gateway_response_json=gw_res.get("gateway_response"),
        paid_at=now if paid else None,
    )
    db.session.add(payment)
    _deduct_inventory_once(order)

    db.session.add(OrderTrackingEvent(
        order_id=order.id,
        status="processing",
        location="Fulfillment Hub",
        description="Order confirmed and queued for packing and express dispatch.",
    ))
    _clear_user_cart(order.user_id)
    db.session.commit()
    send_order_confirmation(order)


def _ensure_razorpay_order_for_internal_order(order: Order) -> dict:
    """Create or reuse a Razorpay Order for an unpaid internal order."""
    if order.gateway_order_id:
        return {"id": order.gateway_order_id, "amount": to_paise(float(order.total_amount)), "currency": "INR"}

    rzp_order = create_razorpay_order(
        amount_inr=float(order.total_amount),
        receipt=order.order_number,
        notes={"internal_order_id": str(order.id), "order_number": order.order_number},
    )
    order.gateway_order_id = rzp_order["id"]
    db.session.add(Payment(
        order_id=order.id,
        user_id=order.user_id,
        transaction_id=f"TXN-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{secrets.token_hex(4).upper()}",
        gateway="razorpay",
        gateway_order_id=rzp_order["id"],
        payment_method=order.payment_method or "razorpay",
        amount=order.total_amount,
        currency="INR",
        status="pending",
        gateway_response_json={"razorpay_order": rzp_order},
    ))
    db.session.commit()
    return rzp_order


@checkout_bp.route("/checkout/payment/<order_number>", methods=["GET", "POST"])
@login_required
def payment_gateway(order_number):
    order = Order.query.filter_by(order_number=order_number, user_id=current_user.id).first_or_404()
    if order.payment_status == "paid":
        return redirect(url_for("checkout.payment_success", order_number=order.order_number))

    razorpay_ready = is_razorpay_configured()

    if request.method == "POST":
        # Sandbox QA fallback POST handler (when Razorpay keys are not set or sandbox mode chosen)
        method = request.form.get("gateway_method") or order.payment_method
        simulate_outcome = request.form.get("simulate_outcome", "success")
        card_number = request.form.get("card_number", "")
        card_exp = request.form.get("card_exp", "")
        card_cvc = request.form.get("card_cvc", "")
        upi_id = request.form.get("upi_id", "")

        order.payment_method = method
        gw_res = process_sandbox_payment(
            amount=float(order.total_amount),
            method=method,
            card_number=card_number,
            card_exp=card_exp,
            card_cvc=card_cvc,
            upi_id=upi_id,
            simulate_outcome=simulate_outcome,
        )

        if not gw_res["success"]:
            order.payment_status = "failed"
            db.session.add(Payment(
                order_id=order.id,
                user_id=order.user_id,
                transaction_id=gw_res["transaction_id"],
                gateway=gw_res["gateway"],
                payment_method=method,
                card_brand=gw_res.get("card_brand"),
                card_last4=gw_res.get("card_last4"),
                amount=order.total_amount,
                currency=order.currency or "INR",
                status="failed",
                gateway_response_json=gw_res.get("gateway_response"),
            ))
            db.session.commit()
            session["last_payment_error"] = gw_res["message"]
            return redirect(url_for("checkout.payment_failure", order_number=order.order_number))

        cart = get_or_create_cart(create=False)
        _finalize_sandbox_order(order, cart, gw_res, paid=(method != "cod"))
        session.pop("pending_order_id", None)
        return redirect(url_for("checkout.payment_success", order_number=order.order_number))

    rzp_order = None
    rzp_error = None
    if razorpay_ready and order.payment_method != "cod":
        try:
            rzp_order = _ensure_razorpay_order_for_internal_order(order)
        except RazorpayGatewayError as exc:
            rzp_error = str(exc)

    return render_template(
        "checkout/payment_gateway.html",
        order=order,
        razorpay_ready=razorpay_ready,
        razorpay_key_id=current_app.config.get("RAZORPAY_KEY_ID", ""),
        rzp_order=rzp_order,
        rzp_error=rzp_error,
        payment_mode=current_app.config.get("PAYMENT_MODE", "test"),
    )


def _apply_verified_razorpay_payment(
    order: Order,
    rzp_payment: dict,
    rzp_order_id: str,
    signature: str | None = None,
    webhook_event_id: str | None = None,
) -> Payment:
    """Idempotently record a verified Razorpay payment & reconcile order/inventory."""
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    rzp_payment_id = rzp_payment["id"]
    gw_status = (rzp_payment.get("status") or "").lower()
    gw_method = rzp_payment.get("method") or order.payment_method or "razorpay"

    card_info = rzp_payment.get("card") or {}
    card_brand = card_info.get("network") or (gw_method.upper() if gw_method else None)
    card_last4 = card_info.get("last4")

    # Find existing payment by gateway_payment_id or pending gateway_order_id
    payment = Payment.query.filter_by(gateway_payment_id=rzp_payment_id).first()
    if not payment:
        payment = Payment.query.filter_by(order_id=order.id, gateway_order_id=rzp_order_id).order_by(Payment.id.desc()).first()
    if not payment:
        payment = Payment(
            order_id=order.id,
            user_id=order.user_id,
            transaction_id=f"TXN-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{secrets.token_hex(4).upper()}",
            gateway="razorpay",
            gateway_order_id=rzp_order_id,
            payment_method=gw_method,
            amount=order.total_amount,
            currency="INR",
        )
        db.session.add(payment)

    payment.gateway = "razorpay"
    payment.gateway_order_id = rzp_order_id
    payment.gateway_payment_id = rzp_payment_id
    if signature:
        payment.gateway_signature = signature[:255]
    payment.payment_method = gw_method
    payment.card_brand = card_brand
    payment.card_last4 = card_last4
    payment.gateway_response_json = rzp_payment
    if webhook_event_id:
        payment.webhook_status = "processed"
        payment.webhook_event_id = webhook_event_id

    if gw_status == "captured":
        was_paid = order.payment_status == "paid"
        payment.status = "captured"
        payment.paid_at = payment.paid_at or now
        order.payment_status = "paid"
        order.payment_method = gw_method
        if order.status == "pending":
            order.status = "processing"
        _deduct_inventory_once(order)
        _clear_user_cart(order.user_id)
        if not was_paid:
            db.session.add(OrderTrackingEvent(
                order_id=order.id,
                status="processing",
                location="Razorpay Gateway",
                description=f"Payment captured ({rzp_payment_id}) via {gw_method.upper()}.",
            ))
            db.session.commit()
            send_order_confirmation(order)
            return payment

    elif gw_status == "authorized":
        if order.payment_status != "paid":
            payment.status = "authorized"
            order.payment_status = "authorized"
            order.payment_method = gw_method
            db.session.add(OrderTrackingEvent(
                order_id=order.id,
                status="pending",
                location="Razorpay Gateway",
                description=f"Payment authorized ({rzp_payment_id}), awaiting capture.",
            ))

    elif gw_status == "failed":
        if order.payment_status != "paid":
            payment.status = "failed"
            order.payment_status = "failed"

    db.session.commit()
    return payment


@checkout_bp.route("/checkout/razorpay/verify", methods=["POST"])
@login_required
def razorpay_verify_payment():
    data = request.get_json(silent=True) or request.form
    order_number = (data.get("order_number") or "").strip()
    rzp_order_id = (data.get("razorpay_order_id") or "").strip()
    rzp_payment_id = (data.get("razorpay_payment_id") or "").strip()
    rzp_signature = (data.get("razorpay_signature") or "").strip()

    order = Order.query.filter_by(order_number=order_number, user_id=current_user.id).first()
    if not order:
        return jsonify({"success": False, "error": "Order not found."}), 404

    if not order.gateway_order_id or order.gateway_order_id != rzp_order_id:
        return jsonify({"success": False, "error": "Razorpay Order ID mismatch."}), 400

    # Idempotency: already verified & paid
    existing_paid = Payment.query.filter_by(gateway_payment_id=rzp_payment_id).first()
    if existing_paid and order.payment_status == "paid":
        return jsonify({
            "success": True,
            "redirect_url": url_for("checkout.payment_success", order_number=order.order_number),
        })

    # Step 8: Server-side HMAC-SHA256 verification
    if not verify_razorpay_signature(rzp_order_id, rzp_payment_id, rzp_signature):
        order.payment_status = "failed"
        db.session.add(Payment(
            order_id=order.id,
            user_id=order.user_id,
            transaction_id=f"TXN-SIGFAIL-{secrets.token_hex(4).upper()}",
            gateway="razorpay",
            gateway_order_id=rzp_order_id,
            gateway_payment_id=rzp_payment_id or None,
            payment_method="razorpay",
            amount=order.total_amount,
            currency="INR",
            status="failed",
            gateway_response_json={"error": "invalid_signature"},
        ))
        db.session.commit()
        session["last_payment_error"] = "Payment signature verification failed. Order was not confirmed."
        return jsonify({
            "success": False,
            "error": "Invalid payment signature.",
            "redirect_url": url_for("checkout.payment_failure", order_number=order.order_number),
        }), 400

    # Step 9: Reconcile actual status & amount via Razorpay API
    try:
        rzp_payment = fetch_razorpay_payment(rzp_payment_id)
    except RazorpayGatewayError as exc:
        session["last_payment_error"] = f"Gateway verification interrupted: {exc}"
        return jsonify({
            "success": False,
            "error": str(exc),
            "redirect_url": url_for("checkout.payment_failure", order_number=order.order_number),
        }), 502

    expected_paise = to_paise(float(order.total_amount))
    actual_paise = int(rzp_payment.get("amount") or 0)
    actual_currency = (rzp_payment.get("currency") or "").upper()
    actual_status = (rzp_payment.get("status") or "").lower()

    if actual_currency != "INR" or actual_paise != expected_paise:
        order.payment_status = "failed"
        db.session.add(Payment(
            order_id=order.id,
            user_id=order.user_id,
            transaction_id=f"TXN-AMT-{secrets.token_hex(4).upper()}",
            gateway="razorpay",
            gateway_order_id=rzp_order_id,
            gateway_payment_id=rzp_payment_id,
            payment_method=rzp_payment.get("method") or "razorpay",
            amount=order.total_amount,
            currency="INR",
            status="failed",
            gateway_response_json={"error": "amount_or_currency_mismatch", "expected_paise": expected_paise, "actual_paise": actual_paise},
        ))
        db.session.commit()
        session["last_payment_error"] = "Payment amount or currency mismatch detected."
        return jsonify({
            "success": False,
            "error": "Payment amount mismatch.",
            "redirect_url": url_for("checkout.payment_failure", order_number=order.order_number),
        }), 400

    if actual_status not in ("captured", "authorized"):
        order.payment_status = "failed"
        db.session.commit()
        session["last_payment_error"] = f"Payment status is '{actual_status}' and cannot be confirmed."
        return jsonify({
            "success": False,
            "error": f"Payment not captured (status={actual_status}).",
            "redirect_url": url_for("checkout.payment_failure", order_number=order.order_number),
        }), 400

    _apply_verified_razorpay_payment(order, rzp_payment, rzp_order_id, signature=rzp_signature)
    session.pop("pending_order_id", None)
    return jsonify({
        "success": True,
        "redirect_url": url_for("checkout.payment_success", order_number=order.order_number),
    })


@checkout_bp.route("/checkout/razorpay/cancel/<order_number>", methods=["POST"])
@login_required
def razorpay_cancel_payment(order_number):
    order = Order.query.filter_by(order_number=order_number, user_id=current_user.id).first_or_404()
    if order.payment_status not in ("paid", "refunded"):
        order.payment_status = "cancelled"
        db.session.add(OrderTrackingEvent(
            order_id=order.id,
            status="pending",
            location="Checkout",
            description="Customer cancelled payment before completion.",
        ))
        db.session.commit()
    session["last_payment_error"] = "Payment was cancelled before completion. You can retry anytime."
    fail_url = url_for("checkout.payment_failure", order_number=order.order_number)
    if request.is_json:
        return jsonify({"success": True, "redirect_url": fail_url})
    return redirect(fail_url)


@checkout_bp.route("/api/razorpay/webhook", methods=["POST"])
@checkout_bp.route("/api/razorpay-webhook", methods=["POST"])
@checkout_bp.route("/api/razorpay-webhook.php", methods=["POST"])
@csrf.exempt
def razorpay_webhook():
    raw_body = request.get_data()
    sig = request.headers.get("X-Razorpay-Signature", "")

    if not verify_razorpay_webhook_signature(raw_body, sig):
        current_app.logger.warning("Rejected Razorpay webhook with invalid signature.")
        try:
            ev_id = request.headers.get("X-Razorpay-Event-Id") or f"bad-{hashlib.sha256(raw_body).hexdigest()[:24]}"
            if not WebhookEvent.query.filter_by(event_id=ev_id).first():
                db.session.add(WebhookEvent(
                    event_id=ev_id,
                    event_type="invalid_signature",
                    gateway="razorpay",
                    signature_valid=False,
                    status="rejected",
                    error_message="Invalid webhook signature",
                ))
                db.session.commit()
        except Exception:
            db.session.rollback()
        return jsonify({"error": "Invalid webhook signature"}), 401

    try:
        payload = json.loads(raw_body.decode("utf-8"))
    except Exception:
        return jsonify({"error": "Malformed JSON payload"}), 400

    event_id = (
        request.headers.get("X-Razorpay-Event-Id")
        or payload.get("event_id")
        or hashlib.sha256(raw_body).hexdigest()
    )
    event_type = payload.get("event", "")

    existing_ev = WebhookEvent.query.filter_by(event_id=event_id).first()
    if existing_ev and existing_ev.status == "processed":
        return jsonify({"status": "duplicate_ignored", "event_id": event_id}), 200

    ev = existing_ev or WebhookEvent(event_id=event_id, event_type=event_type, gateway="razorpay")
    ev.signature_valid = True
    ev.payload_json = payload

    pay_entity = payload.get("payload", {}).get("payment", {}).get("entity", {}) or {}
    ord_entity = payload.get("payload", {}).get("order", {}).get("entity", {}) or {}
    ref_entity = payload.get("payload", {}).get("refund", {}).get("entity", {}) or {}

    rzp_order_id = pay_entity.get("order_id") or ord_entity.get("id")
    rzp_payment_id = pay_entity.get("id") or ref_entity.get("payment_id")

    ev.gateway_order_id = rzp_order_id
    ev.gateway_payment_id = rzp_payment_id
    if not existing_ev:
        db.session.add(ev)
    db.session.flush()

    order = None
    if rzp_order_id:
        order = Order.query.filter_by(gateway_order_id=rzp_order_id).first()
    if not order and rzp_payment_id:
        pay_row = Payment.query.filter_by(gateway_payment_id=rzp_payment_id).first()
        if pay_row:
            order = pay_row.order

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    if event_type in ("payment.authorized", "payment.captured", "order.paid") and order and pay_entity:
        if event_type == "order.paid" and not pay_entity.get("status"):
            pay_entity["status"] = "captured"
        _apply_verified_razorpay_payment(
            order,
            pay_entity,
            rzp_order_id or order.gateway_order_id or "",
            webhook_event_id=event_id,
        )
        ev.status = "processed"
        ev.processed_at = now
        db.session.commit()
        return jsonify({"status": "processed", "event": event_type}), 200

    if event_type == "payment.failed" and order:
        if order.payment_status != "paid":
            order.payment_status = "failed"
            pay_row = Payment.query.filter_by(order_id=order.id).order_by(Payment.id.desc()).first()
            if pay_row:
                pay_row.status = "failed"
                pay_row.gateway_payment_id = pay_row.gateway_payment_id or rzp_payment_id
                pay_row.webhook_status = "processed"
                pay_row.webhook_event_id = event_id
                pay_row.gateway_response_json = pay_entity
        ev.status = "processed"
        ev.processed_at = now
        db.session.commit()
        return jsonify({"status": "processed", "event": event_type}), 200

    if event_type == "refund.processed" and rzp_payment_id:
        pay_row = Payment.query.filter_by(gateway_payment_id=rzp_payment_id).first()
        if pay_row:
            pay_row.status = "refunded"
            pay_row.refund_id = ref_entity.get("id") or pay_row.refund_id
            if ref_entity.get("amount"):
                pay_row.refund_amount = Decimal(f"{int(ref_entity['amount']) / 100.0:.2f}")
            pay_row.refunded_at = now
            pay_row.webhook_status = "processed"
            pay_row.webhook_event_id = event_id
            if pay_row.order:
                pay_row.order.payment_status = "refunded"
                pay_row.order.refund_status = "processed"
                db.session.add(OrderTrackingEvent(
                    order_id=pay_row.order.id,
                    status=pay_row.order.status,
                    location="Razorpay Refunds",
                    description=f"Refund {pay_row.refund_id or ''} processed via Razorpay.",
                ))
                send_notification_email(
                    to_email=pay_row.order.shipping_email,
                    subject=f"Refund Processed — {pay_row.order.order_number}",
                    body_text=f"Your refund for order {pay_row.order.order_number} has been processed (Ref: {pay_row.refund_id or 'N/A'}).",
                    user_id=pay_row.order.user_id,
                    notification_type="refund_processed",
                )
        ev.status = "processed"
        ev.processed_at = now
        db.session.commit()
        return jsonify({"status": "processed", "event": event_type}), 200

    ev.status = "ignored"
    ev.processed_at = now
    db.session.commit()
    return jsonify({"status": "ignored", "event": event_type}), 200


@checkout_bp.route("/checkout/success/<order_number>")
@login_required
def payment_success(order_number):
    order = Order.query.filter_by(order_number=order_number, user_id=current_user.id).first_or_404()
    latest_payment = order.payments[-1] if order.payments else None
    return render_template("checkout/payment_success.html", order=order, payment=latest_payment)


@checkout_bp.route("/checkout/failure/<order_number>")
@login_required
def payment_failure(order_number):
    order = Order.query.filter_by(order_number=order_number, user_id=current_user.id).first_or_404()
    error_message = session.pop("last_payment_error", "Your payment could not be authorized. Please try again or choose another method.")
    return render_template("checkout/payment_failure.html", order=order, error_message=error_message)


@checkout_bp.route("/payments")
@login_required
def payment_history():
    payments = (
        Payment.query.filter_by(user_id=current_user.id)
        .order_by(Payment.created_at.desc())
        .all()
    )
    return render_template("checkout/payment_history.html", payments=payments)
