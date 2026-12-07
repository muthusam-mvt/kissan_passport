# Kisan Passport — System Architecture & Implementation

## 1. Executive Summary

**Kisan Passport** is an offline-first agricultural transaction and farm-to-consumer traceability platform. It bridges smallholder farmers, Farmer Producer Organisations (FPOs), institutional agribuyers, and consumers.

The platform embodies the core philosophy:
$$\text{Record} \longrightarrow \text{Verify} \longrightarrow \text{Transact} \longrightarrow \text{Share} \longrightarrow \text{Connect} \longrightarrow \text{Build Identity}$$

---

## 2. System Architecture

```mermaid
flowchart TD
    subgraph Farmer_Android["Farmer Android Client (Native Kotlin)"]
        UI["Jetpack Compose UI (MVVM)"]
        Room["Room Database (SQLite Offline)"]
        WM["WorkManager (Sync Scheduler)"]
        Retro["Retrofit / OkHttp Client"]
        GPS["Android Location API"]
        
        UI -->|Record Harvest Offline| Room
        GPS -->|Capture Coordinates| Room
        Room -->|Query Unsynced Items| WM
        WM -->|POST /api/v1/harvests/sync| Retro
    end

    subgraph Backend["FastAPI Backend (Modular Monolith)"]
        API["REST Endpoints (/api/v1)"]
        AuthModule["Auth & JWT"]
        HarvestModule["Harvest & Offline Sync Engine"]
        BatchModule["Batch Aggregation Engine"]
        OrderModule["Purchase Orders & Delivery"]
        PaymentModule["Payment Settlement Tracker"]
        TraceModule["Public Traceability Engine"]
        
        API --> AuthModule
        API --> HarvestModule
        API --> BatchModule
        API --> OrderModule
        API --> PaymentModule
        API --> TraceModule
    end

    subgraph Storage["Database & Storage"]
        DB[("PostgreSQL / SQLite with Spatial Support")]
        Uploads[("Secure Image / Evidence Storage")]
    end

    subgraph Web_Platform["Web Platform & Portals"]
        FPOPortal["FPO Portal (Verify, Batch, Dispatch)"]
        BuyerPortal["Buyer Portal (Browse, Order, Accept)"]
        PublicTrace["Public QR Traceability (/trace/:token)"]
        AdminPortal["Admin Console"]
    end

    Retro -->|Bearer Token + HTTPS| API
    FPOPortal -->|REST API| API
    BuyerPortal -->|REST API| API
    PublicTrace -->|Public REST API| API
    AdminPortal -->|REST API| API

    AuthModule --> DB
    HarvestModule --> DB
    BatchModule --> DB
    OrderModule --> DB
    PaymentModule --> DB
    TraceModule --> DB
    HarvestModule --> Uploads
```

---

## 3. Offline-First Synchronisation Mechanics

Farmers frequently harvest in rural plots with zero cellular data connectivity. The offline sync flow guarantees **zero data loss**:

```mermaid
sequenceDiagram
    autonumber
    actor Farmer as Farmer
    participant UI as Jetpack Compose UI
    participant Room as Room Local DB
    participant WM as WorkManager
    participant Backend as FastAPI Backend
    participant DB as Central Database

    Farmer->>UI: Record Harvest (Crop, Quantity, GPS, Notes)
    UI->>Room: Insert Harvest (status: PENDING_SYNC, idempotency_key: UUID)
    Room-->>UI: Stored locally & immediately visible
    Note over Farmer,Room: Device has no internet connection
    
    rect rgb(240, 253, 244)
    Note over WM,Backend: Network Connectivity Re-established
    WM->>Room: Fetch all records where syncStatus == 'PENDING_SYNC'
    WM->>Backend: POST /api/v1/harvests/sync (Batch payload)
    Backend->>DB: Check idempotency_keys (deduplicate)
    Backend->>DB: Insert new harvests (status: SUBMITTED)
    Backend-->>WM: Return acknowledged keys (UUID-1, UUID-2)
    WM->>Room: Update syncStatus = 'SYNCED', remoteId = KP-HRV-...
    end
    Room-->>UI: UI displays green "Synced" indicator
```

### Idempotency & Deduplication
- Every offline harvest record generates a cryptographically random UUID device idempotency key `idempotency_key = UUID.randomUUID().toString()`.
- If an intermittent network connection drops mid-request, subsequent retries by `WorkManager` present the same `idempotency_key`. The server acknowledges existing records without duplicate allocations or errors.

---

## 4. Double Allocation Prevention

Agricultural produce cannot be sold twice. Kisan Passport enforces relational allocation integrity in `batch_harvest_items`:

$$\text{Available Quantity} = \text{Harvest.quantity} - \text{Harvest.allocated\_quantity}$$

During batch creation:
1. The transaction locks verified harvest rows.
2. Checks: $\text{Requested Allocation} \le \text{Available Quantity}$.
3. Atomically increments `Harvest.allocated_quantity += requested_quantity`.
4. If a harvest is fully consumed, its remaining available quantity becomes $0.00\text{ Qtl}$, preventing any other batch from claiming it.

---

## 5. Privacy-Preserving Public Traceability

When a consumer or auditor scans a batch QR code (`/trace/{public_token}`):
1. **Never Exposed**:
   - Farmer direct phone numbers.
   - Farmer bank details or IFSC codes.
   - Private land deed or KYC documents.
   - Exact private house / sub-meter farm GPS coordinates.
2. **Exposed to Public**:
   - Product and certified variety name.
   - Batch passport ID (e.g. `KP-BAT-2026-0001`).
   - Contributing farmer anonymized name (e.g., `Ramesh P.`, `Suresh P.`).
   - Village, District, State.
   - FPO certification details and agronomist quality grade.
   - Full supply chain audit timeline (Harvest recorded $\rightarrow$ FPO inspected $\rightarrow$ Batch aggregated $\rightarrow$ Dispatched $\rightarrow$ Delivered).

---

## 6. Role-Based Permissions Matrix

| Capability | Farmer | FPO Admin | Buyer | System Admin |
| :--- | :---: | :---: | :---: | :---: |
| Register Farm & Plot | ✅ Own | ❌ | ❌ | ✅ |
| Record Offline Harvest | ✅ Own | ❌ | ❌ | ✅ |
| View Unverified Harvests | ✅ Own | ✅ FPO Org | ❌ | ✅ |
| Verify Harvest & Assign Grade | ❌ | ✅ FPO Org | ❌ | ✅ |
| Aggregate Batches & Generate QR | ❌ | ✅ FPO Org | ❌ | ✅ |
| Browse Available Batches | ❌ | ✅ FPO Org | ✅ All Batches | ✅ |
| Create Purchase Order (PO) | ❌ | ❌ | ✅ | ✅ |
| Update Consignment Dispatch Status | ❌ | ✅ | ❌ | ✅ |
| Confirm Delivery Acceptance | ❌ | ❌ | ✅ | ✅ |
| View Settled Payments | ✅ Beneficiary | ✅ FPO Beneficiary | ✅ Own POs | ✅ All |
| Public QR Traceability | 🌐 Public | 🌐 Public | 🌐 Public | 🌐 Public |
