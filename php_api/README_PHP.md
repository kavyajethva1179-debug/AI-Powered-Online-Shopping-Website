# NexaCart — Standalone PHP 8.2+ Razorpay Payment APIs

This folder provides **PHP 8.2+ PDO prepared-statement** endpoints alongside the main Flask application, sharing the same `nexacart` MySQL 8.0 database schema and `.env` configuration.

## Files
- `config.php` — Loads environment variables from `../.env` (never hardcodes secrets), establishes a secure PDO connection (`ATTR_EMULATE_PREPARES = false`), verifies CSRF tokens, sends Razorpay REST API requests via cURL + Basic Auth (`RAZORPAY_KEY_ID:RAZORPAY_KEY_SECRET`), and provides `deductOrderInventoryOnce()` with `SELECT ... FOR UPDATE`.
- `create_razorpay_order.php` — Reads internal order amount from MySQL (never trusts client amounts), calls `POST https://api.razorpay.com/v1/orders` in INR paise, and stores `gateway_order_id`.
- `verify_razorpay_payment.php` — Verifies HMAC-SHA256 signature (`razorpay_order_id|razorpay_payment_id` against `RAZORPAY_KEY_SECRET`), fetches `GET /v1/payments/{id}` from Razorpay, checks captured/authorized status and exact amount match, updates `payments` & `orders` idempotently, and deducts inventory once.
- `razorpay-webhook.php` — Verifies `X-Razorpay-Signature` against the raw request body using `RAZORPAY_WEBHOOK_SECRET`, deduplicates via `webhook_events.event_id`, and handles `payment.captured`, `payment.authorized`, `payment.failed`, `order.paid`, and `refund.processed`.
- `refund_payment.php` — RBAC-protected (`super_admin` / `manager`) refund initiation via `POST /v1/payments/{id}/refund` with `FOR UPDATE` duplicate-refund protection.

> **Important Security Note:** Never store raw card numbers, CVVs, OTPs, or UPI PINs. Never commit `.env`. On a PHP-enabled host (Apache/Nginx + PHP-FPM 8.2+), point `/api/*.php` to `php_api/` while routing storefronts either to PHP or Python Flask behind Nginx.
