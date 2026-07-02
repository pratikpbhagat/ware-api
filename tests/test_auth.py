def test_login_success(client, admin_user):
    resp = client.post("/auth/login", json={"email": "admin@example.com", "password": "adminpass123"})
    assert resp.status_code == 200
    body = resp.json()
    assert "access_token" in body
    assert "refresh_token" in body
    assert body["token_type"] == "bearer"


def test_login_wrong_password(client, admin_user):
    resp = client.post("/auth/login", json={"email": "admin@example.com", "password": "wrong"})
    assert resp.status_code == 401


def test_login_unknown_user(client):
    resp = client.post("/auth/login", json={"email": "nobody@example.com", "password": "whatever"})
    assert resp.status_code == 401


def test_protected_route_requires_token(client):
    resp = client.get("/products")
    assert resp.status_code == 401


def test_refresh_token_issues_new_access_token(client, admin_user):
    login_resp = client.post("/auth/login", json={"email": "admin@example.com", "password": "adminpass123"})
    refresh_token = login_resp.json()["refresh_token"]

    resp = client.post("/auth/refresh", json={"refresh_token": refresh_token})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_refresh_rejects_access_token(client, admin_headers, admin_token):
    resp = client.post("/auth/refresh", json={"refresh_token": admin_token})
    assert resp.status_code == 401
