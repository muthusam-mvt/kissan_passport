import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from sqlalchemy import inspect, text

from app.core.config import settings
from app.core.database import engine, Base, SessionLocal
from app.api.api_v1 import api_router
from app.models.batch import Batch
from app.modules.traceability.qr_service import ensure_qr_for_batch
from app.seeds.demo_data import seed_demo_data

# Ensure upload and static directories exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
static_dir = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(static_dir, exist_ok=True)

# Create FastAPI application
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Offline-first agricultural transaction and traceability platform API.",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Set up CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount uploads static directory
if os.path.exists(settings.UPLOAD_DIR):
    app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# Include API Router
app.include_router(api_router, prefix=settings.API_V1_STR)

def ensure_database_schema():
    Base.metadata.create_all(bind=engine)
    inspector = inspect(engine)
    if inspector.has_table("batches"):
        batch_cols = [c["name"] for c in inspector.get_columns("batches")]
        if "idempotency_key" not in batch_cols:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE batches ADD COLUMN idempotency_key VARCHAR(100)"))
                conn.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS ix_batches_idempotency_key ON batches (idempotency_key)"))


# Ensure schema is ready even when imported directly by ASGI/TestClient without lifespan
ensure_database_schema()


@app.on_event("startup")
def startup_event():
    print("[Kisan Passport] Ensuring database tables exist...")
    ensure_database_schema()

    db = SessionLocal()
    try:
        seed_demo_data(db)
        # Ensure all existing batches have a persisted QRCodeRecord & generated image
        for batch in db.query(Batch).all():
            if not batch.qr_codes:
                ensure_qr_for_batch(db, batch)
    finally:
        db.close()
    print("[Kisan Passport] Backend initialized and ready!")

@app.get("/", response_class=HTMLResponse)
def root():
    portal_html_path = os.path.join(static_dir, "portal.html")
    if os.path.exists(portal_html_path):
        with open(portal_html_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return {
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "online",
        "docs": "/docs",
        "api_v1": settings.API_V1_STR
    }

@app.get("/portal", response_class=HTMLResponse)
def portal():
    portal_html_path = os.path.join(static_dir, "portal.html")
    if os.path.exists(portal_html_path):
        with open(portal_html_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse("<h3>Kisan Passport Web Portal</h3>")

@app.get("/trace/{token}", response_class=HTMLResponse)
def trace_html(token: str):
    portal_html_path = os.path.join(static_dir, "portal.html")
    if os.path.exists(portal_html_path):
        with open(portal_html_path, "r", encoding="utf-8") as f:
            content = f.read().replace(
                "loadFpoData();",
                f"switchPortal('trace'); document.getElementById('trace-token-search').value = '{token}'; loadTraceDetails('{token}');"
            )
            return HTMLResponse(content=content)
    return HTMLResponse(f"<h3>Trace batch {token}</h3>")

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
