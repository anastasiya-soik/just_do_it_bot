from aiogram import Bot
from aiogram.types import (
    BotCommand, KeyboardButton, ReplyKeyboardMarkup,
    InlineKeyboardButton, InlineKeyboardMarkup
)
from models import DayStatus

BTN_MY_CHALLENGES = "📊 мой прогресс"
BTN_NEW_CHALLENGE  = "🎯 новый челлендж"
BTN_EDIT_HISTORY   = "📝 поправить день"
BTN_SETTINGS       = "⚙️ настройки"
BTN_CHECKIN_YESTERDAY = "✅ отметить вчера"
BTN_ARCHIVE        = "🏆 архив побед"

def main_menu_keyboard(show_checkin: bool = False, show_archive: bool = False) -> ReplyKeyboardMarkup:
    rows = [
        [KeyboardButton(text=BTN_MY_CHALLENGES), KeyboardButton(text=BTN_NEW_CHALLENGE)],
        [KeyboardButton(text=BTN_EDIT_HISTORY),  KeyboardButton(text=BTN_SETTINGS)],
    ]
    if show_checkin:
        rows.insert(0, [KeyboardButton(text=BTN_CHECKIN_YESTERDAY)])
    if show_archive:
        rows.append([KeyboardButton(text=BTN_ARCHIVE)])
    return ReplyKeyboardMarkup(
        keyboard=rows, resize_keyboard=True, input_field_placeholder="Выбери действие или напиши мне"
    )

def start_date_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="сегодня",                  callback_data="start_today")],
        [InlineKeyboardButton(text="выбрать свою дату старта", callback_data="start_custom")],
        [InlineKeyboardButton(text="❌ отмена",                callback_data="close_settings")],
    ])

def settings_keyboard(
    silent: bool, policy: DayStatus, time: str, daily_facts: bool = True, monthly_reports: bool = True
) -> InlineKeyboardMarkup:
    sound = "🔇 Звук: выкл." if silent else "🔊 Звук: вкл."
    fact_state = "вкл." if daily_facts else "выкл."
    month_state = "вкл." if monthly_reports else "выкл."
    policy_val = policy.value if hasattr(policy, "value") else policy
    p_icon = "⚠️ срыв" if policy_val == DayStatus.fail.value else "⏭ пропуск"
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"⏰ Напоминание: {time}",      callback_data="set_time_prompt")],
        [InlineKeyboardButton(text="🌍 Часовой пояс",           callback_data="set_tz_prompt")],
        [InlineKeyboardButton(text=sound,      callback_data="toggle_silent")],
        [InlineKeyboardButton(text=f"✨ Факт дня: {fact_state}", callback_data="toggle_daily_facts")],
        [InlineKeyboardButton(text=f"📊 Отчет за месяц: {month_state}", callback_data="toggle_monthly_reports")],
        [InlineKeyboardButton(text=f"🔄 если забыл: {p_icon}", callback_data="toggle_policy")],
        [InlineKeyboardButton(text="🧊 купить заморозки",       callback_data="buy_freeze_menu")],
        [InlineKeyboardButton(text="❌ закрыть",                callback_data="close_settings")],
    ])

def freeze_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🧊 1 заморозка — 15 ⭐️",  callback_data="buy_freeze_1")],
        [InlineKeyboardButton(text="🧊🧊🧊 3 заморозки — 30 ⭐️", callback_data="buy_freeze_3")],
        [InlineKeyboardButton(text="❌ отмена",                 callback_data="close_settings")],
    ])

def onboarding_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🚀 первый челлендж", callback_data="onboarding_start")],
        [InlineKeyboardButton(text="📖 как это работает", callback_data="onboarding_guide")],
    ])

async def set_main_menu(bot: Bot, admin_id: int = 0) -> None:
    from aiogram.types import BotCommandScopeDefault, BotCommandScopeChat

    user_commands = [
        BotCommand(command="/start",    description="меню"),
        BotCommand(command="/help",     description="как пользоваться"),
        BotCommand(command="/faq",      description="частые вопросы"),
        BotCommand(command="/fact",     description="факт дня по требованию"),
        BotCommand(command="/feedback", description="сообщить о баге или идее"),
        BotCommand(command="/cancel",   description="отмена"),
    ]
    admin_commands = user_commands + [
        BotCommand(command="/broadcast",    description="рассылка"),
        BotCommand(command="/stats_admin",  description="статистика"),
        BotCommand(command="/premium_on",   description="выдать премиум"),
        BotCommand(command="/premium_off",  description="снять премиум"),
        BotCommand(command="/premium_list", description="список премиум"),
    ]

    await bot.set_my_commands(user_commands, scope=BotCommandScopeDefault())
    if admin_id:
        await bot.set_my_commands(admin_commands, scope=BotCommandScopeChat(chat_id=admin_id))