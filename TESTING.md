# Testing & Verification Guide — NexaCart

## 1. Automated Test Suite (`pytest`)
Reset the local SQLite development database after schema changes and run the full automated test suite:

```powershell
.\.venv\Scripts\python.exe scripts\seed_db.py --reset
.\.venv\Scripts\python.exe -m pytest -v
```

### Automated Test Coverage
1. **`tests/test_auth.py`**: Registration, PBKDF2 password hashing, invalid/valid login, forgot/reset password flow.
2. **`tests/test_catalog_search.py`**: Public/SEO pages (`/sitemap.xml`, `/robots.txt`), category/product detail pages, search suggestions, AI Shopping Assistant (`under ₹260`), price filters, contact form, and customer reviews.
3. **`tests/test_cart_wishlist.py`**: AJAX cart add/update/remove, wishlist toggle, promo codes (`WELCOME10`, `SAVE20`), free shipping threshold, and 8% tax calculation.
4. **`tests/test_checkout_orders.py`**: Sandbox card failure (`0002`), retry success, inventory deduction/restoration, and live order tracking.
5. **`tests/test_admin.py`**: Admin auth guard, KPI dashboard, CRUD, AI Auto-Categorize, coupons, and CSV exports.
6. **`tests/test_razorpay_payments.py` (15 Payment Scenarios)**:
   - Case 1: Successful Razorpay Card Payment + HMAC-SHA256 verification
   - Case 2: Successful Razorpay UPI Payment
   - Case 3: Failed Payment (not confirmed, zero stock deduction)
   - Case 4: Customer Cancels Payment
   - Case 5: Network Interruption during verification + Webhook (`payment.captured`) recovery
   - Case 6: Duplicate Payment Callback idempotency
   - Case 7: Duplicate Webhook (`order.paid`) idempotency (single stock deduction)
   - Case 8: Invalid Callback Signature (`400`) & Invalid Webhook Signature (`401`)
   - Case 9: Incorrect / Manipulated Payment Amount (`400`)
   - Case 10: Payment Retry after cancellation
   - Case 11: Order Confirmation & notification logging
   - Case 12: Inventory Update idempotency across callback + webhook
   - Case 13: Return request no auto-refund, Analyst RBAC `403`, Super Admin refund via Razorpay API + duplicate refund guard
   - Case 14: Cash on Delivery (COD) checkout + Admin `mark_cod_paid`
   - Case 15: Customer Payment History (`/payments`) + Admin Payment Search, Filter, CSV export, and PDF export

---

## 2. Razorpay Sandbox Manual QA (Live Test Keys)
When testing with real `rzp_test_...` keys in `.env`:
1. Start the server: `.\.venv\Scripts\python.exe run.py`
2. Add items to cart, proceed to `/checkout`, select **Razorpay Secure Checkout**.
3. Click **Pay ₹... with Razorpay** to open the Razorpay Checkout popup.
4. Test **UPI (`success@razorpay` / `failure@razorpay`)** and **Test Cards** provided in Razorpay's official test mode docs.
5. Never use real customer bank accounts or live cards while `PAYMENT_MODE=test`.
