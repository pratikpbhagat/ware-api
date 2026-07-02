import pytest

from app.models import AuditLog, Item


def _create_item(client, admin_headers, quantity=10):
    product = client.post("/products", json={"name": "Bolt", "sku": "B-1"}, headers=admin_headers).json()
    warehouse = client.post("/warehouses", json={"name": "WH1"}, headers=admin_headers).json()
    box = client.post(
        "/boxes", json={"warehouse_id": warehouse["id"], "label": "A1"}, headers=admin_headers
    ).json()
    return client.post(
        "/items",
        json={"product_id": product["id"], "box_id": box["id"], "quantity": quantity},
        headers=admin_headers,
    ).json()


def test_quantity_adjustment_writes_audit_row(client, admin_headers):
    item = _create_item(client, admin_headers, quantity=10)

    resp = client.post(
        f"/items/{item['id']}/quantity",
        json={"new_quantity": 25, "change_reason": "restock"},
        headers=admin_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["quantity"] == 25

    audit_resp = client.get(f"/items/{item['id']}/audit", headers=admin_headers)
    assert audit_resp.status_code == 200
    body = audit_resp.json()
    assert body["total_count"] == 1
    entry = body["items"][0]
    assert entry["old_quantity"] == 10
    assert entry["new_quantity"] == 25
    assert entry["change_reason"] == "restock"


def test_audit_history_is_newest_first(client, admin_headers):
    item = _create_item(client, admin_headers, quantity=10)

    for new_qty in (20, 30, 40):
        client.post(
            f"/items/{item['id']}/quantity",
            json={"new_quantity": new_qty},
            headers=admin_headers,
        )

    audit_resp = client.get(f"/items/{item['id']}/audit", headers=admin_headers)
    quantities = [entry["new_quantity"] for entry in audit_resp.json()["items"]]
    assert quantities == [40, 30, 20]


def test_failed_commit_rolls_back_quantity_and_audit_together(client, admin_headers, db_session, monkeypatch):
    item = _create_item(client, admin_headers, quantity=10)

    def _boom():
        raise RuntimeError("simulated DB failure")

    monkeypatch.setattr(db_session, "commit", _boom)

    with pytest.raises(RuntimeError):
        client.post(
            f"/items/{item['id']}/quantity",
            json={"new_quantity": 999, "change_reason": "should not persist"},
            headers=admin_headers,
        )

    monkeypatch.undo()

    db_session.rollback()
    persisted_item = db_session.get(Item, item["id"])
    assert persisted_item.quantity == 10

    audit_count = db_session.query(AuditLog).filter(AuditLog.item_id == item["id"]).count()
    assert audit_count == 0
