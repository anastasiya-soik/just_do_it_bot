"""Calendar-based progress, separate from the bot's lifetime streak counters."""
from calendar import monthrange
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from html import escape
from typing import Mapping

from sqlalchemy import func, select

from models import Challenge, ChallengeDay, ChallengeStatus, DayStatus, User


MONTHS = ("Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
          "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь")
PAGE_SIZE = 6
ICONS = {"success": "🟩", "fail": "🟥", "skip": "🟨", "missing": "⬜"}


@dataclass(frozen=True)
class Progress:
    success: int
    fail: int
    skip: int
    missing: int
    best: int
    legacy_fail: bool


def month_bounds(day: date) -> tuple[date, date]:
    start = day.replace(day=1)
    return start, day.replace(day=monthrange(day.year, day.month)[1])


def previous_month(day: date) -> date:
    return (day.replace(day=1) - timedelta(days=1)).replace(day=1)


def report_due(now: datetime, offset: int | None) -> date | None:
    if offset is None:
        return None
    local = now + timedelta(hours=offset)
    return previous_month(local.date()) if local.day == 1 and local.hour >= 19 else None


def day_kind(mark: tuple[DayStatus, bool | None] | None) -> str:
    if mark is None or mark[1] is True:
        return "missing"
    return mark[0].value


def summarize(start: date, end: date, marks: Mapping, partner: Mapping | None = None) -> Progress:
    counts = dict.fromkeys(ICONS, 0)
    current = best = 0
    legacy_fail = False
    for i in range((end - start).days + 1):
        day = start + timedelta(days=i)
        mark = marks.get(day)
        kind = day_kind(mark)
        counts[kind] += 1
        legacy_fail |= kind == "fail" and mark[1] is None
        # The report shows a series of successful days. A deliberate skip can
        # bridge it, but never adds a successful day. Auto-misses break it.
        other = day_kind(partner.get(day)) if partner is not None else "success"
        if kind == other == "success":
            current += 1
            best = max(best, current)
        elif kind not in {"success", "skip"} or other not in {"success", "skip"}:
            current = 0
    return Progress(**counts, best=best, legacy_fail=legacy_fail)


def tracked_window(challenge, first: date, last: date, recorded_end: date | None = None):
    ends = [last]
    if challenge.target_date is not None:
        ends.append(challenge.target_date)
    if challenge.status == ChallengeStatus.completed and challenge.completed_at is not None:
        ends.append(challenge.completed_at)
    if challenge.status == ChallengeStatus.archived:
        archived = challenge.archived_at or recorded_end
        if archived is None:
            return None
        ends.append(archived)
    start, end = max(challenge.start_date, first), min(ends)
    return (start, end) if start <= end else None


async def load_progress(session, user_id: int, first: date, last: date):
    recent = (
        select(func.max(ChallengeDay.date)).where(ChallengeDay.challenge_id == Challenge.id)
        .correlate(Challenge).scalar_subquery()
    )
    candidates = (await session.execute(
        select(Challenge, recent).where(Challenge.user_id == user_id, Challenge.start_date <= last)
        .order_by(Challenge.start_date, Challenge.id)
    )).all()
    windows = [(c, window) for c, last_record in candidates
               if (window := tracked_window(c, first, last, last_record))]
    if not windows:
        return []
    ids = {c.id for c, _ in windows}
    ids.update(c.partner_challenge_id for c, _ in windows if c.partner_challenge_id is not None)
    records = (await session.execute(
        select(ChallengeDay.challenge_id, ChallengeDay.date,
               ChallengeDay.status, ChallengeDay.is_automatic)
        .where(ChallengeDay.challenge_id.in_(ids), ChallengeDay.date.between(first, last))
    )).all()
    marks = {cid: {} for cid in ids}
    for cid, date_marked, status, auto in records:
        marks[cid][date_marked] = status, auto
    return [(c, summarize(*window, marks[c.id], marks.get(c.partner_challenge_id)),
             window, marks[c.id]) for c, window in windows]


def render_summary(title: str, rows, name, page: int = 0, page_size: int = PAGE_SIZE):
    page = max(0, min(page, (len(rows) - 1) // page_size))
    lines = [f"📊 <b>{escape(title)}</b>"]
    batch = rows[page * page_size:(page + 1) * page_size]
    for challenge, progress, _, _ in batch:
        label = escape(name(challenge)[:100])
        legacy = "*" if progress.legacy_fail else ""
        lines.append(
            f"<b>{label}</b>\n"
            f"✅ {progress.success} получилось · ↩️ {progress.fail} не получилось{legacy}\n"
            f"⏭ {progress.skip} пропуск · ⬜ {progress.missing} без отметки\n"
            f"🔥 Лучшая {'общая ' if challenge.partner_challenge_id else ''}серия: "
            f"{progress.best} {days_word(progress.best)}"
        )
    if not batch:
        lines.append("За этот период нет челленджей.")
    if any(p.legacy_fail for _, p, _, _ in batch):
        lines.append("* В старых записях автоотметки не отличались от ручных.")
    if len(rows) > page_size:
        lines.append(f"Страница {page + 1} из {(len(rows) + page_size - 1) // page_size}")
    return "\n\n".join(lines), page, batch


def days_word(n: int) -> str:
    return "дней" if 11 <= n % 100 <= 14 else {1: "день", 2: "дня", 3: "дня", 4: "дня"}.get(n % 10, "дней")


def render_calendar(name: str, first: date, last: date, window, marks) -> str:
    lines = [f"🗓 <b>{escape(name[:100])}</b> · {MONTHS[first.month - 1]} {first.year}", ""]
    row = ["      "] * first.weekday()
    for i in range((last - first).days + 1):
        d = first + timedelta(days=i)
        status = ICONS[day_kind(marks.get(d))] if window[0] <= d <= window[1] else "·"
        row.append(f"{d.day:02d}{status}")
        if len(row) == 7:
            lines.append("  ".join(row))
            row = []
    if row:
        lines.append("  ".join(row))
    lines.extend(["", "🟩 получилось · 🟥 не получилось", "🟨 пропуск · ⬜ без отметки · точка = вне периода"])
    return "\n".join(lines)


async def reserve_monthly_report(session, telegram_id, now, name):
    """Claim the period before sending, so overlapping deploys cannot resend."""
    async with session.begin():
        user = (await session.execute(
            select(User).where(User.telegram_id == telegram_id).with_for_update()
        )).scalar_one_or_none()
        if user is None or not user.monthly_reports_enabled:
            return None
        month = report_due(now, user.utc_offset)
        if month is None or user.last_monthly_report_for == month:
            return None
        first, last = month_bounds(month)
        rows = await load_progress(session, user.id, first, last)
        user.last_monthly_report_for = month
        if not rows:
            return None
        title = f"{MONTHS[month.month - 1]} {month.year}"
        page_size = min(20, len(rows))
        while True:
            text, _, _ = render_summary(title, rows, name, page_size=page_size)
            if len(text.encode("utf-16-le")) // 2 <= 3800 or page_size == 1:
                break
            page_size -= 1
        return text, month, user.silent_mode
