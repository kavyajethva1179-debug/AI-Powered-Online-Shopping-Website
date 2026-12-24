# NexaCart — Payment Gateway Testing Report (Razorpay Integration & Sandbox QA)

- **Project:** NexaCart – Advanced AI-Powered E-Commerce Shopping Website
- **Gateway Under Test:** Razorpay Standard Checkout (INR) + Standalone PHP 8.2 PDO APIs + Sandbox QA Fallback
- **Automated Test Execution Command:** `.\.venv\Scripts\python.exe -m pytest -v`
- **Latest Verified Result:** **28 / 28 PASSED (0 failed, 0 skipped)** in 61.12s

> Note: Razorpay API calls (`create_razorpay_order`, `fetch_razorpay_payment`, `create_razorpay_refund`) were exercised with cryptographic HMAC-SHA256 signatures computed dynamically in tests and mocked Razorpay REST responses, ensuring zero live money charges during QA. Standalone PHP files in `php_api/` were created and verified statically but were not executed locally because PHP is not installed in the Windows workspace.

---

## 15-Scenario Razorpay & Payment Matrix (`tests/test_razorpay_payments.py`)

| # | Scenario | Test Function | Key Assertion & Outcome |
|---|----------|---------------|-------------------------|
| 1 | Successful Card Payment | `test_01_and_11_12_successful_razorpay_card_payment_confirmation_and_stock` | Server verifies HMAC-SHA256 (`order_id\|payment_id`) & `status="captured"`, marks order `paid`/`processing` — **PASSED** |
| 2 | Successful UPI Payment | `test_02_successful_razorpay_upi_payment` | Captures `method="upi"`, verifies amount in paise, deducts stock once — **PASSED** |
| 3 | Failed Payment | `test_03_failed_payment_does_not_confirm_or_deduct_stock` | Gateway `status="failed"` returns HTTP 400; order stays `pending`, stock unchanged — **PASSED** |
| 4 | Customer Cancels Payment | `test_04_customer_cancels_payment` | `/checkout/razorpay/cancel/<order>` sets `payment_status="cancelled"`, zero stock deduction — **PASSED** |
| 5 | Network Interruption | `test_05_network_interruption_then_webhook_recovery` | Timeout returns 502 without false confirm; async `payment.captured` webhook reconciles order & stock — **PASSED** |
| 6 | Duplicate Payment Callback | `test_06_and_07_duplicate_callback_and_duplicate_webhook_idempotency` | Second `/checkout/razorpay/verify` returns idempotent success without double-deducting stock — **PASSED** |
| 7 | Duplicate Webhook | `test_06_and_07_duplicate_callback_and_duplicate_webhook_idempotency` | Second `order.paid` webhook with same `X-Razorpay-Event-Id` returns `duplicate_ignored` — **PASSED** |
| 8 | Invalid Signature | `test_08_invalid_signature_rejected_callback_and_webhook` | Forged callback signature rejected `400`; forged webhook `X-Razorpay-Signature` rejected `401` and logged — **PASSED** |
| 9 | Incorrect Payment Amount | `test_09_incorrect_payment_amount_rejected` | Manipulated gateway amount (`100` paise vs server total) rejected `400`; stock preserved — **PASSED** |
| 10 | Payment Retry | `test_10_payment_retry_after_cancellation` | Cancelled order re-opens `/checkout/payment/<order>` and succeeds on retry (`netbanking`) — **PASSED** |
| 11 | Order Confirmation | `test_01_and_11_12_successful_razorpay_card_payment_confirmation_and_stock` | Renders Order Confirmation receipt with `Transaction ID`, `Gateway Payment ID`, and Notification — **PASSED** |
| 12 | Inventory Update | `test_01_and_11_12` & `test_06_and_07` | Atomic `inventory_deducted` flag prevents double decrement across callback + webhook — **PASSED** |
| 13 | Refund Processing & RBAC | `test_13_refund_processing_rbac_no_auto_refund_and_idempotency` | Return request does NOT auto-refund; `analyst` blocked `403`; `super_admin` issues `rfnd_RzpOK99`; 2nd refund blocked — **PASSED** |
| 14 | COD Checkout | `test_14_cod_checkout_and_admin_collection` | Places COD order cleanly (`payment_status="pending"`); Admin marks COD collected — **PASSED** |
| 15 | Customer History & Admin Exports | `test_15_customer_payment_history_and_admin_search_csv_pdf_export` | Customer `/payments` renders; Admin search/filter, CSV export, and ReportLab `%PDF` export pass — **PASSED** |

Plus all 13 existing core regression tests (`test_admin.py`, `test_auth.py`, `test_cart_wishlist.py`, `test_catalog_search.py`, `test_checkout_orders.py`) also **PASSED (28 / 28 total)**.
