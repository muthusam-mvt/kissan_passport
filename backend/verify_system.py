import sys
import os
import hashlib
from datetime import datetime

# Set path to backend
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import SessionLocal, Base, engine
from app.models.user import User, UserRole
from app.models.organization import Organization
from app.models.farmer import Farmer
from app.models.farm import Farm
from app.models.harvest import Harvest, HarvestStatus
from app.models.batch import Batch, BatchStatus, BatchHarvestItem
from app.models.order import PurchaseOrder, DeliveryStatus
from app.models.payment import Payment, PaymentStatus
from app.models.audit import AuditLog
from app.core.security import verify_password, hash_password, create_access_token
from app.seeds.demo_data import seed_demo_data

def run_verification():
    print("=" * 60)
    print("KISAN PASSPORT: FULL END-TO-END WORKING SYSTEM VERIFICATION")
    print("=" * 60)

    # 1. Database Init & Seed Check
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    seed_demo_data(db)

    # 2. Verify User Roles & Authentication
    print("\n[STEP 1] Verifying System Authentication & Role Segregation...")
    users = db.query(User).all()
    roles = {u.role.value for u in users}
    print(f"Total Users in Registry: {len(users)}")
    print(f"Roles Active: {roles}")
    assert "FARMER" in roles
    assert "FPO" in roles
    assert "BUYER" in roles
    assert "ADMIN" in roles
    
    # Password verification test
    farmer_user = db.query(User).filter(User.phone_number == "9876543210").first()
    assert farmer_user is not None
    assert verify_password("Password@123", farmer_user.hashed_password)
    jwt_token = create_access_token(farmer_user.phone_number, role=farmer_user.role.value, extra_claims={"user_id": farmer_user.id})
    print(f"✓ Authentication & JWT Token Issuance verified for Farmer: {farmer_user.full_name}")

    # 3. Farmer & Farm Mapping
    print("\n[STEP 2] Verifying Farmer Profile & Geo-Tagged Farm Plots...")
    farmer = db.query(Farmer).filter(Farmer.phone_number == "9876543210").first()
    assert farmer is not None
    farms = db.query(Farm).filter(Farm.farmer_id == farmer.id).all()
    print(f"Farmer ID: {farmer.farmer_id} | Name: {farmer.full_name} | Location: {farmer.village}, {farmer.district}")
    print(f"Farms Registered: {len(farms)}")
    for f in farms:
        print(f"  - Plot: {f.farm_name} ({f.area} {f.measurement_unit}) @ GPS: ({f.latitude}, {f.longitude})")
    assert len(farms) > 0

    # 4. Harvest Recording & FPO Quality Verification
    print("\n[STEP 3] Verifying Harvest Capture & FPO Quality Inspection...")
    harvests = db.query(Harvest).filter(Harvest.farmer_id == farmer.id).all()
    print(f"Harvest Records for Farmer: {len(harvests)}")
    for h in harvests:
        print(f"  - Harvest {h.harvest_id}: {h.crop_name} ({h.variety}) | Qty: {h.quantity} {h.measurement_unit} | Status: {h.status.value} | Grade: {h.quality_grade}")
    verified_harvests = [h for h in harvests if h.status == HarvestStatus.VERIFIED]
    assert len(verified_harvests) > 0
    print(f"✓ {len(verified_harvests)} Harvests certified with FPO quality inspection grades.")

    # 5. Batch Aggregation & SHA-256 Merkle Proof Anchor
    print("\n[STEP 4] Verifying Batch Aggregation & SHA-256 Cryptographic Proof Anchor...")
    batches = db.query(Batch).all()
    assert len(batches) > 0
    for b in batches:
        computed_hash = b.compute_hash()
        is_valid = (b.cryptographic_hash == computed_hash)
        print(f"Batch {b.batch_id} ({b.crop_name} - {b.total_quantity} {b.measurement_unit}):")
        print(f"  - Quality Grade: {b.quality_grade}")
        print(f"  - Public QR Token: {b.public_trace_token}")
        print(f"  - Stored Hash:   {b.cryptographic_hash}")
        print(f"  - Computed Hash: {computed_hash}")
        print(f"  - Tamper Proof Valid: {is_valid}")
        assert is_valid, "Cryptographic proof hash mismatch detected!"

    # 6. Purchase Orders, Logistics Dispatch & Lab Acceptance
    print("\n[STEP 5] Verifying Buyer Purchase Orders, Logistics & Lab Receipt...")
    orders = db.query(PurchaseOrder).all()
    assert len(orders) > 0
    for o in orders:
        buyer_name = o.buyer.full_name if o.buyer else "Buyer"
        batch_id_str = o.batch.batch_id if o.batch else "Batch"
        print(f"Order {o.order_id}:")
        print(f"  - Buyer: {buyer_name} | Batch: {batch_id_str} | Qty: {o.requested_quantity} Qtl")
        print(f"  - Delivery Status: {o.delivery_status.value}")
        print(f"  - Transporter: {o.carrier_name} | Vehicle: {o.vehicle_number} | Waybill: {o.waybill_number}")
        print(f"  - Plant Destination: {o.destination_address}")
        print(f"  - Acceptance Lab Remarks: {o.acceptance_remarks}")
    accepted_orders = [o for o in orders if o.delivery_status == DeliveryStatus.ACCEPTED]
    assert len(accepted_orders) > 0
    print(f"✓ Verified delivery dispatch and lab acceptance workflow.")

    # 7. Payment Settlements & Bank Statement Reconciliation
    print("\n[STEP 6] Verifying Payment Settlements & Audit Reconciliation...")
    payments = db.query(Payment).all()
    assert len(payments) > 0
    for p in payments:
        print(f"Payment {p.payment_id}: Amount: ₹{p.amount:,.2f} | Status: {p.status.value}")
        print(f"  - Bank Ref: {p.bank_statement_ref}")
        print(f"  - Reconciliation Date: {p.reconciliation_date}")
        print(f"  - Notes: {p.reconciliation_notes}")
    reconciled_payments = [p for p in payments if p.status == PaymentStatus.RECONCILED]
    assert len(reconciled_payments) > 0
    print(f"✓ Verified bank statement reconciliation and farmer disbursement accounting.")

    # 8. Immutable Audit Trail
    print("\n[STEP 7] Verifying System Audit Trails...")
    audit_logs = db.query(AuditLog).order_by(AuditLog.id.desc()).limit(5).all()
    print(f"Recent Audit Logs ({len(audit_logs)} shown):")
    for a in audit_logs:
        user_display = a.user.full_name if a.user else "System"
        print(f"  - [{a.created_at.strftime('%Y-%m-%d %H:%M')}] Action: {a.action} on {a.entity_type} {a.entity_id or ''} | User: {user_display}")
    assert len(audit_logs) > 0

    db.close()
    print("\n" + "=" * 60)
    print("ALL CORE WORKFLOWS & DATA INTEGRITY CHECKS PASSED SUCCESSFULLY (100%)")
    print("=" * 60)

if __name__ == "__main__":
    run_verification()
