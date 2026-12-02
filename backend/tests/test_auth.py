"""Authentication, token refresh, password reset, and Google OAuth tests."""
from types import SimpleNamespace

from backend.models.token import PasswordResetToken, VerificationToken


def test_register_verify_login_and_refresh(client, db_session):
    # Register
    reg_resp = client.post(
        "/api/auth/register",
        json={
            "username": "kasun",
            "email": "kasun@example.com",
            "full_name": "Kasun Perera",
            "password": "Password1!",
        },
    )
    assert reg_resp.status_code == 201
    assert reg_resp.json()["success"] is True

    # Duplicate username/email -> 409
    dup_resp = client.post(
        "/api/auth/register",
        json={
            "username": "kasun",
            "email": "kasun@example.com",
            "password": "Password1!",
        },
    )
    assert dup_resp.status_code == 409

    # Login before email verification -> 403
    unverified_login = client.post(
        "/api/auth/login",
        json={"username_or_email": "kasun", "password": "Password1!"},
    )
    assert unverified_login.status_code == 403

    # Verify email
    v_token = db_session.query(VerificationToken).first()
    assert v_token is not None
    verify_resp = client.post(f"/api/auth/verify-email?token={v_token.token}")
    assert verify_resp.status_code == 200
    verify_data = verify_resp.json()
    assert verify_data["user"]["username"] == "kasun"
    assert verify_data["user"]["is_verified"] is True
    assert verify_data["user"]["role"] == "student"

    # Login by email
    login_resp = client.post(
        "/api/auth/login",
        json={"username_or_email": "kasun@example.com", "password": "Password1!"},
    )
    assert login_resp.status_code == 200
    tokens = login_resp.json()

    # /auth/me
    me_resp = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
    )
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == "kasun@example.com"

    # Refresh token via JSON body returns new tokens AND user
    refresh_resp = client.post(
        "/api/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert refresh_resp.status_code == 200
    refreshed = refresh_resp.json()
    assert refreshed["access_token"]
    assert refreshed["refresh_token"]
    assert refreshed["user"]["username"] == "kasun"


def test_forgot_and_reset_password_flow(client, db_session, create_user):
    create_user(username="nimali", email="nimali@example.com", password="OldPassword1!")

    forgot_resp = client.post(
        "/api/auth/forgot-password",
        json={"email": "nimali@example.com"},
    )
    assert forgot_resp.status_code == 200

    reset_token = db_session.query(PasswordResetToken).first()
    assert reset_token is not None

    # Weak password rejected
    weak_resp = client.post(
        "/api/auth/reset-password",
        json={"token": reset_token.token, "new_password": "weak"},
    )
    assert weak_resp.status_code == 422

    # Valid reset
    reset_resp = client.post(
        "/api/auth/reset-password",
        json={"token": reset_token.token, "new_password": "NewPassword1!"},
    )
    assert reset_resp.status_code == 200

    # Token cannot be reused
    reuse_resp = client.post(
        "/api/auth/reset-password",
        json={"token": reset_token.token, "new_password": "AnotherPass1!"},
    )
    assert reuse_resp.status_code == 400

    # Login succeeds with new password
    login_resp = client.post(
        "/api/auth/login",
        json={"username_or_email": "nimali", "password": "NewPassword1!"},
    )
    assert login_resp.status_code == 200


def test_google_oauth_callback(client, monkeypatch):
    from backend.core.config import settings

    monkeypatch.setattr(settings, "google_oauth_client_id", "test-client-id")
    monkeypatch.setattr(settings, "google_oauth_client_secret", "test-client-secret")

    def fake_post(url, data=None, timeout=15):
        return SimpleNamespace(
            status_code=200,
            headers={"content-type": "application/json"},
            json=lambda: {"access_token": "google-access-token"},
            text="{}",
        )

    def fake_get(url, headers=None, timeout=15):
        return SimpleNamespace(
            status_code=200,
            json=lambda: {
                "id": "g-12345",
                "email": "google.student@example.com",
                "name": "Google Student",
            },
            text="{}",
        )

    monkeypatch.setattr("backend.routes.auth.requests.post", fake_post)
    monkeypatch.setattr("backend.routes.auth.requests.get", fake_get)

    resp = client.post("/api/auth/google/callback", json={"code": "auth-code-123"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["user"]["email"] == "google.student@example.com"
    assert body["user"]["is_verified"] is True
    assert body["access_token"]
