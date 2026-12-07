import json
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.core.security import hash_password
from app.models.user import User, UserRole
from app.models.organization import Organization
from app.models.farmer import Farmer
from app.models.farm import Farm
from app.models.harvest import Harvest, HarvestStatus
from app.models.batch import Batch, BatchHarvestItem, BatchStatus
from app.models.order import PurchaseOrder, DeliveryStatus
from app.models.payment import Payment, PaymentStatus, BeneficiaryType
from app.models.consent import Consent, ConsentStatus, DataCategory
from app.models.audit import AuditLog

def seed_demo_data(db: Session):
    # Check if already seeded
    if db.query(User).first():
        print("[Demo Seed] Database already contains records. Skipping initial seed.")
        return

    print("[Demo Seed] Seeding demo data for pilot FPO, farmers, buyer, and batch...")
    default_password = hash_password("Password@123")

    # 1. Organization (Pilot FPO)
    fpo = Organization(
        name="Sahyadri Farmers Producer Company",
        code="FPO-MH-PUN-001",
        contact_person="Rajesh Kulkarni",
        phone="9876543200",
        email="info@sahyadrifpo.org",
        village="Baramati",
        district="Pune",
        state="Maharashtra",
        is_active=True,
        created_at=datetime.utcnow() - timedelta(days=60)
    )
    db.add(fpo)
    db.flush()

    # 2. System Admin User
    admin_user = User(
        phone_number="9876543000",
        email="admin@kisanpassport.gov.in",
        hashed_password=default_password,
        full_name="Kisan Admin",
        role=UserRole.ADMIN,
        is_active=True
    )
    db.add(admin_user)

    # 3. FPO Admin User
    fpo_user = User(
        phone_number="9876543200",
        email="rajesh@sahyadrifpo.org",
        hashed_password=default_password,
        full_name="Rajesh Kulkarni",
        role=UserRole.FPO_ADMIN,
        organization_id=fpo.id,
        is_active=True
    )
    db.add(fpo_user)

    # 4. Buyer User
    buyer_user = User(
        phone_number="9876543220",
        email="procurement@agrocorpltd.com",
        hashed_password=default_password,
        full_name="Vikram Mehta (AgroCorp Ltd)",
        role=UserRole.BUYER,
        is_active=True
    )
    db.add(buyer_user)
    db.flush()

    # 5. Farmers (3 Farmers)
    farmer_specs = [
        {
            "name": "Ramesh Pawar",
            "phone": "9876543210",
            "village": "Baramati",
            "district": "Pune",
            "code": "KP-FMR-2026-0001",
            "crop": "Soybean",
            "farm_name": "Pawar Mala Farm",
            "area": 4.5,
            "lat": 18.1512,
            "lng": 74.5786
        },
        {
            "name": "Suresh Patil",
            "phone": "9876543211",
            "village": "Indapur",
            "district": "Pune",
            "code": "KP-FMR-2026-0002",
            "crop": "Soybean",
            "farm_name": "Patil Shet Vasti",
            "area": 3.0,
            "lat": 18.1145,
            "lng": 75.0321
        },
        {
            "name": "Anita Shinde",
            "phone": "9876543212",
            "village": "Daund",
            "district": "Pune",
            "code": "KP-FMR-2026-0003",
            "crop": "Soybean",
            "farm_name": "Shinde Krishi Kendra",
            "area": 5.2,
            "lat": 18.4682,
            "lng": 74.5824
        }
    ]

    created_farmers = []
    created_farms = []

    for spec in farmer_specs:
        u = User(
            phone_number=spec["phone"],
            email=f"{spec['phone']}@farmer.kisanpassport.in",
            hashed_password=default_password,
            full_name=spec["name"],
            role=UserRole.FARMER,
            organization_id=fpo.id,
            is_active=True
        )
        db.add(u)
        db.flush()

        farmer = Farmer(
            farmer_id=spec["code"],
            user_id=u.id,
            full_name=spec["name"],
            phone_number=spec["phone"],
            village=spec["village"],
            district=spec["district"],
            state="Maharashtra",
            preferred_language="mr",
            fpo_id=fpo.id,
            registration_date=datetime.utcnow() - timedelta(days=45)
        )
        db.add(farmer)
        db.flush()
        created_farmers.append(farmer)

        farm = Farm(
            farmer_id=farmer.id,
            farm_name=spec["farm_name"],
            crop_type=spec["crop"],
            area=spec["area"],
            measurement_unit="Acres",
            village=spec["village"],
            district=spec["district"],
            latitude=spec["lat"],
            longitude=spec["lng"],
            created_at=datetime.utcnow() - timedelta(days=40)
        )
        db.add(farm)
        db.flush()
        created_farms.append(farm)

        consent = Consent(
            farmer_id=farmer.id,
            recipient_name=fpo.name,
            recipient_role="FPO",
            data_category=DataCategory.HARVEST_RECORDS,
            purpose="Produce aggregation, quality inspection and collective sale",
            status=ConsentStatus.GRANTED,
            created_at=datetime.utcnow() - timedelta(days=35)
        )
        db.add(consent)

    # 6. Harvests (Verified & Submitted)
    h1 = Harvest(
        harvest_id="KP-HRV-2026-0001",
        idempotency_key="dev-idemp-0001-ramesh-soya",
        farmer_id=created_farmers[0].id,
        farm_id=created_farms[0].id,
        crop_name="Soybean",
        variety="JS-335",
        quantity=80.0,
        measurement_unit="Quintals",
        harvest_date=datetime.utcnow() - timedelta(days=15),
        latitude=18.1512,
        longitude=74.5786,
        photos_json=json.dumps(["https://images.unsplash.com/photo-1599818817942-e1d5a7d0c0e7?auto=format&fit=crop&w=600&q=80"]),
        notes="High quality pod fill, moisture content under 11%. Hand harvested.",
        status=HarvestStatus.VERIFIED,
        device_timestamp=datetime.utcnow() - timedelta(days=15),
        server_timestamp=datetime.utcnow() - timedelta(days=15),
        quality_grade="Grade A Premium",
        verification_remarks="Verified on-site by FPO field inspector. Clean, healthy grain.",
        verified_by_user_id=fpo_user.id,
        verified_at=datetime.utcnow() - timedelta(days=14),
        allocated_quantity=60.0
    )
    db.add(h1)

    h2 = Harvest(
        harvest_id="KP-HRV-2026-0002",
        idempotency_key="dev-idemp-0002-suresh-soya",
        farmer_id=created_farmers[1].id,
        farm_id=created_farms[1].id,
        crop_name="Soybean",
        variety="JS-335",
        quantity=65.0,
        measurement_unit="Quintals",
        harvest_date=datetime.utcnow() - timedelta(days=12),
        latitude=18.1145,
        longitude=75.0321,
        photos_json=json.dumps(["https://images.unsplash.com/photo-1599818817942-e1d5a7d0c0e7?auto=format&fit=crop&w=600&q=80"]),
        notes="Clean harvest, threshing completed under dry conditions.",
        status=HarvestStatus.VERIFIED,
        quality_grade="Grade A Standard",
        verification_remarks="Inspected at Indapur collection center. Good lustre.",
        verified_by_user_id=fpo_user.id,
        verified_at=datetime.utcnow() - timedelta(days=11),
        device_timestamp=datetime.utcnow() - timedelta(days=12),
        server_timestamp=datetime.utcnow() - timedelta(days=12),
        allocated_quantity=40.0
    )
    db.add(h2)

    h3 = Harvest(
        harvest_id="KP-HRV-2026-0003",
        idempotency_key="dev-idemp-0003-anita-soya",
        farmer_id=created_farmers[2].id,
        farm_id=created_farms[2].id,
        crop_name="Soybean",
        variety="Phule Kalyani",
        quantity=95.0,
        measurement_unit="Quintals",
        harvest_date=datetime.utcnow() - timedelta(days=3),
        latitude=18.4682,
        longitude=74.5824,
        photos_json=json.dumps(["https://images.unsplash.com/photo-1599818817942-e1d5a7d0c0e7?auto=format&fit=crop&w=600&q=80"]),
        notes="Recent harvest from Daund east plot, bagged and ready for inspection.",
        status=HarvestStatus.SUBMITTED,
        device_timestamp=datetime.utcnow() - timedelta(days=3),
        server_timestamp=datetime.utcnow() - timedelta(days=3),
        allocated_quantity=0.0
    )
    db.add(h3)
    db.flush()

    # 7. Aggregated Batch (KP-BAT-2026-0001)
    batch = Batch(
        batch_id="KP-BAT-2026-0001",
        fpo_id=fpo.id,
        crop_name="Soybean",
        variety="JS-335 (Certified Seed Stock)",
        total_quantity=100.0,
        measurement_unit="Quintals",
        quality_grade="Grade A Premium",
        public_trace_token="soya-baramati-2026-demo",
        status=BatchStatus.AVAILABLE,
        created_at=datetime.utcnow() - timedelta(days=9)
    )
    db.add(batch)
    db.flush()

    item1 = BatchHarvestItem(batch_id=batch.id, harvest_id=h1.id, allocated_quantity=60.0)
    item2 = BatchHarvestItem(batch_id=batch.id, harvest_id=h2.id, allocated_quantity=40.0)
    db.add(item1)
    db.add(item2)
    db.flush()

    batch.cryptographic_hash = batch.compute_hash()
    db.flush()

    from app.modules.traceability.qr_service import ensure_qr_for_batch
    ensure_qr_for_batch(db, batch, created_by_user_id=fpo_user.id)

    # 8. Purchase Order
    po = PurchaseOrder(
        order_id="KP-ORD-2026-0001",
        buyer_id=buyer_user.id,
        batch_id=batch.id,
        requested_quantity=100.0,
        agreed_price_per_unit=4850.0,
        total_amount=485000.0,
        delivery_status=DeliveryStatus.ACCEPTED,
        delivery_notes="Dispatched from Baramati central warehouse via Kisan Freight.",
        carrier_name="Sahyadri Agro Logistics",
        vehicle_number="MH-12-Q-4521",
        waybill_number="WB-MH-2026-98124",
        destination_address="AgroCorp Processing Plant, Hadapsar, Pune",
        acceptance_remarks="Moisture 10.4%, test weight 72 kg/hL. Passed quality inspection.",
        order_date=datetime.utcnow() - timedelta(days=8),
        dispatched_date=datetime.utcnow() - timedelta(days=6),
        delivered_date=datetime.utcnow() - timedelta(days=5),
        accepted_date=datetime.utcnow() - timedelta(days=4)
    )
    db.add(po)
    db.flush()

    # 9. Payment Records & Reconciliation
    pay1 = Payment(
        payment_id="KP-PAY-2026-0001",
        order_id=po.id,
        beneficiary_type=BeneficiaryType.FPO,
        beneficiary_id=fpo.id,
        beneficiary_name="Sahyadri Farmers Producer Company",
        amount=485000.0,
        payment_reference="HDFC-NEFT-20261108-98412",
        payment_method="NEFT",
        status=PaymentStatus.RECONCILED,
        payment_date=datetime.utcnow() - timedelta(days=3),
        settlement_date=datetime.utcnow() - timedelta(days=3),
        reconciliation_date=datetime.utcnow() - timedelta(days=3),
        reconciliation_notes="Matched with HDFC Current Account ending in 4519. Cleared.",
        bank_statement_ref="HDFC-STMT-202611-BATCH1",
        is_manual_record=True,
        remarks="Full settlement for PO KP-ORD-2026-0001 received in FPO bank account."
    )
    db.add(pay1)

    # Farmer Disbursement: Ramesh Pawar (60 Qtl)
    pay2 = Payment(
        payment_id="KP-PAY-2026-0002",
        order_id=po.id,
        beneficiary_type=BeneficiaryType.FARMER,
        beneficiary_id=created_farmers[0].id,
        beneficiary_name="Ramesh Pawar",
        amount=282000.0,
        payment_reference="BOI-IMPS-20261109-11203",
        payment_method="IMPS",
        status=PaymentStatus.RECONCILED,
        payment_date=datetime.utcnow() - timedelta(days=2),
        settlement_date=datetime.utcnow() - timedelta(days=2),
        reconciliation_date=datetime.utcnow() - timedelta(days=2),
        reconciliation_notes="Disbursement confirmed via Bank of India account ending in 7821.",
        bank_statement_ref="BOI-TXN-20261109-7821",
        is_manual_record=True,
        remarks="Harvest payout (60 Quintals JS-335 @ Rs 4700 net of handling fee)."
    )
    db.add(pay2)

    # 10. Initial Immutable Audit Trail Records
    audit1 = AuditLog(
        user_id=fpo_user.id,
        action="HARVEST_VERIFIED",
        entity_type="Harvest",
        entity_id="KP-HRV-2026-0001",
        details_json=json.dumps({"grade": "Grade A Premium", "remarks": "Inspected on-site by agronomist"}),
        created_at=datetime.utcnow() - timedelta(days=6)
    )
    audit2 = AuditLog(
        user_id=fpo_user.id,
        action="BATCH_CREATED",
        entity_type="Batch",
        entity_id="KP-BAT-2026-0001",
        details_json=json.dumps({"hash": batch.cryptographic_hash, "total_quantity": 100.0}),
        created_at=datetime.utcnow() - timedelta(days=5)
    )
    audit3 = AuditLog(
        user_id=buyer_user.id,
        action="PURCHASE_ORDER_CREATED",
        entity_type="PurchaseOrder",
        entity_id="KP-ORD-2026-0001",
        details_json=json.dumps({"amount": 485000.0, "quantity": 100.0}),
        created_at=datetime.utcnow() - timedelta(days=4)
    )
    audit4 = AuditLog(
        user_id=fpo_user.id,
        action="CONSIGNMENT_DISPATCHED",
        entity_type="PurchaseOrder",
        entity_id="KP-ORD-2026-0001",
        details_json=json.dumps({"carrier": "Sahyadri Agro Logistics", "vehicle": "MH-12-Q-4521", "waybill": "WB-MH-2026-98124"}),
        created_at=datetime.utcnow() - timedelta(days=3)
    )
    audit5 = AuditLog(
        user_id=buyer_user.id,
        action="DELIVERY_ACCEPTED",
        entity_type="PurchaseOrder",
        entity_id="KP-ORD-2026-0001",
        details_json=json.dumps({"status": "ACCEPTED", "lab_remarks": "Moisture 10.4% verified"}),
        created_at=datetime.utcnow() - timedelta(days=2)
    )
    audit6 = AuditLog(
        user_id=fpo_user.id,
        action="PAYMENT_RECONCILED",
        entity_type="Payment",
        entity_id="KP-PAY-2026-0001",
        details_json=json.dumps({"bank_ref": "HDFC-STMT-202611-BATCH1", "amount": 485000.0}),
        created_at=datetime.utcnow() - timedelta(days=1)
    )
    db.add_all([audit1, audit2, audit3, audit4, audit5, audit6])

    db.commit()
    print("[Demo Seed] Successfully created demo FPO, 3 farmers, 3 harvests, 1 batch, 1 order, and reconciled payments!")
