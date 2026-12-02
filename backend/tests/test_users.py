"""User profile, password change, deactivation, and deletion tests."""


def test_user_profile_and_account_lifecycle(client, auth_headers, create_user):
    create_user(username="otheruser", email="other@example.com", password="StrongPass1!")
    headers = auth_headers(username="amara", email="amara@example.com", password="StrongPass1!")

    # Get profile
    profile_resp = client.get("/api/users/profile", headers=headers)
    assert profile_resp.status_code == 200
    assert profile_resp.json()["username"] == "amara"

    # Update profile conflict
    conflict_resp = client.put(
        "/api/users/profile",
        headers=headers,
        json={"email": "other@example.com", "full_name": "Amara Silva"},
    )
    assert conflict_resp.status_code == 409

    # Update profile success
    update_resp = client.put(
        "/api/users/profile",
        headers=headers,
        json={"email": "amara.new@example.com", "full_name": "Amara Silva"},
    )
    assert update_resp.status_code == 200
    assert update_resp.json()["full_name"] == "Amara Silva"

    # Change password
    cp_resp = client.post(
        "/api/users/change-password",
        headers=headers,
        json={"current_password": "StrongPass1!", "new_password": "BetterPass2!"},
    )
    assert cp_resp.status_code == 200

    # Deactivate account -> subsequent access blocked
    deact_resp = client.post("/api/users/deactivate", headers=headers)
    assert deact_resp.status_code == 200
    blocked_resp = client.get("/api/users/profile", headers=headers)
    assert blocked_resp.status_code == 403


def test_delete_account(client, auth_headers):
    headers = auth_headers(username="deleteme", email="del@example.com")
    del_resp = client.delete("/api/users", headers=headers)
    assert del_resp.status_code == 200

    after_resp = client.get("/api/users/profile", headers=headers)
    assert after_resp.status_code == 401
