import os
import json
import logging
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ContextTypes, JobQueue
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = os.getenv("BOT_TOKEN", "8150648128:AAFAhg3EaK1dcXgltHEoxGoSHYqGUVix0rU")
TZ = ZoneInfo("Europe/Riga")  # UTC+3
DATA_FILE = "data.json"

QUOTES = [
    "Успех — это сумма небольших усилий, повторяемых день за днём. — Роберт Кольер",
    "Не жди. Время никогда не будет подходящим. — Наполеон Хилл",
    "Единственный способ делать великую работу — любить то, что делаешь. — Стив Джобс",
    "Ваше время ограничено, не тратьте его, живя чужой жизнью. — Стив Джобс",
    "Падай семь раз — вставай восемь. — Японская пословица",
    "Если вы хотите изменить мир, начните с себя. — Махатма Ганди",
    "Дисциплина — это мост между целями и достижениями. — Джим Рон",
    "Успех — это не финальная точка, неудача — не конец. Важна смелость продолжать. — Черчилль",
    "Каждый эксперт когда-то был новичком. — Хелен Хейс",
    "Не считай дни — сделай так, чтобы дни считались. — Мухаммед Али",
    "Либо вы управляете своим днём, либо день управляет вами. — Джим Рон",
    "Мотивация вас запускает, привычка вас держит. — Джим Рон",
    "Сделай сегодня то, что другие не хотят, завтра будешь жить так, как другие не могут. — Джаред Лето",
    "Боль временна. Победа вечна. — Лэнс Армстронг",
    "Думайте масштабно и не слушайте тех, кто говорит, что это невозможно. — Тим Феррис",
    "Жизнь на 10% состоит из того, что с вами происходит, и на 90% из того, как вы на это реагируете. — Чарльз Свиндолл",
    "Трудности — это возможности в рабочей одежде. — Генри Кайзер",
    "Всё, что ум может представить и во что поверить, он способен достичь. — Наполеон Хилл",
    "Лучший способ предсказать будущее — создать его. — Питер Друкер",
    "Не важно, как медленно ты идёшь, главное — не останавливаться. — Конфуций",
    "Верь, что можешь — и ты уже на полпути. — Теодор Рузвельт",
    "Успех обычно приходит к тем, кто слишком занят, чтобы его искать. — Торо",
    "Вы не проигрываете — вы либо побеждаете, либо учитесь. — Нельсон Мандела",
    "Секрет успеха — начать. — Марк Твен",
    "Амбиции — это первый шаг к успеху. — Орисон Марден",
    "Упорство — это не долгий забег, это много коротких забегов один за другим. — Уолтер Эллиот",
    "Делай что должен — и будь что будет. — Лев Толстой",
    "Чем больше я практикуюсь, тем больше мне везёт. — Гэри Плейер",
    "Если ты устал — отдохни, но не сдавайся.",
    "Великие дела делаются не силой, а настойчивостью. — Сэмюэл Джонсон",
    "Твоё тело слышит всё, что говорит твой разум.",
    "Путь в тысячу миль начинается с одного шага. — Лао Цзы",
    "Чтобы иметь то, чего никогда не имел, нужно делать то, чего никогда не делал.",
    "Сильные люди не сдаются — они находят другой путь.",
    "Каждое утро ты рождаешься заново. Важно то, что ты делаешь сегодня. — Будда",
    "Дисциплина важнее мотивации. Мотивация приходит и уходит, дисциплина остаётся.",
    "Вы становитесь тем, о чём думаете большую часть времени. — Эрл Найтингейл",
    "Никогда не поздно стать тем, кем ты мог бы быть. — Джордж Элиот",
    "Успех — это результат совершенства, тяжёлого труда и учёбы на ошибках. — Колин Пауэлл",
    "Жизнь коротка. Делай то, что важно. — Стив Джобс",
    "Хочешь изменить жизнь — измени ежедневные привычки.",
    "Инвестиции в знания дают наилучшие дивиденды. — Бенджамин Франклин",
    "Побеждают не самые сильные и не самые умные, а те, кто не останавливается.",
    "Тот, кто двигается вперёд, даже медленно, обгоняет стоящего на месте.",
    "Ты получаешь в жизни не то, чего хочешь, а то, над чем работаешь.",
    "Энергия и настойчивость покоряют всё. — Бенджамин Франклин",
    "Не бойся двигаться медленно. Бойся стоять на месте. — Китайская мудрость",
    "Мечтай масштабно. Начинай маленько. Действуй сейчас. — Робин Шарма",
    "Твоя жизнь не улучшится случайно. Она улучшится благодаря переменам.",
    "Каждый день — это новый шанс стать лучше, чем вчера.",
]

# ──────────────────────────────────────────────
# Чек-лист
# ──────────────────────────────────────────────
DAILY_TASKS = {
    "morning": [
        ("bads_morning", "💊 БАДы"),
        ("zaryadka",     "🤸 Зарядка"),
        ("ledyanoy",     "🧊 Ледяной душ"),
    ],
    "day": [
        ("kollagen", "🥛 Коллаген"),
        ("bads_day", "💊 БАДы (день)"),
    ],
    "evening": [
        ("turniki",    "🏋️ Турники"),
        ("padel_upr",  "🎾 15 мин упражнения для падела"),
        ("rastyazhka", "🧘 10 мин растяжка / мячик"),
    ],
}

# weekly_tasks: (key, label, weekday_int_or_None)
# weekday: 0=Mon … 6=Sun; None = любой день недели (просто 1×/нед)
WEEKLY_TASKS = [
    ("podarok",      "🎁 Подарок девушке",              None),
    ("podarok_gf",   "💝 Порадовать девушку",            None),
    ("trener",       "🎾 Тренировка с тренером",         None),
    ("igra_padel",   "🏓 Игра в падел",                  None),
    ("rabota_igra",  "📹 30 мин работа над игрой",        None),
    ("plan_nedeli",  "📋 План на неделю",                 0),   # понедельник
    ("urok_angl",    "🇬🇧 Урок английского",              None),
    ("test_mon",     "💉 Тестостерон (пн)",               0),   # понедельник
    ("test_thu",     "💉 Тестостерон (чт)",               3),   # четверг
]


# ──────────────────────────────────────────────
# Хранилище
# ──────────────────────────────────────────────
def load_data() -> dict:
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_data(data: dict):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_user(data: dict, uid: int) -> dict:
    key = str(uid)
    if key not in data:
        data[key] = {"daily": {}, "weekly": {}}
    return data[key]

def today_str() -> str:
    return date.today().isoformat()

def week_str() -> str:
    d = date.today()
    mon = d - timedelta(days=d.weekday())
    return mon.isoformat()

def mark_task(uid: int, task_key: str, task_type: str):
    data = load_data()
    user = get_user(data, uid)
    if task_type == "daily":
        day = today_str()
        user["daily"].setdefault(day, {})[task_key] = True
    else:
        week = week_str()
        user["weekly"].setdefault(week, {})[task_key] = True
    save_data(data)

def unmark_task(uid: int, task_key: str, task_type: str):
    data = load_data()
    user = get_user(data, uid)
    if task_type == "daily":
        day = today_str()
        user["daily"].get(day, {}).pop(task_key, None)
    else:
        week = week_str()
        user["weekly"].get(week, {}).pop(task_key, None)
    save_data(data)

def is_done(uid: int, task_key: str, task_type: str) -> bool:
    data = load_data()
    user = get_user(data, uid)
    if task_type == "daily":
        return user["daily"].get(today_str(), {}).get(task_key, False)
    else:
        return user["weekly"].get(week_str(), {}).get(task_key, False)


# ──────────────────────────────────────────────
# Клавиатуры
# ──────────────────────────────────────────────
def build_section_keyboard(uid: int, section: str) -> InlineKeyboardMarkup:
    """Клавиатура для одной секции дневного чек-листа."""
    tasks = DAILY_TASKS[section]
    rows = []
    for key, label in tasks:
        done = is_done(uid, key, "daily")
        prefix = "✅ " if done else "☐ "
        cb = f"toggle_daily|{section}|{key}"
        rows.append([InlineKeyboardButton(prefix + label, callback_data=cb)])
    rows.append([InlineKeyboardButton("📊 Статистика", callback_data="stats"),
                 InlineKeyboardButton("📋 Вся неделя", callback_data="weekly_menu")])
    return InlineKeyboardMarkup(rows)

def build_weekly_keyboard(uid: int) -> InlineKeyboardMarkup:
    rows = []
    for key, label, _ in WEEKLY_TASKS:
        done = is_done(uid, key, "weekly")
        prefix = "✅ " if done else "☐ "
        cb = f"toggle_weekly|{key}"
        rows.append([InlineKeyboardButton(prefix + label, callback_data=cb)])
    rows.append([InlineKeyboardButton("◀️ Назад", callback_data="back_main")])
    return InlineKeyboardMarkup(rows)

def section_title(section: str) -> str:
    return {"morning": "🌅 Утро", "day": "☀️ День", "evening": "🌙 Вечер"}[section]


# ──────────────────────────────────────────────
# Команды
# ──────────────────────────────────────────────
async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Привет! Я твой персональный чек-лист бот.\n\n"
        "Команды:\n"
        "/morning — утренний чек-лист\n"
        "/day — дневной чек-лист\n"
        "/evening — вечерний чек-лист\n"
        "/weekly — недельные задачи\n"
        "/stats — статистика\n"
    )

async def send_section(update_or_msg, uid: int, section: str, edit=False):
    title = section_title(section)
    text = f"{title} — отметь выполненное:"
    kb = build_section_keyboard(uid, section)
    if edit:
        await update_or_msg.edit_message_text(text, reply_markup=kb)
    else:
        await update_or_msg.reply_text(text, reply_markup=kb)

async def cmd_morning(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await send_section(update.message, update.effective_user.id, "morning")

async def cmd_day(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await send_section(update.message, update.effective_user.id, "day")

async def cmd_evening(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await send_section(update.message, update.effective_user.id, "evening")

async def cmd_weekly(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    await update.message.reply_text(
        "📋 Недельные задачи — отметь выполненное:",
        reply_markup=build_weekly_keyboard(uid)
    )

async def cmd_stats(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    text = build_stats_text(uid)
    await update.message.reply_text(text, parse_mode="HTML")


# ──────────────────────────────────────────────
# Callbacks (кнопки)
# ──────────────────────────────────────────────
async def on_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = update.effective_user.id
    data_cb = q.data

    if data_cb.startswith("toggle_daily|"):
        _, section, key = data_cb.split("|")
        if is_done(uid, key, "daily"):
            unmark_task(uid, key, "daily")
        else:
            mark_task(uid, key, "daily")
        await send_section(q, uid, section, edit=True)

    elif data_cb.startswith("toggle_weekly|"):
        _, key = data_cb.split("|")
        if is_done(uid, key, "weekly"):
            unmark_task(uid, key, "weekly")
        else:
            mark_task(uid, key, "weekly")
        await q.edit_message_text(
            "📋 Недельные задачи — отметь выполненное:",
            reply_markup=build_weekly_keyboard(uid)
        )

    elif data_cb == "weekly_menu":
        await q.edit_message_text(
            "📋 Недельные задачи — отметь выполненное:",
            reply_markup=build_weekly_keyboard(uid)
        )

    elif data_cb == "back_main":
        await send_section(q, uid, "morning", edit=True)

    elif data_cb == "stats":
        text = build_stats_text(uid)
        await q.edit_message_text(text, parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("◀️ Назад", callback_data="back_main")
            ]]))


# ──────────────────────────────────────────────
# Статистика
# ──────────────────────────────────────────────
def build_stats_text(uid: int) -> str:
    data = load_data()
    user = get_user(data, uid)

    # Последние 7 дней
    lines = ["<b>📊 Статистика за последние 7 дней</b>\n"]
    all_daily_keys = [k for section in DAILY_TASKS.values() for k, _ in section]
    labels = {k: l for section in DAILY_TASKS.values() for k, l in section}
    total_possible = len(all_daily_keys) * 7

    task_counts = {k: 0 for k in all_daily_keys}
    for i in range(7):
        d = (date.today() - timedelta(days=i)).isoformat()
        day_data = user["daily"].get(d, {})
        for k in all_daily_keys:
            if day_data.get(k):
                task_counts[k] += 1

    for k in all_daily_keys:
        cnt = task_counts[k]
        bar = "🟩" * cnt + "⬜" * (7 - cnt)
        lines.append(f"{labels[k]}: {bar} {cnt}/7")

    total_done = sum(task_counts.values())
    pct = round(total_done / total_possible * 100) if total_possible else 0
    lines.append(f"\n<b>Итого: {total_done}/{total_possible} ({pct}%)</b>")

    # Недельные
    lines.append("\n<b>📋 Недельные задачи (эта неделя)</b>")
    week = week_str()
    week_data = user["weekly"].get(week, {})
    for key, label, _ in WEEKLY_TASKS:
        done = week_data.get(key, False)
        lines.append(("✅ " if done else "☐ ") + label)

    return "\n".join(lines)


# ──────────────────────────────────────────────
# Напоминания по расписанию
# ──────────────────────────────────────────────
async def reminder_morning(ctx: ContextTypes.DEFAULT_TYPE):
    import random
    quote = random.choice(QUOTES)
    data = load_data()
    for uid_str in data:
        try:
            await ctx.bot.send_message(
                chat_id=int(uid_str),
                text=f"🌅 Доброе утро!\n\n💬 {quote}\n\n👉 Время утреннего чек-листа /morning",
            )
        except Exception as e:
            logger.warning(f"Reminder error {uid_str}: {e}")

async def reminder_day(ctx: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    for uid_str in data:
        try:
            await ctx.bot.send_message(
                chat_id=int(uid_str),
                text="☀️ День в разгаре! Не забудь коллаген и БАДы. /day",
            )
        except Exception as e:
            logger.warning(f"Reminder error {uid_str}: {e}")

async def reminder_evening(ctx: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    for uid_str in data:
        try:
            await ctx.bot.send_message(
                chat_id=int(uid_str),
                text="🌙 Вечер! Пора турники, падел и растяжка. /evening",
            )
        except Exception as e:
            logger.warning(f"Reminder error {uid_str}: {e}")

async def reminder_weekly(ctx: ContextTypes.DEFAULT_TYPE):
    """Понедельник 09:00 — напоминание о плане на неделю + недельных задачах."""
    data = load_data()
    for uid_str in data:
        try:
            await ctx.bot.send_message(
                chat_id=int(uid_str),
                text="📋 Новая неделя! Составь план и отметь недельные задачи. /weekly",
            )
        except Exception as e:
            logger.warning(f"Weekly reminder error {uid_str}: {e}")

async def reminder_testosterone(ctx: ContextTypes.DEFAULT_TYPE):
    """Пн и Чт 09:00 — напоминание о тестостероне."""
    data = load_data()
    for uid_str in data:
        try:
            await ctx.bot.send_message(
                chat_id=int(uid_str),
                text="💉 Не забудь укол тестостерона сегодня! Отметь в /weekly",
            )
        except Exception as e:
            logger.warning(f"Testosterone reminder error {uid_str}: {e}")


# ──────────────────────────────────────────────
# Запуск
# ──────────────────────────────────────────────
def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("morning", cmd_morning))
    app.add_handler(CommandHandler("day", cmd_day))
    app.add_handler(CommandHandler("evening", cmd_evening))
    app.add_handler(CommandHandler("weekly", cmd_weekly))
    app.add_handler(CommandHandler("stats", cmd_stats))
    app.add_handler(CallbackQueryHandler(on_callback))

    jq: JobQueue = app.job_queue

    # Ежедневные напоминания (Рига = UTC+3, поэтому -3 часа для UTC)
    # 9:00 Рига = 06:00 UTC, 14:00 Рига = 11:00 UTC, 19:00 Рига = 16:00 UTC
    from zoneinfo import ZoneInfo as ZI
    riga = ZI("Europe/Riga")
    jq.run_daily(reminder_morning, time=datetime.strptime("09:00", "%H:%M").time().replace(tzinfo=riga))
    jq.run_daily(reminder_day,     time=datetime.strptime("14:00", "%H:%M").time().replace(tzinfo=riga))
    jq.run_daily(reminder_evening, time=datetime.strptime("19:00", "%H:%M").time().replace(tzinfo=riga))

    # Еженедельное — понедельник 09:00 Рига
    jq.run_daily(
        reminder_weekly,
        time=datetime.strptime("09:00", "%H:%M").time().replace(tzinfo=riga),
        days=(0,),  # Monday
    )

    # Тестостерон — понедельник и четверг 09:00 Рига
    jq.run_daily(
        reminder_testosterone,
        time=datetime.strptime("09:00", "%H:%M").time().replace(tzinfo=riga),
        days=(0, 3),  # Monday, Thursday
    )

    logger.info("Bot started!")
    app.run_polling()

if __name__ == "__main__":
    main()
