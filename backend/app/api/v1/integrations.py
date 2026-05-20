"""Integration management."""

import json

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_user
from app.database.session import get_db
from app.models.integration import Integration
from app.models.user import User
from app.schemas.common import APIResponse
from app.services.encryption import encrypt_value
from app.tools.registry import list_tools

router = APIRouter()


class IntegrationConnect(BaseModel):
    provider: str
    credentials: dict


@router.get("/tools")
async def available_tools(user: User = Depends(get_current_user)):
    return APIResponse(data=list_tools())


@router.get("")
async def list_integrations(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Integration).where(Integration.user_id == user.id)
    )
    items = result.scalars().all()
    return APIResponse(
        data=[
            {
                "id": i.id,
                "provider": i.provider,
                "is_active": i.is_active,
                "metadata": json.loads(i.metadata_json) if i.metadata_json else {},
            }
            for i in items
        ]
    )


@router.post("/connect")
async def connect_integration(
    body: IntegrationConnect,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    encrypted = encrypt_value(json.dumps(body.credentials))
    integration = Integration(
        user_id=user.id,
        provider=body.provider,
        encrypted_credentials=encrypted,
        is_active=True,
    )
    db.add(integration)
    await db.flush()
    return APIResponse(message=f"{body.provider} connected", data={"id": integration.id})
