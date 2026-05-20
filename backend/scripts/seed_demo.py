"""Seed demo user for local development."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select

from app.auth.security import get_password_hash
from app.database.session import async_session_maker, init_db
from app.models.user import User


async def seed():
    await init_db()
    async with async_session_maker() as db:
        result = await db.execute(select(User).where(User.email == "demo@doitforme.app"))
        if result.scalar_one_or_none():
            print("Demo user already exists")
            return
        user = User(
            email="demo@doitforme.app",
            hashed_password=get_password_hash("demo12345"),
            full_name="Demo User",
            role="user",
        )
        db.add(user)
        await db.commit()
        print("Created demo user: demo@doitforme.app / demo12345")


if __name__ == "__main__":
    asyncio.run(seed())
