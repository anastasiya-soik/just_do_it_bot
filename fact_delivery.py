"""Persistent, per-user reservations shared by scheduled and on-demand facts."""
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from facts import Fact, choose_unseen_fact
from models import FactDelivery, User


async def reserve_fact(
    session: AsyncSession, telegram_id: int, *, now_utc: datetime | None = None
) -> tuple[Fact, bool] | None:
    """Reserve before sending. On an ambiguous Telegram failure, prefer a missed
    fact over a duplicate. PostgreSQL's row lock serializes both delivery paths.
    """
    async with session.begin():
        user = (await session.execute(
            select(User).where(User.telegram_id == telegram_id).with_for_update()
        )).scalar_one_or_none()
        if user is None:
            return None

        if now_utc is not None:
            if user.utc_offset is None or not user.daily_facts_enabled:
                return None
            local_time = now_utc + timedelta(hours=user.utc_offset)
            if local_time.hour != 10 or user.last_fun_fact_at == local_time.date():
                return None

        seen = set((await session.scalars(
            select(FactDelivery.fact_key).where(FactDelivery.user_id == user.id)
        )).all())
        fact = choose_unseen_fact(seen)
        if fact is None:
            return None

        session.add(FactDelivery(user_id=user.id, fact_key=fact.key))
        if now_utc is not None:
            user.last_fun_fact_at = local_time.date()
        return fact, user.silent_mode
