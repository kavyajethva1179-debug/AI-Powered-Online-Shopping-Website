import base64
import hashlib
import hmac
import json
import re
import secrets
import urllib.error
import urllib.request
from datetime import datetime, timezone
from flask import current_app

RAZORPAY_API_BASE = "https://api.razorpay.com/v1"


class RazorpayGatewayError(Exception):
    """Raised when Razorpay API returns an error or network failure."""


def is_razorpay_configured() -> bool:
    """Return True when live/test Razorpay credentials are configured and mode is not forced to sandbox."""
    mode = (current_app.config.get("PAYMENT_MODE") or "test").lower()
    key_id = (current_app.config.get("RAZORPAY_KEY_ID") or "").strip()
    key_secret = (current_app.config.get("RAZORPAY_KEY_SECRET") or "").strip()
    return mode != "sandbox" and bool(key_id and key_secret)


def to_paise(amount_inr: float) -> int:
    """Convert INR decimal amount to integer paise subunits (1 INR = 100 paise)."""
    return int(round(float(amount_inr) * 100))


def _razorpay_request(method: str, path: str, payload: dict | None = None) -> dict:
    key_id = (current_app.config.get("RAZORPAY_KEY_ID") or "").strip()
    key_secret = (current_app.config.get("RAZORPAY_KEY_SECRET") or "").strip()
    if not key_id or not key_secret:
        raise RazorpayGatewayError("Razorpay API credentials are not configured on the server.")

    token = base64.b64encode(f"{key_id}:{key_secret}".encode("utf-8")).decode("ascii")
    headers = {
        "Authorization": f"Basic {token}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(f"{RAZORPAY_API_BASE}{path}", data=data, headers=headers, method=method.upper())

    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        try:
            err_json = json.loads(body)
            desc = err_json.get("error", {}).get("description") or body
        except Exception:
            desc = body
        raise RazorpayGatewayError(f"Razorpay API error ({exc.code}): {desc}") from exc
    except Exception as exc:
        raise RazorpayGatewayError(f"Network error communicating with Razorpay: {exc}") from exc


def create_razorpay_order(amount_inr: float, receipt: str, notes: dict | None = None) -> dict:
    """Create a Razorpay Order server-side using INR paise subunits."""
    paise = to_paise(amount_inr)
    if paise < 100:
        raise RazorpayGatewayError("Minimum Razorpay order amount is ₹1.00 (100 paise).")
    payload = {
        "amount": paise,
        "currency": "INR",
        "receipt": str(receipt)[:40],
        "payment_capture": 1,
        "notes": notes or {},
    }
    return _razorpay_request("POST", "/orders", payload)


def fetch_razorpay_payment(razorpay_payment_id: str) -> dict:
    """Fetch authoritative payment details directly from Razorpay API."""
    if not razorpay_payment_id or not razorpay_payment_id.startswith("pay_"):
        raise RazorpayGatewayError("Invalid Razorpay payment ID format.")
    return _razorpay_request("GET", f"/payments/{razorpay_payment_id}")


def create_razorpay_refund(
    razorpay_payment_id: str,
    amount_inr: float | None = None,
    notes: dict | None = None,
    receipt: str | None = None,
) -> dict:
    """Initiate a full or partial refund through Razorpay Refunds API."""
    if not razorpay_payment_id or not razorpay_payment_id.startswith("pay_"):
        raise RazorpayGatewayError("A valid Razorpay payment ID (pay_...) is required for refund.")
    payload: dict = {"speed": "normal"}
    if amount_inr is not None:
        payload["amount"] = to_paise(amount_inr)
    if notes:
        payload["notes"] = notes
    if receipt:
        payload["receipt"] = str(receipt)[:40]
    return _razorpay_request("POST", f"/payments/{razorpay_payment_id}/refund", payload)


def verify_razorpay_signature(razorpay_order_id: str, razorpay_payment_id: str, razorpay_signature: str) -> bool:
    """Verify Razorpay Checkout callback signature using constant-time HMAC-SHA256."""
    secret = (current_app.config.get("RAZORPAY_KEY_SECRET") or "").strip()
    if not secret or not razorpay_order_id or not razorpay_payment_id or not razorpay_signature:
        return False
    msg = f"{razorpay_order_id}|{razorpay_payment_id}".encode("utf-8")
    expected = hmac.new(secret.encode("utf-8"), msg, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, razorpay_signature.strip())


def verify_razorpay_webhook_signature(raw_body: bytes, received_signature: str) -> bool:
    """Verify Razorpay Webhook X-Razorpay-Signature against exact raw request body."""
    secret = (current_app.config.get("RAZORPAY_WEBHOOK_SECRET") or "").strip()
    if not secret or not raw_body or not received_signature:
        return False
    expected = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, received_signature.strip())


def detect_card_brand(card_number: str) -> str:
    digits = re.sub(r"\D", "", card_number or "")
    if digits.startswith("4"):
        return "Visa"
    if digits.startswith(("51", "52", "53", "54", "55", "22")):
        return "Mastercard"
    if digits.startswith(("34", "37")):
        return "Amex"
    if digits.startswith("6"):
        return "Discover"
    return "Card"


def process_sandbox_payment(
    amount: float,
    method: str,
    card_number: str = "",
    card_exp: str = "",
    card_cvc: str = "",
    upi_id: str = "",
    simulate_outcome: str = "success",
) -> dict:
    """
    Offline Sandbox/QA simulator & COD helper.
    Used only for Cash on Delivery or when Razorpay merchant keys are not configured.
    Never stores raw card numbers, expiry, or CVC.
    """
    tx_id = f"TXN-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{secrets.token_hex(5).upper()}"

    if simulate_outcome == "fail":
        return {
            "success": False,
            "transaction_id": tx_id,
            "gateway": "nexacart_sandbox",
            "status": "failed",
            "card_brand": None,
            "card_last4": None,
            "message": "Sandbox transaction declined by issuer (simulated failure).",
            "gateway_response": {
                "code": "card_declined",
                "sandbox": True,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
        }

    if method == "cod":
        return {
            "success": True,
            "transaction_id": tx_id,
            "gateway": "cod_offline",
            "status": "pending",
            "card_brand": None,
            "card_last4": None,
            "message": "Cash on Delivery confirmed.",
            "gateway_response": {
                "method": "cod",
                "collect_on_delivery": amount,
                "currency": "INR",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
        }

    if method in ("card", "sandbox_gateway", "razorpay"):
        digits = re.sub(r"\D", "", card_number or "")
        if len(digits) < 12 or len(digits) > 19:
            return {
                "success": False,
                "transaction_id": tx_id,
                "gateway": "nexacart_sandbox",
                "status": "failed",
                "card_brand": None,
                "card_last4": None,
                "message": "Invalid card number format. Please enter 12–19 digits.",
                "gateway_response": {"code": "invalid_number", "sandbox": True},
            }
        if not re.match(r"^(0[1-9]|1[0-2])\s*/\s*\d{2,4}$", (card_exp or "").strip()):
            return {
                "success": False,
                "transaction_id": tx_id,
                "gateway": "nexacart_sandbox",
                "status": "failed",
                "card_brand": None,
                "card_last4": None,
                "message": "Invalid expiration date. Use MM/YY format.",
                "gateway_response": {"code": "invalid_expiry", "sandbox": True},
            }
        cvc_digits = re.sub(r"\D", "", card_cvc or "")
        if len(cvc_digits) not in (3, 4):
            return {
                "success": False,
                "transaction_id": tx_id,
                "gateway": "nexacart_sandbox",
                "status": "failed",
                "card_brand": None,
                "card_last4": None,
                "message": "Invalid security code (CVC/CVV).",
                "gateway_response": {"code": "invalid_cvc", "sandbox": True},
            }

        last4 = digits[-4:]
        brand = detect_card_brand(digits)

        if last4 == "0002":
            return {
                "success": False,
                "transaction_id": tx_id,
                "gateway": "nexacart_sandbox",
                "status": "failed",
                "card_brand": brand,
                "card_last4": last4,
                "message": "Test card ending in 0002 was declined (insufficient funds simulation).",
                "gateway_response": {"code": "insufficient_funds", "card_last4": last4, "sandbox": True},
            }

        return {
            "success": True,
            "transaction_id": tx_id,
            "gateway": "nexacart_sandbox",
            "status": "succeeded",
            "card_brand": brand,
            "card_last4": last4,
            "message": f"Sandbox {brand} ending in {last4} authorized successfully.",
            "gateway_response": {
                "code": "approved",
                "brand": brand,
                "last4": last4,
                "sandbox": True,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
        }

    if method == "upi":
        if not upi_id or "@" not in upi_id:
            return {
                "success": False,
                "transaction_id": tx_id,
                "gateway": "nexacart_sandbox",
                "status": "failed",
                "card_brand": None,
                "card_last4": None,
                "message": "Please enter a valid UPI ID (e.g. name@upi).",
                "gateway_response": {"code": "invalid_upi", "sandbox": True},
            }
        return {
            "success": True,
            "transaction_id": tx_id,
            "gateway": "nexacart_sandbox",
            "status": "succeeded",
            "card_brand": "UPI",
            "card_last4": None,
            "message": f"UPI sandbox payment authorized for {upi_id}.",
            "gateway_response": {"code": "approved", "upi_handle": upi_id, "sandbox": True},
        }

    return {
        "success": True,
        "transaction_id": tx_id,
        "gateway": "nexacart_sandbox",
        "status": "succeeded",
        "card_brand": "NetBanking/Wallet",
        "card_last4": None,
        "message": "Sandbox online payment authorized.",
        "gateway_response": {"code": "approved", "method": method, "sandbox": True},
    }
