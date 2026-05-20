from fastapi import APIRouter

from app.api.v1 import analytics, auth, chat, integrations, reminders, workflows

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(workflows.router, prefix="/workflows", tags=["workflows"])
api_router.include_router(integrations.router, prefix="/integrations", tags=["integrations"])
api_router.include_router(reminders.router, prefix="/reminders", tags=["reminders"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
