import asyncio
import os
from datetime import datetime, timezone

import pytest

from fact_delivery import reserve_fact
from facts import FACTS, Fact, choose_unseen_fact, render_fact
from keyboards import BTN_CHECKIN_YESTERDAY, main_menu_keyboard, settings_keyboard
from models import Base, DayStatus, User


def test_catalog_is_unique_and_has_sources():
    assert len(FACTS) >= 30
    assert len({f.key for f in FACTS}) == len(FACTS)
    assert len({f.text for f in FACTS}) == len(FACTS)
    assert all(f.source.startswith("https://") for f in FACTS)


def test_never_recycles_the_catalog():
    seen = set()
    for _ in FACTS:
        fact = choose_unseen_fact(seen)
        assert fact is not None
        assert fact.key not in seen
        seen.add(fact.key)
    assert choose_unseen_fact(seen) is None


def test_fact_card_has_a_source_and_escapes_html():
    fact = Fact("test", "Наука", "A < B & C", "https://example.com/?a=1&b=2")
    card = render_fact(fact, scheduled=True)
    assert "Факт дня" in card
    assert "A &lt; B &amp; C" in card
    assert '?a=1&amp;b=2">Источник</a>' in card
    assert "Новый факт" in render_fact(fact, scheduled=False)


def test_settings_display_sound_and_fact_preference():
    for silent, subscribed in [(True, False), (False, True)]:
        buttons = {
            b.callback_data: b.text
            for row in settings_keyboard(silent, DayStatus.skip, "19:00", subscribed).inline_keyboard
            for b in row
        }
        assert buttons["toggle_silent"].endswith("выкл." if silent else "вкл.")
        assert buttons["toggle_daily_facts"].endswith("вкл." if subscribed else "выкл.")


def test_overdue_checkin_is_first_in_menu():
    assert main_menu_keyboard(show_checkin=True).keyboard[0][0].text == BTN_CHECKIN_YESTERDAY


@pytest.mark.skipif(not os.getenv("TEST_POSTGRES_DSN"), reason="Set a disposable PostgreSQL DSN")
def test_delivery_concurrency_and_persistence_across_reconnections():
    """Requires an empty disposable database, never a production DSN."""
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

    async def scenario():
        engine = create_async_engine(os.environ["TEST_POSTGRES_DSN"])
        try:
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            sessions = async_sessionmaker(engine, expire_on_commit=False)
            async with sessions.begin() as session:
                session.add_all([
                    User(telegram_id=101, utc_offset=3, silent_mode=True),
                    User(telegram_id=102, utc_offset=3, daily_facts_enabled=False),
                    User(telegram_id=103, utc_offset=None),
                    User(telegram_id=104, utc_offset=3, last_fun_fact_at=morning.date()),
                ])

            async def reserve(user, when=None):
                async with sessions() as session:
                    return await reserve_fact(session, user, now_utc=when)

            assert await reserve(101, morning.replace(hour=6)) is None
            assert await reserve(102, morning) is None
            assert await reserve(103, morning) is None
            assert await reserve(104, morning) is None  # pre-existing last send
            assert await reserve(102) is not None  # opt-out is for auto only
            first_batch = await asyncio.gather(
                reserve(101, morning), reserve(101, morning), reserve(101)
            )
            first, second = [entry for entry in first_batch if entry]
            assert first[0].key != second[0].key
            assert first[1] and second[1]
            await engine.dispose()
            assert await reserve(101, morning) is None
            tomorrow = await reserve(101, morning.replace(day=10))
            assert tomorrow[0].key not in {first[0].key, second[0].key}
            all_other = await asyncio.gather(*(reserve(101) for _ in range(len(FACTS))))
            all_keys = {first[0].key, second[0].key, tomorrow[0].key}
            for item in filter(None, all_other):
                assert item[0].key not in all_keys
                all_keys.add(item[0].key)
            assert len(all_keys) == len(FACTS)
            assert await reserve(101, morning.replace(day=11)) is None
        finally:
            await engine.dispose()

    morning = datetime(2026, 12, 9, 7, tzinfo=timezone.utc)
    asyncio.run(scenario())
