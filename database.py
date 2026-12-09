import os
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from models import Base

DATABASE_URL = os.environ["DATABASE_URL"].replace("postgresql://", "postgresql+asyncpg://", 1)

engine = create_async_engine(DATABASE_URL, echo=False, pool_size=10, max_overflow=20)
async_session_maker = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

async def init_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        for col in (
            "custom_name VARCHAR(255)",
            "custom_emoji VARCHAR(255)",
            "report_time VARCHAR(8)",
            "attempt_number INTEGER DEFAULT 1",
            "best_attempt_streak INTEGER DEFAULT 0",
            "attempt_start_date DATE",
            "archived_at DATE",
        ):
            try:
                await conn.execute(text(f"ALTER TABLE challenges ADD COLUMN IF NOT EXISTS {col}"))
            except Exception:
                pass
        for col in (
            "voice_sample VARCHAR(300)",
            "last_fun_fact_at DATE",
            "daily_facts_enabled BOOLEAN NOT NULL DEFAULT TRUE",
            "monthly_reports_enabled BOOLEAN NOT NULL DEFAULT TRUE",
            "last_monthly_report_for DATE",
        ):
            try:
                await conn.execute(text(f"ALTER TABLE users ADD COLUMN IF NOT EXISTS {col}"))
            except Exception:
                pass
        await conn.execute(text("ALTER TABLE challenge_days ADD COLUMN IF NOT EXISTS is_automatic BOOLEAN"))
