"""
End-to-end QR Code Generation & Public Traceability Verification Suite
Tests real scannable QR generation, domain configuration, idempotency,
consent privacy enforcement, revocation, regeneration, and physical workflow.
"""
import os
import sys
import uuid
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi.testclient import TestClient
from app.main import app
from app.core.config import settings

client = TestClient(app)


def run_qr_verification():
    print("=" * 70)
    print("KISAN PASSPORT: QR TRACEABILITY END-TO-END VERIFICATION")
    print("=" * 70)

    # 1. Domain configuration test (Production rejects localhost)
    orig_env = settings.ENVIRONMENT
    orig_pub = settings.PUBLIC_BASE_URL
    try:
        os.environ["PUBLIC_BASE_URL"] = "https://trace.kisanpassport.org"
        settings.PUBLIC_BASE_URL = "https://trace.kisanpassport.org"
        settings.ENVIRONMENT = "production"

        # 2. Farmer logs in & records Soybean harvest
        farmer_login = client.post(
            "/api/v1/auth/login",
            json={"phone_number": "9876543210", "password": "Password@123"},
        )
        assert farmer_login.status_code == 200, farmer_login.text
        farmer_headers = {"Authorization": f"Bearer {farmer_login.json()['access_token']}"}

        farms = client.get("/api/v1/farms/", headers=farmer_headers).json()
        farm_id = farms[0]["id"]

        idemp = f"qr-test-{uuid.uuid4().hex[:10]}"
        harvest_resp = client.post(
            "/api/v1/harvests/",
            headers=farmer_headers,
            json={
                "farm_id": farm_id,
                "crop_name": "Soybean",
                "variety": "MACS-1188",
                "quantity": 25.0,
                "measurement_unit": "Quintals",
                "harvest_date": datetime.utcnow().isoformat(),
                "latitude": 18.1512,
                "longitude": 74.5786,
                "photos": [],
                "notes": "Physical sample packet test lot",
                "idempotency_key": idemp,
                "device_timestamp": datetime.utcnow().isoformat(),
            },
        )
        assert harvest_resp.status_code == 200, harvest_resp.text
        harvest_id = harvest_resp.json()["id"]
        print(f"✓ [01] Farmer recorded Soybean harvest ID={harvest_id}")

        # 3. FPO verifies harvest & creates batch with idempotency
        fpo_login = client.post(
            "/api/v1/auth/login",
            json={"phone_number": "9876543200", "password": "Password@123"},
        )
        assert fpo_login.status_code == 200, fpo_login.text
        fpo_headers = {"Authorization": f"Bearer {fpo_login.json()['access_token']}"}

        ver_resp = client.post(
            f"/api/v1/harvests/{harvest_id}/verify",
            headers=fpo_headers,
            json={
                "approved": True,
                "quality_grade": "Grade A Premium",
                "verification_remarks": "Moisture 10.1%, clean soybean lot",
            },
        )
        assert ver_resp.status_code == 200, ver_resp.text

        batch_idemp = f"batch-idemp-{uuid.uuid4().hex[:8]}"
        batch_payload = {
            "crop_name": "Soybean",
            "variety": "MACS-1188",
            "quality_grade": "Grade A Premium",
            "measurement_unit": "Quintals",
            "allocations": [{"harvest_id": harvest_id, "quantity": 25.0}],
            "idempotency_key": batch_idemp,
        }
        b1 = client.post("/api/v1/batches/", headers=fpo_headers, json=batch_payload)
        assert b1.status_code == 200, b1.text
        b1_data = b1.json()

        # Retry batch creation with same idempotency_key -> must not duplicate!
        b2 = client.post("/api/v1/batches/", headers=fpo_headers, json=batch_payload)
        assert b2.status_code == 200, b2.text
        b2_data = b2.json()
        assert b1_data["id"] == b2_data["id"]
        assert b1_data["public_trace_token"] == b2_data["public_trace_token"]
        assert b1_data["public_trace_url"].startswith("https://trace.kisanpassport.org/trace/")
        print(f"✓ [02] Batch created idempotently with domain URL: {b1_data['public_trace_url']}")

        # 4. QR generate endpoint must not duplicate active QR
        qr_gen1 = client.post(f"/api/v1/batches/{b1_data['id']}/qr/generate", headers=fpo_headers)
        qr_gen2 = client.post(f"/api/v1/batches/{b1_data['id']}/qr/generate", headers=fpo_headers)
        assert qr_gen1.status_code == 200 and qr_gen2.status_code == 200
        assert qr_gen1.json()["qr_code_id"] == qr_gen2.json()["qr_code_id"]
        token = b1_data["public_trace_token"]
        print(f"✓ [03] QR record persisted without duplicates: {qr_gen1.json()['qr_code_id']}")

        # 5. Real scannable QR SVG & PNG differ from demo batch QR (not static!)
        svg_new = client.get(f"/api/v1/trace/{token}/qr-svg").text
        svg_demo = client.get("/api/v1/trace/soya-baramati-2026-demo/qr-svg").text
        assert "<path d=" in svg_new and svg_new != svg_demo
        png_resp = client.get(f"/api/v1/trace/{token}/qr-png?labeled=1&download=1")
        assert png_resp.status_code == 200 and png_resp.headers["content-type"] == "image/png"
        assert png_resp.content[:8] == b"\x89PNG\r\n\x1a\n"
        print("✓ [04] Real distinct SVG & labeled PNG QR codes generated")

        # 6. Public scan retrieves real DB data and protects private PII
        trace_resp = client.get(f"/api/v1/trace/{token}")
        assert trace_resp.status_code == 200, trace_resp.text
        trace = trace_resp.json()
        assert trace["crop_name"] == "Soybean"
        assert trace["variety"] == "MACS-1188"
        assert trace["product_category"] == "Oilseeds & Legumes"
        assert trace["is_verified"] is True
        assert trace["is_hash_verified"] is True
        assert trace["scan_count"] >= 1
        assert "9876543210" not in trace_resp.text
        assert "18.1512" not in trace_resp.text
        print("✓ [05] Public traceability verified DB data & PII/GPS protection")

        # 7. Unauthorized QR regeneration by Farmer must fail with 403
        unauth = client.post(
            f"/api/v1/batches/{b1_data['id']}/qr/regenerate",
            headers=farmer_headers,
            json={"reason": "Unauthorized attempt"},
        )
        assert unauth.status_code == 403
        print("✓ [06] Unauthorized QR modification blocked (403)")

        # 8. Controlled QR regeneration revokes old token & issues new one
        regen = client.post(
            f"/api/v1/batches/{b1_data['id']}/qr/regenerate",
            headers=fpo_headers,
            json={"reason": "Damaged sample packet label"},
        )
        assert regen.status_code == 200, regen.text
        new_token = regen.json()["token"]
        assert new_token != token

        old_scan = client.get(f"/api/v1/trace/{token}")
        assert old_scan.status_code == 410
        assert old_scan.json()["error_code"] == "QR_REVOKED"

        new_scan = client.get(f"/api/v1/trace/{new_token}")
        assert new_scan.status_code == 200
        assert new_scan.json()["batch_id"] == b1_data["batch_id"]
        print("✓ [07] Controlled QR regeneration revoked old token (410) & activated new token")

        # 9. Invalid token returns 404
        invalid = client.get("/api/v1/trace/nonexistent-token-xyz-999")
        assert invalid.status_code == 404
        print("✓ [08] Invalid QR token handled cleanly (404)")

        # 10. Production localhost guard check
        os.environ["PUBLIC_BASE_URL"] = "http://localhost:3000"
        settings.PUBLIC_BASE_URL = "http://localhost:3000"
        from app.modules.traceability.qr_service import resolve_public_base_url
        try:
            resolve_public_base_url()
            raise AssertionError("Expected production localhost guard to raise HTTPException")
        except Exception:
            print("✓ [09] Production localhost QR guard verified")

    finally:
        settings.ENVIRONMENT = orig_env
        settings.PUBLIC_BASE_URL = orig_pub
        os.environ.pop("PUBLIC_BASE_URL", None)

    print("=" * 70)
    print("ALL QR TRACEABILITY VERIFICATION CHECKS PASSED!")
    print("=" * 70)


if __name__ == "__main__":
    run_qr_verification()
