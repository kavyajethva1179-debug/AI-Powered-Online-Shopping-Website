# Production Deployment Guide — NexaCart

This guide covers deploying **NexaCart** (Python Flask + MySQL 8.0 + optional standalone PHP 8.2 Razorpay APIs) in a production HTTPS environment.

---

## 1. Environment Variables
Create a server-only `.env` file (or configure platform environment secrets) based on `.env.example`:
- `FLASK_ENV=production`
- `FLASK_DEBUG=0`
- `SECRET_KEY=<64-char random cryptographic key>`
- `DATABASE_URL=mysql+pymysql://<user>:<password>@<host>:3306/nexacart?charset=utf8mb4`
- `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DB`, `MYSQL_USER`, `MYSQL_PASSWORD` (also read by `php_api/config.php`)
- `USE_SQLITE_FALLBACK=0`
- `SESSION_COOKIE_SECURE=1` (requires HTTPS)
- `CURRENCY=INR`
- `CURRENCY_SYMBOL=₹`
- `PAYMENT_MODE=test` (switch to `live` only after completing [LIVE_PAYMENT_ACTIVATION.md](file:///e:/fs%20new%20projext/LIVE_PAYMENT_ACTIVATION.md))
- `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`, `RAZORPAY_WEBHOOK_SECRET`
- `MAIL_ENABLED=1` and SMTP credentials for order & refund email notifications
- `GEMINI_API_KEY=<key>` (optional; activates live Gemini AI responses)

Never commit `.env` or expose `RAZORPAY_KEY_SECRET`, `RAZORPAY_WEBHOOK_SECRET`, or database passwords in JavaScript or public files.

---

## 2. Database Backup, Schema & Migration (MySQL 8.0)

### Fresh Database Setup
```bash
mysql -h <db-host> -u <db-user> -p < database/schema.sql
mysql -h <db-host> -u <db-user> -p < database/seed.sql
```

### Upgrading an Existing Database (With Pre-Migration Backup)
Always take a full dump before running migrations:
```bash
mysqldump -h <db-host> -u <db-user> -p --single-transaction --routines --triggers nexacart > backup_before_razorpay.sql
mysql -h <db-host> -u <db-user> -p nexacart < database/migrations/001_razorpay_integration.sql
```
See [database/BACKUP_AND_ROLLBACK.md](file:///e:/fs%20new%20projext/database/BACKUP_AND_ROLLBACK.md) for verification queries and rollback instructions (`database/migrations/rollback_001_razorpay.sql`).

---

## 3. Running with Gunicorn + Nginx + HTTPS (VPS / Linux Server)
1. Install Python dependencies inside `.venv`:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Start Gunicorn (`wsgi:app`):
   ```bash
   gunicorn --bind 127.0.0.1:8000 --workers 4 --threads 2 --access-logfile logs/access.log --error-logfile logs/error.log wsgi:app
   ```
3. Configure Nginx reverse proxy with Let's Encrypt SSL (`certbot --nginx -d yourdomain.com`):
   - Proxy `/` to `http://127.0.0.1:8000` with `X-Forwarded-Proto $scheme`, `X-Forwarded-For $proxy_add_x_forwarded_for`, and `X-Forwarded-Host $host`.
   - If also serving `php_api/*.php` via PHP-FPM 8.2+, route `location /php_api/` to `php8.2-fpm.sock` (`fastcgi_pass`).
4. Set secure file permissions on Linux:
   ```bash
   chmod 600 .env
   chmod 750 logs instance
   ```

---

## 4. Docker Compose / Cloud Platforms (Render, Railway)
- **Docker Compose**:
  ```bash
  docker compose up -d --build
  ```
- **Procfile** start command:
  ```
  gunicorn --bind 0.0.0.0:$PORT --workers 4 --threads 2 wsgi:app
  ```
- Configure webhook URL in Razorpay Dashboard pointing to `https://<your-domain>/api/razorpay/webhook`.

---

## 5. Production Validation Checklist
- [ ] HTTPS certificate valid (`https://...` redirects from `http://`)
- [ ] `FLASK_DEBUG=0` and `/health` returns `200 OK`
- [ ] Webhook signature verification rejects invalid signatures with `401`
- [ ] Logs rotate properly in `logs/nexacart.log`
- [ ] Mobile viewport (375px) & desktop responsiveness verified after deploy
