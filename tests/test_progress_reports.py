import asyncio
import os
from datetime import date, datetime, timezone
from types import SimpleNamespace

import pytest

from models import Base, Challenge, ChallengeDay, ChallengeStatus, DayStatus, User
from progress_reports import (
    month_bounds, previous_month, report_due, render_calendar, render_summary,
    reserve_monthly_report, summarize, tracked_window,
)


def day(n):
    return date(2026, 11, n)


def test_period_bounds_and_year_boundary():
    assert month_bounds(date(2028, 2, 1)) == (date(2028, 2, 1), date(2028, 2, 29))
    assert previous_month(date(2027, 1, 1)) == date(2026, 12, 1)


def test_auto_report_is_local_and_not_due_twice_in_new_month():
    def at(hour):
        return datetime(2026, 12, 1, hour, tzinfo=timezone.utc)

    assert report_due(at(15), 3) is None
    assert report_due(at(16), 3) == day(1)
    assert report_due(at(21), 3) is None
    assert report_due(at(17), None) is None


def test_progress_distinguishes_auto_misses_freezes_and_historical_fails():
    marks = {
        day(3): (DayStatus.success, False), day(4): (DayStatus.skip, False),
        day(5): (DayStatus.success, False), day(6): (DayStatus.fail, True),
        day(7): (DayStatus.fail, None), day(9): (DayStatus.skip, True),
        day(1): (DayStatus.success, False), day(10): (DayStatus.success, False),
    }
    out = summarize(day(3), day(9), marks)
    assert (out.success, out.fail, out.skip, out.missing, out.best, out.legacy_fail) == (2, 1, 1, 3, 2, True)
    partner = {day(3): (DayStatus.success, False), day(5): (DayStatus.fail, False)}
    assert summarize(day(3), day(9), marks, partner).best == 1


def test_tracked_window_respects_start_and_end_and_legacy_archives():
    c = SimpleNamespace(start_date=day(4), target_date=day(19), completed_at=day(21),
                        archived_at=None, status=ChallengeStatus.completed)
    assert tracked_window(c, day(1), day(30)) == (day(4), day(19))
    c.status = ChallengeStatus.archived
    assert tracked_window(c, day(1), day(30)) is None
    assert tracked_window(c, day(1), day(30), day(13)) == (day(4), day(13))


def test_calendar_and_summary_show_distinct_states_and_escape_custom_names():
    marks = {day(3): (DayStatus.success, False), day(4): (DayStatus.fail, True)}
    window = (day(3), day(4))
    c = SimpleNamespace(partner_challenge_id=None)
    rows = [(c, summarize(*window, marks), window, marks)]
    text, page, _ = render_summary("Ноябрь", rows, lambda _: "<моя цель>", 8)
    assert page == 0 and "&lt;моя цель&gt;" in text and "⬜ 1 без отметки" in text
    calendar = render_calendar("<цель>", day(1), day(30), window, marks)
    assert "&lt;цель&gt;" in calendar
    assert "01·" in calendar and "03🟩" in calendar and "04⬜" in calendar and "05·" in calendar


@pytest.mark.skipif(not os.getenv("TEST_POSTGRES_DSN"), reason="Set a disposable PostgreSQL DSN")
def test_monthly_report_reserves_once_and_respects_opt_out():
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

    async def scenario():
        engine = create_async_engine(os.environ["TEST_POSTGRES_DSN"])
        try:
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            sessions = async_sessionmaker(engine, expire_on_commit=False)
            async with sessions.begin() as session:
                for uid, enabled in ((201, True), (202, False)):
                    user = User(telegram_id=uid, utc_offset=3, monthly_reports_enabled=enabled)
                    session.add(user)
                    await session.flush()
                    challenge = Challenge(user_id=user.id, challenge_type="no_sugar", start_date=day(29))
                    session.add(challenge)
                    await session.flush()
                    session.add(ChallengeDay(challenge_id=challenge.id, date=day(29), status=DayStatus.success))

            async def reserve(uid):
                async with sessions() as session:
                    return await reserve_monthly_report(
                        session, uid, datetime(2026, 12, 1, 16, tzinfo=timezone.utc), lambda _: "Без сладкого"
                    )
            assert await reserve(202) is None
            results = await asyncio.gather(reserve(201), reserve(201))
            sent = [result for result in results if result]
            assert len(sent) == 1 and sent[0][1] == day(1)
            assert "✅ 1 получилось" in sent[0][0] and "⬜ 1 без отметки" in sent[0][0]
            await engine.dispose()
            assert await reserve(201) is None
        finally:
            await engine.dispose()

    asyncio.run(scenario())
