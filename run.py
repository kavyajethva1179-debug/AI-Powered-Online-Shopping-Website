import os
from dotenv import load_dotenv

load_dotenv()

from app import create_app
from app.extensions import db
from scripts.seed_db import seed_database

app = create_app()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        seed_database()

    host = os.getenv("FLASK_HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "0").strip().lower() in ("1", "true", "yes")
    app.run(host=host, port=port, debug=debug)
