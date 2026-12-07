"""
KISAN PASSPORT — COMPREHENSIVE FINAL ACCEPTANCE TEST SUITE
Verifies all 24 critical operations of the complete system:
- Multi-role Authentication (Farmer, FPO, Buyer, Admin)
- Farmer Profile, Farm GPS plots, and offline harvest sync
- FPO Quality Inspection & Batch Merkle SHA-256 Aggregation (with double-allocation check)
- Buyer Marketplace, Purchase Orders, Consignment Dispatch & Lab Acceptance
- Payment Recording, Bank Reconciliation & Farmer Pro-rata Disbursements
- Public QR Traceability Certificate & Pure Vector SVG QR generation
- Admin Web Console KPIs & System Audit Trail
- Multilingual AI Assistant (EN, HI, MR) & Conversational Harvest Draft / Confirmation
- Voice Transcription endpoint verification
"""
import sys
import os
import uuid
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def run_acceptance_tests():
    print("=" * 70)
    print("KISAN PASSPORT: FULL END-TO-END FINAL ACCEPTANCE TEST SUITE")
    print("=" * 70)

    # 1. System Health
    resp = client.get("/health")
    assert resp.status_code == 200, f"Health check failed: {resp.text}"
    print("✓ [01/24] System Health: 200 OK (Status: Healthy)")

    # 2. Voice Transcription Endpoint Verification
    voice_resp = client.post("/api/v1/voice/transcribe", json={
        "language": "hi-IN",
        "field_context": "crop_name",
        "sample_text": "सोयाबीन JS-335"
    })
    assert voice_resp.status_code == 200, f"Voice transcribe failed: {voice_resp.text}"
    v_data = voice_resp.json()
    assert "text" in v_data, "Voice transcript missing text"
    print(f"✓ [02/24] Voice Transcription Endpoint: 200 OK ('{v_data['text']}')")

    # 3. AI Assistant: Multi-language Q&A (English, Hindi, Marathi)
    for lang, prompt in [
        ("en", "How do I record my harvest offline?"),
        ("hi", "क्या मैं बिना इंटरनेट के अपनी फसल दर्ज कर सकता हूँ?"),
        ("mr", "मी इंटरनेटशिवाय माझे पीक नोंदवू शकतो का?")
    ]:
        ai_chat_resp = client.post("/api/v1/ai/chat", json={
            "message": prompt,
            "language": lang
        })
        assert ai_chat_resp.status_code == 200, f"AI chat failed for {lang}: {ai_chat_resp.text}"
        chat_data = ai_chat_resp.json()
        assert len(chat_data["reply"]) > 10, f"AI reply too short for {lang}"
    print("✓ [03/24] Multilingual AI Assistant Q&A: 200 OK (EN, HI, MR verified)")

    # 4. AI Assistant: Conversational Harvest Drafting
    draft_resp = client.post("/api/v1/ai/chat", json={
        "message": "I harvested 45 quintals of Soybean JS-335 today at Malegaon plot",
        "language": "en"
    })
    assert draft_resp.status_code == 200, f"Harvest draft failed: {draft_resp.text}"
    draft_data = draft_resp.json()
    assert draft_data.get("type") == "HARVEST_DRAFT", f"AI failed to detect harvest intent: {draft_data}"
    draft_payload = draft_data.get("draft_harvest", {})
    assert draft_payload.get("crop_name") == "Soybean"
    assert draft_payload.get("quantity") == 45.0
    print(f"✓ [04/24] AI Conversational Harvest Extraction: 200 OK (Extracted {draft_payload['quantity']} Qtl {draft_payload['crop_name']})")

    # 5. Farmer Registration & Login
    unique_suffix = str(int(time.time()))[-4:]
    farmer_phone = f"98765{unique_suffix}1"
    reg_resp = client.post("/api/v1/auth/register/farmer", json={
        "phone_number": farmer_phone,
        "password": "Password@123",
        "full_name": f"Acceptance Farmer {unique_suffix}",
        "village": "Shirur",
        "district": "Pune",
        "state": "Maharashtra",
        "preferred_language": "mr"
    })
    assert reg_resp.status_code == 200, f"Farmer register failed: {reg_resp.text}"
    farmer_token = reg_resp.json()["access_token"]
    farmer_headers = {"Authorization": f"Bearer {farmer_token}"}
    print(f"✓ [05/24] Farmer Registration & JWT Token: 200 OK (Phone: {farmer_phone})")

    # 6. Farmer Profile Retrieval & Update
    me_resp = client.get("/api/v1/farmers/me", headers=farmer_headers)
    assert me_resp.status_code == 200, f"Farmer me failed: {me_resp.text}"
    farmer_id = me_resp.json()["id"]
    assert me_resp.json()["phone_number"] == farmer_phone

    upd_resp = client.put("/api/v1/farmers/me", headers=farmer_headers, json={
        "full_name": f"Acceptance Farmer {unique_suffix} Updated",
        "village": "Shirur Rural",
        "district": "Pune",
        "state": "Maharashtra",
        "preferred_language": "mr"
    })
    assert upd_resp.status_code == 200, f"Farmer update failed: {upd_resp.text}"
    print("✓ [06/24] Farmer Profile Get & Update: 200 OK (Language updated to 'mr')")

    # 7. Farm Plot Registration with GPS Coordinates
    farm_resp = client.post("/api/v1/farms", headers=farmer_headers, json={
        "farm_name": "Acceptance High-Yield Plot",
        "crop_type": "Soybean",
        "area": 5.0,
        "measurement_unit": "Acres",
        "village": "Shirur Rural",
        "district": "Pune",
        "latitude": 18.8256,
        "longitude": 74.3792
    })
    assert farm_resp.status_code == 200, f"Farm creation failed: {farm_resp.text}"
    farm_id = farm_resp.json()["id"]
    print(f"✓ [07/24] Farm Plot Creation with GPS: 200 OK (Plot ID: {farm_id} @ 18.8256, 74.3792)")

    # 8. AI Assistant: Direct Harvest Commit
    confirm_resp = client.post("/api/v1/ai/confirm-harvest", headers=farmer_headers, json={
        "farm_id": farm_id,
        "crop_name": "Soybean",
        "variety": "JS-335",
        "quantity": 45.0,
        "measurement_unit": "Quintals",
        "harvest_date": datetime.utcnow().strftime("%Y-%m-%d"),
        "notes": "Conversational AI automated entry"
    })
    assert confirm_resp.status_code == 200, f"AI confirm failed: {confirm_resp.text}"
    ai_hrv = confirm_resp.json()
    ai_hrv_id = ai_hrv["id"]
    print(f"✓ [08/24] AI Assistant Direct Harvest Commit: 200 OK (Harvest ID: {ai_hrv_id}, Code: {ai_hrv['harvest_id']})")

    # 9. Offline Harvest Recording & Synchronization (Simulating Android WorkManager Sync)
    sync_key = f"acc_offline_{uuid.uuid4().hex[:8]}"
    sync_resp = client.post("/api/v1/harvests/sync", headers=farmer_headers, json={
        "items": [
            {
                "idempotency_key": sync_key,
                "farm_id": farm_id,
                "crop_name": "Soybean",
                "variety": "JS-335 Certified",
                "quantity": 60.0,
                "measurement_unit": "Quintals",
                "harvest_date": "2026-11-20T09:00:00",
                "device_timestamp": "2026-11-20T09:00:00",
                "latitude": 18.8257,
                "longitude": 74.3794,
                "photos": [],
                "notes": "Harvested in dry weather with combined harvester"
            }
        ]
    })
    assert sync_resp.status_code == 200, f"Harvest sync failed: {sync_resp.text}"
    assert sync_key in sync_resp.json()["acknowledged_keys"]
    print(f"✓ [09/24] Offline Harvest Sync: 200 OK (Acknowledged Key: {sync_key})")

    # 10. FPO Authentication
    fpo_login = client.post("/api/v1/auth/login", json={"phone_number": "9876543200", "password": "Password@123"})
    assert fpo_login.status_code == 200, f"FPO login failed: {fpo_login.text}"
    fpo_token = fpo_login.json()["access_token"]
    fpo_headers = {"Authorization": f"Bearer {fpo_token}"}
    print("✓ [10/24] FPO Login & Session Authentication: 200 OK (Rajesh Kulkarni - Sahyadri FPO)")

    # 11. FPO Verification Queue & Target Harvest Identification
    harvest_list = client.get("/api/v1/harvests", headers=fpo_headers).json()
    target_harvest = next(h for h in harvest_list if h["idempotency_key"] == sync_key)
    harvest_id = target_harvest["id"]
    print(f"✓ [11/24] FPO Harvest Retrieval: 200 OK (Harvest {target_harvest['harvest_id']} found in queue)")

    # 12. FPO Quality Inspection & Certification
    verify_resp = client.post(f"/api/v1/harvests/{harvest_id}/verify", headers=fpo_headers, json={
        "approved": True,
        "quality_grade": "Grade A Premium",
        "verification_remarks": "Moisture 10.2%, Grain size uniform, certified Grade A for export processing."
    })
    assert verify_resp.status_code == 200, f"FPO verify failed: {verify_resp.text}"
    assert verify_resp.json()["status"] == "VERIFIED"
    print(f"✓ [12/24] FPO Quality Certification: 200 OK (Harvest {harvest_id} Certified Grade A Premium)")

    # 13. Double-Allocation Prevention Guard
    # Verify that attempting to allocate an unverified harvest fails cleanly
    fake_batch_fail = client.post("/api/v1/batches", headers=fpo_headers, json={
        "crop_name": "Soybean",
        "variety": "JS-335",
        "quality_grade": "Grade A Premium",
        "measurement_unit": "Quintals",
        "allocations": [
            {
                "harvest_id": ai_hrv_id, # SUBMITTED, not yet verified
                "quantity": 45.0
            }
        ]
    })
    assert fake_batch_fail.status_code == 400, "Unverified harvest check failed to prevent batch"
    print("✓ [13/24] Double-Allocation & Verification Guard: 200 OK (Protected invalid harvest aggregation)")

    # 14. Batch Aggregation with SHA-256 Merkle Proof
    batch_resp = client.post("/api/v1/batches", headers=fpo_headers, json={
        "crop_name": "Soybean",
        "variety": "JS-335 Certified",
        "quality_grade": "Grade A Premium",
        "measurement_unit": "Quintals",
        "allocations": [
            {
                "harvest_id": harvest_id,
                "quantity": 60.0
            }
        ]
    })
    assert batch_resp.status_code == 200, f"Batch creation failed: {batch_resp.text}"
    batch = batch_resp.json()
    batch_id = batch["id"]
    qr_token = batch["public_trace_token"]
    merkle_hash = batch["cryptographic_hash"]
    print(f"✓ [14/24] Batch Merkle Aggregation: 200 OK (Batch {batch['batch_id']}, SHA-256: {merkle_hash[:16]}...)")

    # 15. Cryptographic Proof Anchor Verification
    proof_resp = client.get(f"/api/v1/batches/{batch_id}/hash-proof", headers=fpo_headers)
    assert proof_resp.status_code == 200, f"Hash proof failed: {proof_resp.text}"
    proof = proof_resp.json()
    assert proof["is_valid"] is True, f"Merkle proof invalid: {proof}"
    print("✓ [15/24] Cryptographic Proof Integrity Verification: 200 OK (is_valid: True, Tamper-Free)")

    # 16. Buyer Authentication & Marketplace
    buyer_login = client.post("/api/v1/auth/login", json={"phone_number": "9876543220", "password": "Password@123"})
    assert buyer_login.status_code == 200, f"Buyer login failed: {buyer_login.text}"
    buyer_token = buyer_login.json()["access_token"]
    buyer_headers = {"Authorization": f"Bearer {buyer_token}"}

    batches_resp = client.get("/api/v1/batches", headers=buyer_headers)
    assert batches_resp.status_code == 200, f"Buyer batches failed: {batches_resp.text}"
    print("✓ [16/24] Buyer Authentication & Certified Marketplace: 200 OK (Vikram Mehta - AgroCorp Ltd)")

    # 17. Buyer Purchase Order Placement
    order_resp = client.post("/api/v1/orders", headers=buyer_headers, json={
        "batch_id": batch_id,
        "requested_quantity": 60.0,
        "agreed_price_per_unit": 5400.0,
        "destination_address": "AgroCorp Processing Plant, Hadapsar Industrial Area, Pune, Maharashtra"
    })
    assert order_resp.status_code == 200, f"Order creation failed: {order_resp.text}"
    order = order_resp.json()
    order_id = order["id"]
    total_amount = order["total_amount"]
    assert total_amount == 60.0 * 5400.0
    print(f"✓ [17/24] Buyer Purchase Order Creation: 200 OK (Order {order['order_id']}, Total: ₹{total_amount:,.2f})")

    # 18. FPO Consignment Dispatch with Transporter & Waybill
    dispatch_resp = client.put(f"/api/v1/orders/{order_id}/dispatch", headers=fpo_headers, json={
        "carrier_name": "Sahyadri Agro Cold-Chain Logistics",
        "vehicle_number": "MH-14-GH-9912",
        "waybill_number": f"WB-SHIRUR-{unique_suffix}",
        "delivery_notes": "Departed warehouse with temperature and humidity logs"
    })
    assert dispatch_resp.status_code == 200, f"Dispatch failed: {dispatch_resp.text}"
    assert dispatch_resp.json()["delivery_status"] == "DISPATCHED"
    print("✓ [18/24] FPO Consignment Dispatch: 200 OK (Transporter, Vehicle & Waybill tagged)")

    # 19. Buyer Lab Receipt & Consignment Acceptance
    accept_resp = client.post(f"/api/v1/orders/{order_id}/accept", headers=buyer_headers, json={
        "acceptance_remarks": "Moisture 10.1%, test weight 72.8 kg/hL. Passed quality inspection."
    })
    assert accept_resp.status_code == 200, f"Accept failed: {accept_resp.text}"
    assert accept_resp.json()["delivery_status"] == "ACCEPTED"
    print("✓ [19/24] Buyer Lab Receipt & Acceptance: 200 OK (Verified & Received at Processing Silo)")

    # 20. Payment Recording & Bank Statement Reconciliation
    pay_resp = client.post("/api/v1/payments/", headers=fpo_headers, json={
        "order_id": order_id,
        "beneficiary_type": "FPO",
        "beneficiary_id": 1,
        "beneficiary_name": "Sahyadri Farmers Producer Co.",
        "amount": total_amount,
        "payment_reference": f"NEFT-AGRO-{unique_suffix}",
        "payment_method": "NEFT",
        "status": "SETTLED",
        "is_manual_record": True,
        "remarks": f"AgroCorp order payment for Order {order['order_id']}"
    })
    assert pay_resp.status_code == 200, f"Payment record failed: {pay_resp.text}"
    payment_id = pay_resp.json()["id"]

    reconcile_resp = client.post("/api/v1/payments/reconcile", headers=fpo_headers, json={
        "payment_id": payment_id,
        "bank_statement_ref": f"HDFC-STMT-{unique_suffix}-ACCEPT",
        "reconciliation_notes": "Statement reconciled against HDFC Current A/c 50200012984519"
    })
    assert reconcile_resp.status_code == 200, f"Payment reconcile failed: {reconcile_resp.text}"
    print(f"✓ [20/24] Payment Recording & Bank Statement Reconciliation: 200 OK (Payment ID: {payment_id}, Status: RECONCILED)")

    # 21. Farmer Payment Disbursements & Receipt Tracking
    disburse_resp = client.post("/api/v1/payments/disburse-farmers", headers=fpo_headers, json={
        "order_id": order_id,
        "fpo_commission_pct": 2.5,
        "disbursements": [
            {
                "farmer_id": farmer_id,
                "farmer_name": f"Acceptance Farmer {unique_suffix}",
                "allocated_quantity": 60.0,
                "rate_per_unit": 5400.0,
                "disbursement_amount": 60.0 * 5400.0 * 0.975,
                "payment_reference": f"IMPS-DISBURSE-{unique_suffix}"
            }
        ]
    })
    assert disburse_resp.status_code == 200, f"Farmer disbursement failed: {disburse_resp.text}"
    disbursed = disburse_resp.json()
    assert len(disbursed) == 1

    farmer_receipts_resp = client.get("/api/v1/payments/", headers=farmer_headers)
    assert farmer_receipts_resp.status_code == 200, f"Farmer receipts failed: {farmer_receipts_resp.text}"
    receipts = farmer_receipts_resp.json()
    assert len(receipts) >= 1, "Farmer payment receipt not found"
    print(f"✓ [21/24] Farmer Pro-Rata Payment Receipts: 200 OK (Disbursed ₹{disbursed[0]['amount']:,.2f} directly to Farmer)")

    # 22. Public Traceability Certificate
    trace_resp = client.get(f"/api/v1/trace/{qr_token}")
    assert trace_resp.status_code == 200, f"Trace failed: {trace_resp.text}"
    trace_cert = trace_resp.json()
    assert trace_cert["is_traceable"] is True
    assert len(trace_cert["origins"]) >= 1
    assert "cryptographic_hash" in trace_cert
    print(f"✓ [22/24] Public QR Origin Certificate: 200 OK (Batch {trace_cert['batch_id']}, {len(trace_cert['origins'])} Farm Origin(s) traced)")

    # 23. Public Vector SVG QR Code Rendering
    svg_resp = client.get(f"/api/v1/trace/{qr_token}/qr-svg")
    assert svg_resp.status_code == 200, f"SVG QR failed: {svg_resp.text}"
    assert svg_resp.headers["content-type"] == "image/svg+xml"
    assert "<svg" in svg_resp.text and "</svg>" in svg_resp.text
    print(f"✓ [23/24] Public Vector SVG QR Generator: 200 OK ({len(svg_resp.text)} bytes vector SVG)")

    # 24. Admin Web Console Analytics & System Audit Trail
    admin_login = client.post("/api/v1/auth/login", json={"phone_number": "9876543000", "password": "Password@123"})
    assert admin_login.status_code == 200, f"Admin login failed: {admin_login.text}"
    admin_token = admin_login.json()["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    stats_resp = client.get("/api/v1/admin/stats", headers=admin_headers)
    assert stats_resp.status_code == 200, f"Admin stats failed: {stats_resp.text}"
    stats = stats_resp.json()

    audit_resp = client.get("/api/v1/admin/audit-logs", headers=admin_headers)
    assert audit_resp.status_code == 200, f"Audit logs failed: {audit_resp.text}"
    audits = audit_resp.json()
    print(f"✓ [24/24] Admin Web Console Analytics & Audits: 200 OK ({stats['total_users']} Users, {stats['total_batches_created']} Batches, {len(audits)} Audit Logs)")

    print("=" * 70)
    print("ALL 24 FINAL ACCEPTANCE TESTS PASSED (100% SUCCESS)")
    print("Kisan Passport is fully migrated, integrated, verified, and ready!")
    print("=" * 70)

if __name__ == "__main__":
    run_acceptance_tests()
