from fastapi import APIRouter

from app.modules.auth.router import router as auth_router
from app.modules.organizations.router import router as orgs_router
from app.modules.farmers.router import router as farmers_router
from app.modules.farms.router import router as farms_router
from app.modules.harvests.router import router as harvests_router
from app.modules.batches.router import router as batches_router
from app.modules.orders.router import router as orders_router
from app.modules.payments.router import router as payments_router
from app.modules.traceability.router import router as trace_router
from app.modules.consent.router import router as consent_router
from app.modules.uploads.router import router as uploads_router
from app.modules.admin.router import router as admin_router
from app.modules.ai.router import router as ai_router
from app.modules.voice.router import router as voice_router

api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(orgs_router)
api_router.include_router(farmers_router)
api_router.include_router(farms_router)
api_router.include_router(harvests_router)
api_router.include_router(batches_router)
api_router.include_router(orders_router)
api_router.include_router(payments_router)
api_router.include_router(trace_router)
api_router.include_router(consent_router)
api_router.include_router(uploads_router)
api_router.include_router(admin_router)
api_router.include_router(ai_router)
api_router.include_router(voice_router)
