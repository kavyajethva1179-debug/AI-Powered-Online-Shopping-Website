from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import or_

from app.extensions import db
from app.models import Order, OrderTrackingEvent, Product
from app.utils.email_service import send_notification_email

orders_bp = Blueprint("orders", __name__)


@orders_bp.route("/orders")
@login_required
def my_orders():
    orders = (
        Order.query.filter_by(user_id=current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    return render_template("orders/my_orders.html", orders=orders)


@orders_bp.route("/orders/<order_number>")
@login_required
def order_detail(order_number):
    order = Order.query.filter_by(order_number=order_number, user_id=current_user.id).first_or_404()
    return render_template("orders/order_detail.html", order=order)


@orders_bp.route("/orders/<order_number>/cancel", methods=["POST"])
@login_required
def cancel_order(order_number):
    order = Order.query.filter_by(order_number=order_number, user_id=current_user.id).first_or_404()
    if order.status not in ("pending", "processing"):
        flash("Orders that have already shipped cannot be cancelled. You may request a return once delivered.", "warning")
        return redirect(url_for("orders.order_detail", order_number=order.order_number))

    reason = (request.form.get("reason") or "Cancelled by customer").strip()[:500]
    order.status = "cancelled"
    order.cancellation_reason = reason
    if order.payment_status == "paid":
        order.refund_status = "pending"

    # Restore inventory only if inventory had been deducted
    if order.inventory_deducted:
        for item in order.items:
            if item.product_id:
                prod = db.session.get(Product, item.product_id)
                if prod:
                    prod.stock_quantity = (prod.stock_quantity or 0) + item.quantity
        order.inventory_deducted = False

    db.session.add(OrderTrackingEvent(
        order_id=order.id,
        status="cancelled",
        location="Customer Portal",
        description=f"Order cancelled by customer. Reason: {reason}",
    ))
    db.session.commit()

    send_notification_email(
        to_email=order.shipping_email,
        subject=f"Order Cancelled — {order.order_number}",
        body_text=f"Your order {order.order_number} has been cancelled. If paid online, your refund is queued for processing.",
        user_id=current_user.id,
        notification_type="order_cancelled",
    )
    flash(f"Order {order.order_number} has been cancelled.", "info")
    return redirect(url_for("orders.order_detail", order_number=order.order_number))


@orders_bp.route("/orders/<order_number>/return", methods=["POST"])
@login_required
def request_return(order_number):
    order = Order.query.filter_by(order_number=order_number, user_id=current_user.id).first_or_404()
    if order.status != "delivered":
        flash("Returns can only be requested for delivered orders.", "warning")
        return redirect(url_for("orders.order_detail", order_number=order.order_number))

    reason = (request.form.get("reason") or "Item did not meet expectations").strip()[:500]
    order.status = "return_requested"
    order.return_status = "requested"
    order.return_reason = reason
    order.refund_status = "pending"

    db.session.add(OrderTrackingEvent(
        order_id=order.id,
        status="return_requested",
        location="Customer Portal",
        description=f"Return requested: {reason}",
    ))
    db.session.commit()

    send_notification_email(
        to_email=order.shipping_email,
        subject=f"Return Request Received — {order.order_number}",
        body_text=f"We received your return request for order {order.order_number}. Our team will review and issue pickup instructions shortly.",
        user_id=current_user.id,
        notification_type="return_requested",
    )
    flash("Return request submitted. Our team will review it within 24 hours.", "success")
    return redirect(url_for("orders.order_detail", order_number=order.order_number))


@orders_bp.route("/track-order", methods=["GET", "POST"])
def track_order():
    code = (request.values.get("code") or "").strip()
    order = None
    searched = bool(code)

    if code:
        order = (
            Order.query.filter(
                or_(
                    db.func.upper(Order.order_number) == code.upper(),
                    db.func.upper(Order.tracking_number) == code.upper(),
                )
            )
            .first()
        )
        if not order:
            flash(f"No order found matching '{code}'. Check your confirmation email and try again.", "warning")

    return render_template("orders/order_tracking.html", order=order, code=code, searched=searched)
