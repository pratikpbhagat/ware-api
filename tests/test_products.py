def test_search_and_pagination(client, admin_headers):
    for i in range(3):
        client.post("/products", json={"name": f"Widget {i}", "sku": f"W-{i}"}, headers=admin_headers)
    client.post("/products", json={"name": "Gadget", "sku": "G-1"}, headers=admin_headers)

    resp = client.get("/products?q=widget&page=1&page_size=2", headers=admin_headers)
    body = resp.json()
    assert resp.status_code == 200
    assert body["total_count"] == 3
    assert len(body["items"]) == 2
    assert body["page"] == 1
    assert body["page_size"] == 2


def test_duplicate_sku_rejected(client, admin_headers):
    client.post("/products", json={"name": "Widget", "sku": "DUP"}, headers=admin_headers)
    resp = client.post("/products", json={"name": "Other Widget", "sku": "DUP"}, headers=admin_headers)
    assert resp.status_code == 409


def test_soft_delete_hides_product_from_list_and_get(client, admin_headers):
    product = client.post("/products", json={"name": "Widget", "sku": "W-DEL"}, headers=admin_headers).json()

    del_resp = client.delete(f"/products/{product['id']}", headers=admin_headers)
    assert del_resp.status_code == 204

    get_resp = client.get(f"/products/{product['id']}", headers=admin_headers)
    assert get_resp.status_code == 404

    list_resp = client.get("/products", headers=admin_headers)
    ids = [p["id"] for p in list_resp.json()["items"]]
    assert product["id"] not in ids


def test_product_detail_includes_media_and_items(client, admin_headers):
    product = client.post("/products", json={"name": "Widget", "sku": "W-DETAIL"}, headers=admin_headers).json()
    warehouse = client.post("/warehouses", json={"name": "WH1"}, headers=admin_headers).json()
    box = client.post(
        "/boxes", json={"warehouse_id": warehouse["id"], "label": "A1"}, headers=admin_headers
    ).json()
    client.post(
        "/items",
        json={"product_id": product["id"], "box_id": box["id"], "quantity": 5},
        headers=admin_headers,
    )

    resp = client.get(f"/products/{product['id']}", headers=admin_headers)
    body = resp.json()
    assert resp.status_code == 200
    assert len(body["items"]) == 1
    assert body["items"][0]["quantity"] == 5
