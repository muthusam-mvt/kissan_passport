import sys
import os

# Set path to backend
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_api():
    print("=" * 60)
    print("FASTAPI TEST CLIENT: ENDPOINT INTEGRATION VERIFICATION")
    print("=" * 60)

    # 1. Health check
    res = client.get("/health")
    assert res.status_code == 200, f"Health check failed: {res.text}"
    print("✓ GET /health: 200 OK")

    # 2. Farmer Registration
    farmer_phone = f"98765{int(os.urandom(2).hex(), 16) % 90000 + 10000}"
    reg_res = client.post("/api/v1/auth/register/farmer", json={
        "phone_number": farmer_phone,
        "password": "Password@123",
        "full_name": "Suresh Shinde",
        "village": "Bhigwan",
        "district": "Pune",
        "state": "Maharashtra",
        "preferred_language": "mr"
    })
    assert reg_res.status_code == 200, f"Farmer registration failed: {reg_res.text}"
    farmer_token = reg_res.json()["access_token"]
    farmer_headers = {"Authorization": f"Bearer {farmer_token}"}
    print(f"✓ POST /api/v1/auth/register/farmer: 200 OK (Farmer token issued for {farmer_phone})")

    # 3. Create Farm
    farm_res = client.post("/api/v1/farms", headers=farmer_headers, json={
        "farm_name": "Shinde Mala Farm",
        "crop_type": "Soybean",
        "area": 5.0,
        "measurement_unit": "Acres",
        "village": "Bhigwan",
        "district": "Pune",
        "latitude": 18.2911,
        "longitude": 74.7645
    })
    assert farm_res.status_code == 200, f"Farm creation failed: {farm_res.text}"
    farm_id = farm_res.json()["id"]
    print(f"✓ POST /api/v1/farms: 200 OK (Farm Plot ID {farm_id} created)")

    # 4. Offline Harvest Sync (Simulating Android WorkManager Sync)
    sync_idempotency_key = f"android_offline_{os.urandom(4).hex()}"
    sync_res = client.post("/api/v1/harvests/sync", headers=farmer_headers, json={
        "items": [
            {
                "idempotency_key": sync_idempotency_key,
                "farm_id": farm_id,
                "crop_name": "Soybean",
                "variety": "JS-335",
                "quantity": 50.0,
                "measurement_unit": "Quintals",
                "harvest_date": "2026-11-19T10:00:00",
                "device_timestamp": "2026-11-19T10:00:00",
                "latitude": 18.2911,
                "longitude": 74.7645,
                "photos": [],
                "notes": "Harvested in morning, sun dried."
            }
        ]
    })
    assert sync_res.status_code == 200, f"Harvest sync failed: {sync_res.text}"
    ack_keys = sync_res.json()["acknowledged_keys"]
    assert sync_idempotency_key in ack_keys
    print(f"✓ POST /api/v1/harvests/sync: 200 OK (Queued sync accepted, Key: {sync_idempotency_key})")

    # 5. FPO Login & Verify Harvest
    fpo_login = client.post("/api/v1/auth/login", json={
        "phone_number": "9876543200",
        "password": "Password@123"
    })
    assert fpo_login.status_code == 200
    fpo_token = fpo_login.json()["access_token"]
    fpo_headers = {"Authorization": f"Bearer {fpo_token}"}
    print("✓ POST /api/v1/auth/login: 200 OK (FPO logged in)")

    # Find internal database ID of the synced harvest
    harvest_list = client.get("/api/v1/harvests", headers=fpo_headers).json()
    target_harvest = next(h for h in harvest_list if h["idempotency_key"] == sync_idempotency_key)
    
    verify_res = client.post(f"/api/v1/harvests/{target_harvest['id']}/verify", headers=fpo_headers, json={
        "approved": True,
        "quality_grade": "Grade A Premium",
        "verification_remarks": "On-site quality check passed. Grain moisture 10.5%."
    })
    assert verify_res.status_code == 200
    print(f"✓ POST /api/v1/harvests/{target_harvest['id']}/verify: 200 OK (Harvest certified Grade A Premium)")

    # 6. Create Traceable Batch
    batch_res = client.post("/api/v1/batches", headers=fpo_headers, json={
        "crop_name": "Soybean",
        "variety": "JS-335 Certified Stock",
        "quality_grade": "Grade A Premium",
        "measurement_unit": "Quintals",
        "allocations": [
            {
                "harvest_id": target_harvest["id"],
                "quantity": 50.0
            }
        ]
    })
    assert batch_res.status_code == 200, f"Batch creation failed: {batch_res.text}"
    batch_data = batch_res.json()
    batch_db_id = batch_data["id"]
    trace_token = batch_data["public_trace_token"]
    print(f"✓ POST /api/v1/batches: 200 OK (Batch {batch_data['batch_id']} created, QR Token: {trace_token})")

    # 7. Check SHA-256 Batch Hash Proof
    hash_res = client.get(f"/api/v1/batches/{batch_db_id}/hash-proof", headers=fpo_headers)
    assert hash_res.status_code == 200
    assert hash_res.json()["is_valid"] is True
    print(f"✓ GET /api/v1/batches/{batch_db_id}/hash-proof: 200 OK (is_valid: True)")

    # 8. Buyer Login & Purchase Order
    buyer_login = client.post("/api/v1/auth/login", json={
        "phone_number": "9876543220",
        "password": "Password@123"
    })
    assert buyer_login.status_code == 200
    buyer_token = buyer_login.json()["access_token"]
    buyer_headers = {"Authorization": f"Bearer {buyer_token}"}
    print("✓ POST /api/v1/auth/login: 200 OK (Buyer logged in)")

    order_res = client.post("/api/v1/orders", headers=buyer_headers, json={
        "batch_id": batch_db_id,
        "requested_quantity": 50.0,
        "agreed_price_per_unit": 4900.0,
        "destination_address": "AgroCorp Processing Silo #2, Daund, Pune"
    })
    assert order_res.status_code == 200, f"Order creation failed: {order_res.text}"
    order_id = order_res.json()["id"]
    print(f"✓ POST /api/v1/orders: 200 OK (Order {order_res.json()['order_id']} created)")

    # 9. FPO Dispatch Consignment
    dispatch_res = client.put(f"/api/v1/orders/{order_id}/dispatch", headers=fpo_headers, json={
        "carrier_name": "Kisan Logistics Freight",
        "vehicle_number": "MH-12-TX-8831",
        "waybill_number": "WB-2026-118831",
        "delivery_notes": "Departed warehouse Indapur"
    })
    assert dispatch_res.status_code == 200
    print(f"✓ PUT /api/v1/orders/{order_id}/dispatch: 200 OK (Dispatched with waybill)")

    # 10. Buyer Delivery Acceptance
    accept_res = client.post(f"/api/v1/orders/{order_id}/accept", headers=buyer_headers, json={
        "acceptance_remarks": "Moisture 10.1%, test weight passed lab assay."
    })
    assert accept_res.status_code == 200
    print(f"✓ POST /api/v1/orders/{order_id}/accept: 200 OK (Accepted by lab inspector)")

    # 11. Public QR Trace Certificate & Vector SVG
    trace_res = client.get(f"/api/v1/trace/{trace_token}")
    assert trace_res.status_code == 200
    cert = trace_res.json()
    assert cert["is_traceable"] is True
    assert len(cert["origins"]) > 0
    print(f"✓ GET /api/v1/trace/{trace_token}: 200 OK (Public origin certificate returned)")

    svg_res = client.get(f"/api/v1/trace/{trace_token}/qr-svg")
    assert svg_res.status_code == 200
    assert svg_res.headers["content-type"] == "image/svg+xml"
    print(f"✓ GET /api/v1/trace/{trace_token}/qr-svg: 200 OK (Vector SVG QR rendered)")

    # 12. Admin Stats & Audit Logs
    admin_login = client.post("/api/v1/auth/login", json={
        "phone_number": "9876543000",
        "password": "Password@123"
    })
    assert admin_login.status_code == 200
    admin_token = admin_login.json()["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    
    stats_res = client.get("/api/v1/admin/stats", headers=admin_headers)
    assert stats_res.status_code == 200
    stats_data = stats_res.json()
    print(f"✓ GET /api/v1/admin/stats: 200 OK ({stats_data['total_batches_created']} Batches, {stats_data['total_purchase_orders']} Orders)")

    audit_res = client.get("/api/v1/admin/audit-logs", headers=admin_headers)
    assert audit_res.status_code == 200
    print(f"✓ GET /api/v1/admin/audit-logs: 200 OK ({len(audit_res.json())} system audit logs verified)")

    print("\n" + "=" * 60)
    print("ALL FASTAPI HTTP INTEGRATION TESTS PASSED (100%)")
    print("=" * 60)

if __name__ == "__main__":
    test_api()
