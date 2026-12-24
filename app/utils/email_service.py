import smtplib
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path
from flask import current_app

from app.extensions import db
from app.models import Notification


def send_notification_email(
    to_email: str,
    subject: str,
    body_text: str,
    body_html: str | None = None,
    user_id: int | None = None,
    notification_type: str = "general",
    metadata: dict | None = None,
) -> dict:
    """Send SMTP email when enabled, record outbox preview in dev, and log Notification."""
    sent_smtp = False
    error_msg = None

    if current_app.config.get("MAIL_ENABLED") and current_app.config.get("MAIL_USERNAME"):
        try:
            msg = EmailMessage()
            msg["Subject"] = subject
            msg["From"] = current_app.config["MAIL_DEFAULT_SENDER"]
            msg["To"] = to_email
            msg.set_content(body_text)
            if body_html:
                msg.add_alternative(body_html, subtype="html")

            with smtplib.SMTP(current_app.config["MAIL_SERVER"], current_app.config["MAIL_PORT"], timeout=10) as server:
                if current_app.config.get("MAIL_USE_TLS"):
                    server.starttls()
                server.login(current_app.config["MAIL_USERNAME"], current_app.config["MAIL_PASSWORD"])
                server.send_message(msg)
            sent_smtp = True
        except Exception as exc:
            error_msg = str(exc)
            current_app.logger.warning(f"SMTP send failed for {to_email}: {exc}")

    # Write local outbox log for transparent verification in dev/sandbox
    try:
        outbox_dir = Path(current_app.root_path).parent / "instance" / "outbox"
        outbox_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
        safe_email = "".join(c if c.isalnum() or c in "._-" else "_" for c in to_email)
        outbox_file = outbox_dir / f"{stamp}_{safe_email}.txt"
        outbox_file.write_text(
            f"To: {to_email}\nSubject: {subject}\nSMTP Sent: {sent_smtp}\n\n{body_text}\n",
            encoding="utf-8",
        )
    except Exception as exc:
        current_app.logger.debug(f"Could not write outbox log: {exc}")

    if user_id:
        notif = Notification(
            user_id=user_id,
            type=notification_type,
            title=subject,
            message=body_text[:1000],
            channel="both" if sent_smtp else "in_app",
            metadata_json=metadata or {},
        )
        db.session.add(notif)
        db.session.commit()

    return {"sent_smtp": sent_smtp, "error": error_msg}


def send_order_confirmation(order) -> dict:
    sym = current_app.config.get("CURRENCY_SYMBOL", "₹")
    subject = f"Order Confirmed — {order.order_number} | {current_app.config['APP_NAME']}"
    lines = [
        f"Hello {order.shipping_full_name},",
        "",
        f"Thank you for shopping with {current_app.config['APP_NAME']}!",
        f"Your order {order.order_number} has been received and is now {order.status.upper()}.",
        "",
        "Order Summary:",
    ]
    for item in order.items:
        lines.append(f"  - {item.product_name} x{item.quantity}: {sym}{float(item.total_price):.2f}")
    lines.extend([
        "",
        f"Subtotal: {sym}{float(order.subtotal):.2f}",
        f"Discount: -{sym}{float(order.discount_amount):.2f}",
        f"Shipping: {sym}{float(order.shipping_cost):.2f}",
        f"Tax: {sym}{float(order.tax_amount):.2f}",
        f"Total ({order.currency or 'INR'}): {sym}{float(order.total_amount):.2f}",
        f"Payment Status: {order.payment_status.upper()}",
        "",
        f"Tracking Number: {order.tracking_number or 'Assigned shortly'}",
        f"Shipping To: {order.shipping_address_line1}, {order.shipping_city}, {order.shipping_state} {order.shipping_postal_code}",
    ])
    body = "\n".join(lines)
    return send_notification_email(
        to_email=order.shipping_email,
        subject=subject,
        body_text=body,
        user_id=order.user_id,
        notification_type="order_confirmation",
        metadata={"order_id": order.id, "order_number": order.order_number},
    )


def send_refund_notification_email(order, payment) -> dict:
    sym = current_app.config.get("CURRENCY_SYMBOL", "₹")
    amt = float(payment.refund_amount or payment.amount or 0)
    subject = f"Refund Processed — {order.order_number} | {current_app.config['APP_NAME']}"
    body = (
        f"Hello {order.shipping_full_name},\n\n"
        f"A refund of {sym}{amt:.2f} ({payment.currency or 'INR'}) has been processed for your order {order.order_number}.\n"
        f"Payment Reference: {payment.gateway_payment_id or payment.transaction_id}\n"
        f"Refund ID: {payment.refund_id or 'SANDBOX-REFUND'}\n\n"
        f"Depending on your bank or UPI provider, it may take 3-7 business days to reflect in your statement.\n\n"
        f"Regards,\n{current_app.config['APP_NAME']} Support"
    )
    return send_notification_email(
        to_email=order.shipping_email,
        subject=subject,
        body_text=body,
        user_id=order.user_id,
        notification_type="refund_processed",
        metadata={"order_id": order.id, "order_number": order.order_number, "refund_id": payment.refund_id},
    )
