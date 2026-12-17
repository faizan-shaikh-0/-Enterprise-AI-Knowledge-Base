from fastapi import FastAPI

from app.core.config import settings
from app.api.routes.health import router as health_router

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI and RAG services for Enterprise Knowledge Base"
)

app.include_router(health_router)


@app.get("/")
async def root():
    return {
        "message": "Enterprise AI Knowledge Base API",
        "status": "running"
    }