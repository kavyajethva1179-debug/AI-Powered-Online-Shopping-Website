import pytest

from app import create_app
from app.extensions import db
from scripts.seed_db import seed_database


@pytest.fixture()
def app():
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        seed_database()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def auth_client(client):
    client.post(
        "/login",
        data={"email": "customer@nexacart.demo", "password": "Customer@123"},
        follow_redirects=True,
    )
    return client


@pytest.fixture()
def admin_client(client):
    client.post(
        "/admin/login",
        data={"identifier": "admin@nexacart.demo", "password": "Admin@123"},
        follow_redirects=True,
    )
    return client
