# NexaCart — Full-Stack E-Commerce Platform

A complete, production-ready E-Commerce Shopping Website built with **Python Flask**, **SQLAlchemy**, **MySQL 8.0**, **Bootstrap 5**, **Chart.js**, **Sandbox Payment Gateway**, **Email/Notification Integration**, and **AI-Powered Shopping Features**.

## Project Structure

```
├── app/
│   ├── __init__.py          # App factory, security headers, error handlers, context processors
│   ├── config.py            # Environment-driven MySQL/Production/Test configs
│   ├── extensions.py        # SQLAlchemy, CSRFProtect, LoginManager
│   ├── models.py            # 20 relational tables matching database/schema.sql
│   ├── blueprints/          # main, auth, cart, checkout, orders, api, admin
│   ├── utils/               # AI engine, sandbox payment service, email service, SEO, commerce math
│   ├── templates/           # Responsive Bootstrap 5 customer & admin UI
│   └── static/              # CSS, JS, and studio product/hero images
├── database/
│   ├── schema.sql           # Complete MySQL 8.0 DDL (all 17+ tables, FKs, indexes, fulltext)
│   └── seed.sql             # Production MySQL seed dataset
├── scripts/
│   ├── generate_assets.py   # Studio product & category image generator
│   └── seed_db.py           # Cross-database ORM seeder
├── tests/                   # Pytest end-to-end test suite
├── Dockerfile & docker-compose.yml
├── Procfile & wsgi.py
├── DEPLOYMENT.md
└── TESTING.md
```

## Quick Setup (MySQL Primary)

1. **Create and activate a virtual environment**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **Configure MySQL Database**
   ```bash
   mysql -u root -p < database/schema.sql
   mysql -u root -p < database/seed.sql
   ```
   Copy `.env.example` to `.env` and set your `DATABASE_URL` and `SECRET_KEY`.

3. **Zero-Config Local Preview (Optional when MySQL is unavailable locally)**
   Set `USE_SQLITE_FALLBACK=1` in `.env`, then run:
   ```powershell
   .\.venv\Scripts\python.exe run.py
   ```
   Open `http://127.0.0.1:5000`.

## Demo Credentials

- **Customer Account**: `customer@nexacart.demo` / `Customer@123`
- **Admin Console (`/admin/login`)**: `admin@nexacart.demo` (or `admin`) / `Admin@123`
- **Promo Codes**: `WELCOME10` (10% off $25+), `SAVE20` (20% off $150+, max $60), `FLAT25` ($25 off $120+)
- **Sandbox Payment Cards**: Any valid 16-digit card succeeds (e.g. `4242 4242 4242 4242`); ending in `0002` triggers a simulated decline for testing failure/retry flows.
