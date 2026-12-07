# 🌾 Kisan Passport — Digital Agricultural Transaction & Traceability Platform

**Kisan Passport** is an offline-first agricultural infrastructure platform connecting smallholder farmers, Farmer Producer Organisations (FPOs), institutional buyers, and consumers.

The platform implements the complete agricultural lifecycle:
**Record → Verify → Transact → Share → Connect → Build Identity**

---

## 🚀 Key Interfaces

1. **Farmer Android Native Application** (`/farmer-android`):
   - Native Kotlin + Jetpack Compose UI with MVVM architecture.
   - Offline-first local database using Android Room (SQLite).
   - Android WorkManager for resilient background synchronization when network connectivity is detected.
   - Native Location APIs for geo-tagging farm boundaries and harvest capture points.
   - Farmer self-registration, farm plot management, harvest logging, payment receipts, and farmer identity passport.
   - **Strict Role Isolation**: Admin capabilities are entirely excluded from the mobile app.

2. **FPO Management Portal** (`/web-platform/app/fpo`):
   - Member farmer directory and digital identity verification.
   - Harvest verification queue: agronomist sample inspection, GPS validation, and quality grade assignment (`Grade A Premium`, `Grade A Standard`, `Grade B`).
   - Batch Aggregation Engine: multi-harvest consolidation with strict double-allocation prevention and automated SHA-256 Merkle proof anchoring.
   - Consignment Dispatch Logistics: carrier/transporter tracking, vehicle numbers, and waybill/bilty recording.
   - Payment Settlement & Bank Reconciliation: bank statement reference matching (`bank_statement_ref`) and pro-rata farmer disbursement calculation.

3. **Buyer Procurement Portal** (`/web-platform/app/buyer`):
   - Marketplace of certified, verified agricultural batches with origin clusters and quality certificates.
   - Purchase order (`KP-ORD-YYYY-XXXX`) generation with delivery destination plant address.
   - Real-time shipment tracking with carrier, vehicle, and waybill inspection.
   - Delivery Acceptance: physical grain receipt and lab analysis verification remarks.

4. **Public QR Traceability & Produce Verification** (`/web-platform/app/trace` & `/web-platform/app/trace/[token]`):
   - Standalone public verification portal requiring no login or credentials.
   - Direct batch token lookup with sample token support (`soya-baramati-2026-demo`).
   - Mobile-responsive consumer provenance certificate with tamper-evident SHA-256 Merkle proof anchor.
   - High-performance pure vector SVG QR code generation (`/api/v1/trace/{token}/qr-svg`).
   - Privacy-preserving origin display (`Ramesh P.`, village, district, state) with strict PII protection.
   - Immutable supply chain journey timeline from farm plot to buyer warehouse.

5. **Institutional System Administration** (`/web-platform/app/admin`):
   - Platform KPIs: registered farmers, active FPOs, aggregate acreage, total batches, transacted INR, and reconciled payments.
   - User directory with role-based access management and real-time active/inactive account toggling.
   - Organization directory and institutional partner governance.
   - System-wide append-only immutable audit log explorer.

---

## 🔑 Initial Accounts

The system initializes with seed accounts for immediate verification and development:

| Role | User Name | Mobile Number | Password | Responsibilities |
| :--- | :--- | :--- | :--- | :--- |
| **FPO Admin** | Rajesh Kulkarni | `9876543200` | `Password@123` | Sahyadri FPO — Harvest verification, batch creation, logistics dispatch, payment reconciliation |
| **Buyer** | Vikram Mehta | `9876543220` | `Password@123` | AgroCorp Ltd — Batch procurement, PO contracts, lab delivery acceptance |
| **Farmer 1** | Ramesh Pawar | `9876543210` | `Password@123` | Baramati — Field plot registration, offline harvest recording, payment receipts |
| **Farmer 2** | Suresh Patil | `9876543211` | `Password@123` | Indapur — Offline harvest capture and batch aggregation |
| **Farmer 3** | Anita Shinde | `9876543212` | `Password@123` | Daund — Farm boundary capture and consent management |
| **Admin** | Kisan Admin | `9876543000` | `Password@123` | Platform governance, user account toggling, audit inspection |

*Note: New farmers, FPO managers, and buyers can also register directly via the native Android registration flow or Web registration modals.*

---

## 📁 Repository Structure

```
KissanPassport/
│
├── backend/                   # FastAPI Backend Engine
│   ├── app/
│   │   ├── api/               # API router mounting v1
│   │   ├── core/              # Config, Database, Security (JWT/HMAC), Dependencies
│   │   ├── models/            # SQLAlchemy Relational Models (User, Farmer, Farm, Harvest, Batch, Order, Payment, AuditLog)
│   │   ├── schemas/           # Pydantic Schemas (Validation, DTOs, Registration)
│   │   ├── modules/           # Business Domains:
│   │   │   ├── auth/          # Registration, login, profile management
│   │   │   ├── farmers/       # Farmer profiles and dashboard metrics
│   │   │   ├── farms/         # Farm plots, areas, GPS locations
│   │   │   ├── harvests/      # Offline sync engine, quality verification
│   │   │   ├── batches/       # Batch aggregation, SHA-256 Merkle proofs
│   │   │   ├── orders/        # POs, dispatch logistics, lab acceptance
│   │   │   ├── payments/      # Recorded & reconciled payments, farmer disbursement
│   │   │   ├── traceability/  # Public trace certificate & pure vector SVG QR
│   │   │   ├── admin/         # Institutional governance, user active toggle, audit logs
│   │   │   └── uploads/       # Multipart file and harvest image uploads
│   │   ├── seeds/             # Production seed data population
│   │   └── main.py            # FastAPI Entry Point
│   ├── migrations/            # Alembic Database Migrations
│   ├── Dockerfile
│   └── requirements.txt
│
├── web-platform/              # Next.js 14 / React 18 / TypeScript / Tailwind Web Platform
│   ├── app/
│   │   ├── admin/             # System Administration & Audit Explorer
│   │   ├── buyer/             # Buyer Procurement Portal
│   │   ├── fpo/               # FPO Management Dashboard
│   │   ├── trace/             # Dedicated Public Batch Verification Portal
│   │   │   └── [token]/       # Authenticated Public Provenance Certificate
│   │   ├── verify/            # Direct verification alias
│   │   ├── globals.css        # Global CSS & Tailwind utilities
│   │   ├── layout.tsx         # Root HTML/Metadata Layout
│   │   └── page.tsx           # Enterprise Landing Page
│   ├── components/ui/         # Reusable Component Library (StatCard, Badge, Modal, Navbar, AuthCard, Toast)
│   ├── lib/                   # API Client & Utility Functions (api.ts, utils.ts)
│   └── public/images/         # High-resolution farm & agricultural assets
│
├── farmer-android/            # Native Kotlin Android Application
│   ├── app/
│   │   ├── src/main/java/com/kisanpassport/farmer/
│   │   │   ├── data/
│   │   │   │   ├── local/     # Room SQLite Database, DAOs, Entities (FarmEntity, HarvestEntity)
│   │   │   │   ├── remote/    # Retrofit, ApiService, DTOs
│   │   │   │   ├── repository/# Auth, Farm, and Harvest Repositories
│   │   │   │   └── sync/      # WorkManager Background HarvestSyncWorker
│   │   │   └── ui/
│   │   │       ├── screens/   # Jetpack Compose Screens (Register, Login, Home, Farms, Harvest, Transactions, Profile)
│   │   │       ├── theme/     # Colors, Typography, MaterialTheme
│   │   │       └── viewmodels/# StateFlow MVVM ViewModels
│   │   └── build.gradle.kts
│   └── settings.gradle.kts
│
├── documentation/
│   └── ARCHITECTURE.md        # Technical Architecture & Data Flow Specification
│
├── infrastructure/
│   └── docker-compose.yml     # Containerized PostgreSQL, PostGIS & Backend
│
├── run.py                     # Python server launcher with automatic port negotiation
├── kisan_passport.db          # Pre-seeded SQLite database file
├── .env.example               # Environment variables template
├── .gitignore                 # Git ignore rules for Node, Python, and Android
└── README.md
```

---

## 🛠️ Getting Started

### 1. Run Backend (FastAPI + SQLite/PostgreSQL)

You can launch the backend using the root helper script:

```bash
# Start backend server (auto-detects port availability 8000/8001)
python run.py
```

Or manually:

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

- **API Documentation (Swagger UI)**: `http://localhost:8001/docs`
- **Public Trace API Demo**: `http://localhost:8001/api/v1/trace/soya-baramati-2026-demo`

### 2. Run Web Platform (Next.js 14)

```bash
cd web-platform
npm install
npm run dev
```

- **Enterprise Landing Page**: `http://localhost:3000`
- **Public Produce Verification**: `http://localhost:3000/trace`
- **Public QR Trace Certificate**: `http://localhost:3000/trace/soya-baramati-2026-demo`
- **FPO Management Portal**: `http://localhost:3000/fpo`
- **Buyer Procurement Portal**: `http://localhost:3000/buyer`
- **System Administration Console**: `http://localhost:3000/admin`

### 3. Open Farmer Android Application

1. Open Android Studio (Ladybug or newer).
2. Select **Open** and select the `/farmer-android` directory.
3. Gradle will sync dependencies automatically (Jetpack Compose, Room SQLite, WorkManager, Retrofit).
4. Run on an Android Emulator or connected physical device running Android 8.0 (API 26) or higher.

---

## 🔄 End-to-End Core Workflow

1. **Field Recording (Farmer App)**: Farmer registers their profile, adds farm plots with point GPS, and logs harvested produce offline.
2. **Background Sync (WorkManager)**: When connectivity is restored, records are synced to the backend with idempotency keys.
3. **FPO Verification**: Agronomist reviews grain samples, confirms GPS coordinates, assigns Grade A/B, and certifies the harvest.
4. **Batch Aggregation**: Verified harvests are consolidated into an agricultural batch. Remaining harvest quantities are updated, and a SHA-256 Merkle proof is computed.
5. **Buyer Order & Logistics Dispatch**: Buyer generates a purchase order. FPO dispatches the consignment, recording transporter, vehicle, and waybill numbers.
6. **Delivery & Lab Acceptance**: Buyer tests samples and confirms acceptance into storage silos.
7. **Reconciliation & Payout**: Buyer payment is recorded, audited against bank statements (`bank_statement_ref`), and disbursed pro-rata to contributing farmers.
8. **Public QR Origin Certificate**: Consumers scan the batch QR code to inspect certified farm origins, quality grades, and tamper-proof verification history.
