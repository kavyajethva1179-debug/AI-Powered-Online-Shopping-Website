# Live Payment Activation Checklist — NexaCart (Razorpay)

This guide explains how to transition **NexaCart** safely from **Sandbox / Test Mode (`PAYMENT_MODE=test`)** to **Live Production Mode (`PAYMENT_MODE=live`)** using Razorpay Standard Checkout.

---

## 1. Strict Safety & Compliance Rules
- **Keep `PAYMENT_MODE=test` until all 15 Sandbox integration tests pass.**
- **Never use real customer money during development or college demos.**
- **Do not bypass KYC or age/merchant verification:** Because NexaCart is a student academic project, real merchant account ownership, PAN/GST/bank settlement details, and KYC activation **must** be owned and completed by an eligible, authorized adult or registered business entity.
- **Never hardcode API secrets or commit `.env` to Git.** Only `RAZORPAY_KEY_ID` (public key ID) is ever passed to the browser Checkout.js widget. `RAZORPAY_KEY_SECRET`, `RAZORPAY_WEBHOOK_SECRET`, and DB passwords remain strictly on the server.

---

## 2. Merchant Account & KYC Approval Checklist
1. Register a merchant account on [Razorpay](https://razorpay.com/) under an authorized adult / registered business entity.
2. Submit accurate website & business details matching NexaCart's published pages:
   - Contact Us (`/contact`)
   - Privacy Policy (`/privacy-policy`)
   - Terms & Conditions (`/terms-and-conditions`)
   - Return & Refund Policy (`/return-refund-policy`)
   - Product catalog pricing in INR (`₹`)
3. Complete merchant KYC verification and confirm in the Razorpay Dashboard that **Live Mode** is **Activated** and UPI / Cards / NetBanking payment methods are enabled for the account.

---

## 3. Production Credentials & Webhook Setup
1. Sign in to Razorpay Dashboard -> switch toggle to **Live Mode** -> **Account & Settings -> API Keys** -> Generate Live Key Pair (`rzp_live_...` and Key Secret).
2. Navigate to **Account & Settings -> Webhooks -> + Add New Webhook**:
   - **Webhook URL (Flask):** `https://your-domain.com/api/razorpay/webhook`
   - **Webhook URL (PHP endpoint if hosted on PHP):** `https://your-domain.com/php_api/razorpay-webhook.php`
   - **Secret:** Generate a strong cryptographic secret (`openssl rand -hex 32`) and save the exact value in `RAZORPAY_WEBHOOK_SECRET`.
   - **Subscribe to Events:**
     - `payment.authorized`
     - `payment.captured`
     - `payment.failed`
     - `order.paid`
     - `refund.processed`
3. Update server environment variables securely (never paste secrets in chat or client JS):
   ```env
   FLASK_ENV=production
   FLASK_DEBUG=0
   SESSION_COOKIE_SECURE=1
   CURRENCY=INR
   CURRENCY_SYMBOL=₹
   PAYMENT_MODE=live
   RAZORPAY_KEY_ID=rzp_live_xxxxxxxxxxxxxx
   RAZORPAY_KEY_SECRET=<live_secret_set_on_server>
   RAZORPAY_WEBHOOK_SECRET=<webhook_secret_set_on_server>
   ```

---

## 4. Pre-Launch Production Verification
1. Verify HTTPS SSL certificate is active (`https://` with TLS 1.2/1.3) — Razorpay Live Checkout requires HTTPS.
2. Run a ₹1.00 authorized test verification order using a legitimate authorized account card/UPI, confirm:
   - Razorpay Checkout popup loads cleanly in **INR**.
   - Signature verification passes (`POST /checkout/razorpay/verify`).
   - `payment.captured` / `order.paid` webhook arrives and marks `webhook_events.status = 'processed'`.
   - Inventory decreases **exactly once**.
   - Transaction appears in Customer `/payments` and Admin `/admin/payments`.
   - Initiate a test refund from Admin Console -> verify Razorpay refund ID (`rfnd_...`) and customer notification.
3. Monitor `logs/nexacart.log` and Razorpay Dashboard Webhook delivery logs after launch.
