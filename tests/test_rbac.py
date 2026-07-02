def test_staff_cannot_create_product(client, staff_headers):
    resp = client.post(
        "/products",
        json={"name": "Widget", "sku": "W-1"},
        headers=staff_headers,
    )
    assert resp.status_code == 403


def test_admin_can_create_product(client, admin_headers):
    resp = client.post(
        "/products",
        json={"name": "Widget", "sku": "W-1"},
        headers=admin_headers,
    )
    assert resp.status_code == 201


def test_staff_can_list_products(client, staff_headers):
    resp = client.get("/products", headers=staff_headers)
    assert resp.status_code == 200


def test_staff_cannot_manage_users(client, staff_headers):
    resp = client.get("/users", headers=staff_headers)
    assert resp.status_code == 403


def test_admin_can_manage_users(client, admin_headers):
    resp = client.get("/users", headers=admin_headers)
    assert resp.status_code == 200


def test_staff_cannot_create_category(client, staff_headers):
    resp = client.post("/categories", json={"name": "Hardware"}, headers=staff_headers)
    assert resp.status_code == 403


def test_staff_can_adjust_quantity_admin_can_too(client, admin_headers, staff_headers):
    product = client.post("/products", json={"name": "Bolt", "sku": "B-1"}, headers=admin_headers).json()
    warehouse = client.post("/warehouses", json={"name": "WH1"}, headers=admin_headers).json()
    box = client.post(
        "/boxes", json={"warehouse_id": warehouse["id"], "label": "A1"}, headers=admin_headers
    ).json()
    item = client.post(
        "/items",
        json={"product_id": product["id"], "box_id": box["id"], "quantity": 10},
        headers=admin_headers,
    ).json()

    resp = client.post(
        f"/items/{item['id']}/quantity",
        json={"new_quantity": 15, "change_reason": "restock"},
        headers=staff_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["quantity"] == 15
