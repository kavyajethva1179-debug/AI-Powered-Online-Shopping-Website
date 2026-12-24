from app.models import User


def test_register_and_password_hashing(client, app):
    res = client.post(
        "/register",
        data={
            "full_name": "Elena Tester",
            "email": "elena.test@example.com",
            "phone": "+1-555-222-3333",
            "password": "Password@99",
            "confirm_password": "Password@99",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert b"Welcome to NexaCart" in res.data

    with app.app_context():
        u = User.query.filter_by(email="elena.test@example.com").first()
        assert u is not None
        assert u.password_hash != "Password@99"
        assert u.check_password("Password@99")


def test_login_invalid_and_valid(client):
    bad = client.post(
        "/login",
        data={"email": "customer@nexacart.demo", "password": "WrongPassword1"},
        follow_redirects=True,
    )
    assert b"Invalid email or password" in bad.data

    ok = client.post(
        "/login",
        data={"email": "customer@nexacart.demo", "password": "Customer@123"},
        follow_redirects=True,
    )
    assert ok.status_code == 200
    assert b"Welcome back" in ok.data


def test_forgot_and_reset_password_flow(client, app):
    res = client.post(
        "/forgot-password",
        data={"email": "customer@nexacart.demo"},
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert b"Open Reset Password Page" in res.data

    # Extract demo reset URL from response
    html = res.data.decode("utf-8")
    marker = "/reset-password/"
    start = html.index(marker)
    end = html.index('"', start)
    reset_path = html[start:end]

    res2 = client.post(
        reset_path,
        data={"password": "NewStrong@123", "confirm_password": "NewStrong@123"},
        follow_redirects=True,
    )
    assert res2.status_code == 200
    assert b"Your password has been updated" in res2.data

    # Verify login works with new password
    res3 = client.post(
        "/login",
        data={"email": "customer@nexacart.demo", "password": "NewStrong@123"},
        follow_redirects=True,
    )
    assert b"Welcome back" in res3.data


def test_login_auto_creates_new_email_and_verifies_password_thereafter(client, app):
    # Signing in with a brand-new email creates an account and signs in immediately
    res = client.post(
        "/login",
        data={"email": "kavya.jethva@example.com", "password": "mypassword123"},
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert b"Your account has been created and signed in" in res.data

    with app.app_context():
        u = User.query.filter_by(email="kavya.jethva@example.com").first()
        assert u is not None
        assert u.full_name == "Kavya Jethva"
        assert u.check_password("mypassword123")

    # Sign out and verify wrong password is rejected for this now-existing account
    client.post("/logout", follow_redirects=True)
    bad = client.post(
        "/login",
        data={"email": "kavya.jethva@example.com", "password": "wrongpassword"},
        follow_redirects=True,
    )
    assert b"Invalid email or password" in bad.data
