# 🎯 just do it — Habit Tracker Bot

Telegram bot for breaking bad habits. Track streaks, get AI coaching, earn stars.

[Bot](https://t.me/just_never_do_it_bot)

---

## Features

- Daily check-ins with win/fail buttons
- Streak tracking (7/14/30/60/100 day milestones)
- Freezes (lives) to save streaks when you slip
- AI coach (Google Gemini) responds with encouragement, adapting to how you write and to your streak
- Gentle AI nudge when you forget to check in
- Sourced daily facts at 10:00 local time, with an opt-out in settings. `/fact` shares the same persistent, per-user history; once the catalog is exhausted, no old facts are recycled.
- Weekly digest with AI commentary
- Monthly per-challenge report on the 1st at 19:00 local time (optional), plus 7-day and monthly views with a calendar in My Progress
- Gamification: XP, ranks, heatmap of last 7 days
- Telegram Stars for premium (custom challenges, extra freezes)
- History editor (fix past days)

---

## Tech

**Bot:** aiogram 3, FSM via Redis  
**Database:** SQLAlchemy 2 (async), PostgreSQL  
**AI:** Google Gemini 2.5 Flash Lite  
**Scheduling:** APScheduler for checks/stats  
**Deploy:** Railway

---

## Setup

```bash
git clone https://github.com/anastasiya-soik/just_do_it_bot.git
cd just_do_it_bot
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python main.py
```

## Docker

```bash
docker build -t just_do_it_bot .
docker run --env-file .env just_do_it_bot
```

## Test

```bash
python -m pytest tests/ -v
```

---

## Env Vars

```
BOT_TOKEN=<from-botfather>
ADMIN_ID=<your-telegram-id>
DATABASE_URL=postgresql://user:password@host:5432/dbname
REDIS_URL=redis://localhost:6379 (optional)
GEMINI_API_KEY=<from-aistudio.google.com> (optional)
SENTRY_DSN=<optional>
```

---

## Deploy

Auto-deploy from `main` branch to Railway. Requires a PostgreSQL database (`DATABASE_URL`).

---

## About

Testing gamification + AI coaching for habit forming. One of my experiments. Star if useful! ⭐

License: MIT

---
---

# 🎯 just do it — Трекер привычек

Telegram бот для отказа от вредных привычек. Стрики, AI-коуч, Telegram Stars.

[Бот](https://t.me/just_never_do_it_bot)

---

## Что умеет

- Ежедневные чеки с кнопками «победа» / «срыв»
- Отслеживание стриков (вехи 7/14/30/60/100 дней)
- Заморозки (жизни) для спасения стрика при срыве
- AI-коуч (Google Gemini) с поддерживающими ответами — подстраивается под манеру речи и стрик
- Мягкое AI-напоминание, если забыл отметиться
- Факт со ссылкой на источник в 10:00 по местному времени. Рассылку можно отключить в настройках. Команда `/fact` использует ту же историю, поэтому факты не повторяются, даже после перезапуска.
- Еженедельная сводка с AI-комментарием
- Сводка за месяц по челленджам 1-го числа в 19:00 по местному времени. В «Моем прогрессе» доступны 7 дней, месяц и календарь, рассылка отключается отдельно.
- Геймификация: XP, ранги, тепловая карта за 7 дней
- Telegram Stars для премиума (свои челленджи, доп заморозки)
- Редактор истории (переправить прошедший день)

---

## Стек

**Бот:** aiogram 3, FSM через Redis  
**БД:** SQLAlchemy 2 (async), PostgreSQL  
**AI:** Google Gemini 2.5 Flash Lite  
**Планировщик:** APScheduler для чеков/статистики  
**Деплой:** Railway

---

## Запуск

```bash
git clone https://github.com/anastasiya-soik/just_do_it_bot.git
cd just_do_it_bot
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python main.py
```

## Docker

```bash
docker build -t just_do_it_bot .
docker run --env-file .env just_do_it_bot
```

## Тесты

```bash
python -m pytest tests/ -v
```

---

## Переменные

```
BOT_TOKEN=<от-botfather>
ADMIN_ID=<твой-telegram-id>
DATABASE_URL=postgresql://user:password@host:5432/dbname
REDIS_URL=redis://localhost:6379 (опционально)
GEMINI_API_KEY=<из-aistudio.google.com> (опционально)
SENTRY_DSN=<опционально>
```

---

## Деплой

Auto-deploy из branch `main` в Railway. Нужна база PostgreSQL (`DATABASE_URL`).

---

## О проекте

Тестирую геймификацию + AI-коуч для формирования привычек. Один из экспериментов. Звёздочку если помогает! ⭐

Лицензия: MIT
