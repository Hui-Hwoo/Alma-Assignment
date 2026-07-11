from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.leads import router as leads_router
from app.api.notification_emails import router as notification_emails_router
from app.api.profile import router as profile_router
from app.core.config import settings

app = FastAPI(title="Lead Management API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(leads_router, prefix="/api")
app.include_router(notification_emails_router, prefix="/api")
app.include_router(profile_router, prefix="/api")


@app.get("/health")
async def health_check():
    return {"status": "ok"}
