import os
import json
import logging
import random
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
TZ = ZoneInfo("Europe/Riga")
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
    "Сделай сегодня то, что другие не хотят, завтра будешь жить так, как другие не могут.",
    "Боль временна. Победа вечна. — Лэнс Армстронг",
    "Думайте масштабно и не слушайте тех, кто говорит, что это невозможно. — Тим Феррис",
    "Жизнь на 10% состоит из того, что с вами происходит, и на 90% из того, как вы на это реагируете.",
    "Трудности — это возможности в рабочей одежде. — Генри Кайзер",
    "Всё, что ум может представить и во что поверить, он способен достичь. — Наполеон Хилл",
    "Лучший способ предсказать будущее — создать его. — Питер Друкер",
    "Не важно, как медленно ты идёшь, главное — не останавливаться. — Конфуций",
    "Верь, что можешь — и ты уже на полпути. — Теодор Рузвельт",
    "Успех обычно приходит к тем, кто слишком занят, чтобы его искать.",
    "Вы не проигрываете — вы либо побеждаете, либо учитесь. — Нельсон Мандела",
    "Секрет успеха — начать. — Марк Твен",
    "Амбиции — это первый шаг к успеху.",
    "Упорство — это не долгий забег, это много коротких забегов один за другим.",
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
    "Никогда не поздно стать тем, кем ты мог бы быть.",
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

WEEKLY_TASKS = [
    ("podarok",      "🎁 Подарок девушке",           None),
    ("podarok_gf",   "💝 Порадовать девушку",         None),
    ("trener",       "🎾 Тренировка с тренером",      None),
    ("igra_padel",   "🏓 Игра в падел",               None),
    ("rabota_igra",  "📹 30 мин работа над игрой",     None),
    ("plan_nedeli",  "📋 План на неделю",              0),
    ("urok_angl",    "🇬🇧 Урок английского",           None),
    ("test_mon",     "💉 Тестостерон (пн)",            0),
    ("test_thu",     "💉 Тестостерон (чт)",            3),
]

# Недельные задачи которые показываем в чек-листе по чт и вс
WEEKLY_IN_DAILY_KEYS = {k for k, _, _ in WEEKLY_TASKS}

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

def month_str() -> str:
    d = date.today()
    return f"{d.year}-{d.month:02d}"

def mark_task(uid: int, task_key: str, task_type: str):
    data = load_data()
    user = get_user(data, uid)
    if task_type == "daily":
        user["daily"].setdefault(today_str(), {})[task_key] = True
    else:
        user["weekly"].setdefault(week_str(), {})[task_key] = True
    save_data(data)

def unmark_task(uid: int, task_key: str, task_type: str):
    data = load_data()
    user = get_user(data, uid)
    if task_type == "daily":
        user["daily"].get(today_str(), {}).pop(task_key, None)
    else:
        user["weekly"].get(week_str(), {}).pop(task_key, None)
    save_data(data)

def is_done(uid: int, task_key: str, task_type: str) -> bool:
    data = load_data()
    user = get_user(data, uid)
    if task_type == "daily":
        return user["daily"].get(today_str(), {}).get(task_key, False)
    else:
        return user["weekly"].get(week_str(), {}).get(task_key, False)

def show_weekly_in_daily() -> bool:
    """Показывать недельные задачи в ежедневном чек-листе по чт (3) и вс (6)."""
    return date.today().weekday() in (3, 6)

# ──────────────────────────────────────────────
# Клавиатуры
# ──────────────────────────────────────────────
def build_section_keyboard(uid: int, section: str) -> InlineKeyboardMarkup:
    tasks = DAILY_TASKS[section]
    rows = []
    for key, label in tasks:
        done = is_done(uid, key, "daily")
        prefix = "✅ " if done else "☐ "
        cb = f"toggle_daily|{section}|{key}"
        rows.append([InlineKeyboardButton(prefix + label, callback_data=cb)])

    # По чт и вс добавляем недельные задачи прямо в чек-лист вечера
    if section == "evening" and show_weekly_in_daily():
        rows.append([InlineKeyboardButton("── 📋 Недельные ──", callback_data="noop")])
        for key, label, _ in WEEKLY_TASKS:
            done = is_done(uid, key, "weekly")
            prefix = "✅ " if done else "☐ "
            cb = f"toggle_weekly_inline|{key}|{section}"
            rows.append([InlineKeyboardButton(prefix + label, callback_data=cb)])

    rows.append([
        InlineKeyboardButton("📊 Статистика", callback_data="stats"),
        InlineKeyboardButton("📋 Вся неделя", callback_data="weekly_menu"),
    ])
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
    # Сразу открываем утренний чек-лист
    uid = update.effective_user.id
    data = load_data()
    get_user(data, uid)
    save_data(data)
    await update.message.reply_text(
        "👋 Привет! Я твой персональный чек-лист бот.\n\n"
        "Команды:\n"
        "/morning — утренний чек-лист\n"
        "/day — дневной чек-лист\n"
        "/evening — вечерний чек-лист\n"
        "/weekly — недельные задачи\n"
        "/stats — статистика\n"
    )
    # Сразу показываем утренний чек-лист
    await send_section(update.message, uid, "morning")

async def send_section(update_or_msg, uid: int, section: str, edit=False):
    title = section_title(section)
    extra = ""
    if section == "evening" and show_weekly_in_daily():
        extra = " (+ недельные задачи)"
    text = f"{title}{extra} — отметь выполненное:"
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
    text = build_daily_stats_text(uid, days=7)
    await update.message.reply_text(text, parse_mode="HTML")

# ──────────────────────────────────────────────
# Callbacks
# ──────────────────────────────────────────────
async def on_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = update.effective_user.id
    data_cb = q.data

    if data_cb == "noop":
        return

    elif data_cb.startswith("toggle_daily|"):
        _, section, key = data_cb.split("|")
        if is_done(uid, key, "daily"):
            unmark_task(uid, key, "daily")
        else:
            mark_task(uid, key, "daily")
        await send_section(q, uid, section, edit=True)

    elif data_cb.startswith("toggle_weekly_inline|"):
        _, key, section = data_cb.split("|")
        if is_done(uid, key, "weekly"):
            unmark_task(uid, key, "weekly")
        else:
            mark_task(uid, key, "weekly")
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
        text = build_daily_stats_text(uid, days=7)
        await q.edit_message_text(text, parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("◀️ Назад", callback_data="back_main")
            ]]))

# ──────────────────────────────────────────────
# Статистика
# ──────────────────────────────────────────────
def build_daily_stats_text(uid: int, days: int = 7) -> str:
    data = load_data()
    user = get_user(data, uid)
    all_daily_keys = [k for section in DAILY_TASKS.values() for k, _ in section]
    labels = {k: l for section in DAILY_TASKS.values() for k, l in section}

    lines = [f"<b>📊 Статистика за последние {days} дней</b>\n"]
    task_counts = {k: 0 for k in all_daily_keys}

    for i in range(days):
        d = (date.today() - timedelta(days=i)).isoformat()
        day_data = user["daily"].get(d, {})
        for k in all_daily_keys:
            if day_data.get(k):
                task_counts[k] += 1

    for k in all_daily_keys:
        cnt = task_counts[k]
        bar = "🟩" * cnt + "⬜" * (days - cnt)
        lines.append(f"{labels[k]}: {bar} {cnt}/{days}")

    total_done = sum(task_counts.values())
    total_possible = len(all_daily_keys) * days
    pct = round(total_done / total_possible * 100) if total_possible else 0
    lines.append(f"\n<b>Итого: {total_done}/{total_possible} ({pct}%)</b>")

    # Недельные
    lines.append("\n<b>📋 Недельные задачи (эта неделя)</b>")
    week_data = user["weekly"].get(week_str(), {})
    done_w = sum(1 for k, _, _ in WEEKLY_TASKS if week_data.get(k))
    total_w = len(WEEKLY_TASKS)
    for key, label, _ in WEEKLY_TASKS:
        done = week_data.get(key, False)
        lines.append(("✅ " if done else "☐ ") + label)
    lines.append(f"\n<b>Недельные: {done_w}/{total_w}</b>")

    return "\n".join(lines)

def build_weekly_stats_text(uid: int) -> str:
    data = load_data()
    user = get_user(data, uid)
    all_daily_keys = [k for section in DAILY_TASKS.values() for k, _ in section]

    lines = ["<b>📊 Итоги недели</b>\n"]

    # Ежедневные за 7 дней
    total_done = 0
    total_possible = len(all_daily_keys) * 7
    for i in range(7):
        d = (date.today() - timedelta(days=i)).isoformat()
        day_data = user["daily"].get(d, {})
        total_done += sum(1 for k in all_daily_keys if day_data.get(k))

    pct = round(total_done / total_possible * 100) if total_possible else 0
    lines.append(f"Ежедневные задачи: <b>{total_done}/{total_possible} ({pct}%)</b>")

    # Недельные
    week_data = user["weekly"].get(week_str(), {})
    done_w = sum(1 for k, _, _ in WEEKLY_TASKS if week_data.get(k))
    total_w = len(WEEKLY_TASKS)
    pct_w = round(done_w / total_w * 100) if total_w else 0
    lines.append(f"Недельные задачи: <b>{done_w}/{total_w} ({pct_w}%)</b>\n")

    for key, label, _ in WEEKLY_TASKS:
        done = week_data.get(key, False)
        lines.append(("✅ " if done else "❌ ") + label)

    overall = round((total_done + done_w) / (total_possible + total_w) * 100) if (total_possible + total_w) else 0
    lines.append(f"\n<b>🏆 Общий результат недели: {overall}%</b>")
    return "\n".join(lines)

def build_monthly_stats_text(uid: int) -> str:
    data = load_data()
    user = get_user(data, uid)
    all_daily_keys = [k for section in DAILY_TASKS.values() for k, _ in section]

    today = date.today()
    # Первый день текущего месяца
    first_day = today.replace(day=1)
    days_passed = (today - first_day).days + 1

    lines = [f"<b>📅 Итоги месяца ({today.strftime('%B %Y')})</b>\n"]

    total_done = 0
    total_possible = len(all_daily_keys) * days_passed
    for i in range(days_passed):
        d = (first_day + timedelta(days=i)).isoformat()
        day_data = user["daily"].get(d, {})
        total_done += sum(1 for k in all_daily_keys if day_data.get(k))

    pct = round(total_done / total_possible * 100) if total_possible else 0
    lines.append(f"Ежедневные задачи: <b>{total_done}/{total_possible} ({pct}%)</b>")
    lines.append(f"Дней в месяце отслежено: {days_passed}")

    # Недельные за месяц (все недели текущего месяца)
    weekly_done = 0
    weekly_total = 0
    d = first_day
    seen_weeks = set()
    while d <= today:
        mon = d - timedelta(days=d.weekday())
        wk = mon.isoformat()
        if wk not in seen_weeks:
            seen_weeks.add(wk)
            week_data = user["weekly"].get(wk, {})
            weekly_done += sum(1 for k, _, _ in WEEKLY_TASKS if week_data.get(k))
            weekly_total += len(WEEKLY_TASKS)
        d += timedelta(days=1)

    pct_w = round(weekly_done / weekly_total * 100) if weekly_total else 0
    lines.append(f"Недельные задачи: <b>{weekly_done}/{weekly_total} ({pct_w}%)</b>")

    overall = round((total_done + weekly_done) / (total_possible + weekly_total) * 100) if (total_possible + weekly_total) else 0
    lines.append(f"\n<b>🏆 Общий результат месяца: {overall}%</b>")

    if overall >= 80:
        lines.append("🔥 Отличный месяц! Так держать!")
    elif overall >= 60:
        lines.append("💪 Хороший прогресс, есть куда расти!")
    else:
        lines.append("📈 Продолжай работать, результат будет!")

    return "\n".join(lines)

# ──────────────────────────────────────────────
# Напоминания
# ──────────────────────────────────────────────
async def reminder_morning(ctx: ContextTypes.DEFAULT_TYPE):
    quote = random.choice(QUOTES)
    data = load_data()
    for uid_str in data:
        try:
            uid = int(uid_str)
            # Шлём цитату + текст
            await ctx.bot.send_message(
                chat_id=uid,
                text=f"🌅 Доброе утро!\n\n💬 {quote}",
            )
            # Сразу разворачиваем утренний чек-лист
            kb = build_section_keyboard(uid, "morning")
            await ctx.bot.send_message(
                chat_id=uid,
                text="🌅 Утро — отметь выполненное:",
                reply_markup=kb,
            )
        except Exception as e:
            logger.warning(f"Reminder error {uid_str}: {e}")

async def reminder_day(ctx: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    for uid_str in data:
        try:
            uid = int(uid_str)
            kb = build_section_keyboard(uid, "day")
            await ctx.bot.send_message(
                chat_id=uid,
                text="☀️ День — отметь выполненное:",
                reply_markup=kb,
            )
        except Exception as e:
            logger.warning(f"Reminder error {uid_str}: {e}")

async def reminder_evening(ctx: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    for uid_str in data:
        try:
            uid = int(uid_str)
            extra = " (+ недельные задачи)" if show_weekly_in_daily() else ""
            kb = build_section_keyboard(uid, "evening")
            await ctx.bot.send_message(
                chat_id=uid,
                text=f"🌙 Вечер{extra} — отметь выполненное:",
                reply_markup=kb,
            )
        except Exception as e:
            logger.warning(f"Reminder error {uid_str}: {e}")

async def reminder_night_stats(ctx: ContextTypes.DEFAULT_TYPE):
    """23:00 — ежедневная статистика за день."""
    data = load_data()
    for uid_str in data:
        try:
            uid = int(uid_str)
            user = get_user(data, uid)
            all_daily_keys = [k for section in DAILY_TASKS.values() for k, _ in section]
            labels = {k: l for section in DAILY_TASKS.values() for k, l in section}
            day_data = user["daily"].get(today_str(), {})
            done = sum(1 for k in all_daily_keys if day_data.get(k))
            total = len(all_daily_keys)
            pct = round(done / total * 100) if total else 0

            lines = [f"<b>🌙 Итоги дня {date.today().strftime('%d.%m.%Y')}</b>\n"]
            for k in all_daily_keys:
                tick = "✅" if day_data.get(k) else "❌"
                lines.append(f"{tick} {labels[k]}")
            lines.append(f"\n<b>Выполнено: {done}/{total} ({pct}%)</b>")
            if pct == 100:
                lines.append("🏆 Идеальный день!")
            elif pct >= 70:
                lines.append("💪 Хороший день!")
            else:
                lines.append("📈 Завтра лучше!")

            await ctx.bot.send_message(chat_id=uid, text="\n".join(lines), parse_mode="HTML")
        except Exception as e:
            logger.warning(f"Night stats error {uid_str}: {e}")

async def reminder_weekly_stats(ctx: ContextTypes.DEFAULT_TYPE):
    """Воскресенье 21:00 — итоги недели."""
    data = load_data()
    for uid_str in data:
        try:
            text = build_weekly_stats_text(int(uid_str))
            await ctx.bot.send_message(chat_id=int(uid_str), text=text, parse_mode="HTML")
        except Exception as e:
            logger.warning(f"Weekly stats error {uid_str}: {e}")

async def reminder_monthly_stats(ctx: ContextTypes.DEFAULT_TYPE):
    """Последний день месяца 21:00 — итоги месяца."""
    today = date.today()
    # Проверяем что сегодня последний день месяца
    tomorrow = today + timedelta(days=1)
    if tomorrow.month == today.month:
        return  # Не последний день месяца
    data = load_data()
    for uid_str in data:
        try:
            text = build_monthly_stats_text(int(uid_str))
            await ctx.bot.send_message(chat_id=int(uid_str), text=text, parse_mode="HTML")
        except Exception as e:
            logger.warning(f"Monthly stats error {uid_str}: {e}")

async def reminder_weekly(ctx: ContextTypes.DEFAULT_TYPE):
    """Понедельник 09:00 — план на неделю."""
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
    """Пн и Чт 09:00 — тестостерон."""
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
    riga = ZoneInfo("Europe/Riga")

    def t(hhmm):
        return datetime.strptime(hhmm, "%H:%M").time().replace(tzinfo=riga)

    # Ежедневные напоминания с чек-листом
    jq.run_daily(reminder_morning, time=t("09:00"))
    jq.run_daily(reminder_day,     time=t("14:00"))
    jq.run_daily(reminder_evening, time=t("19:00"))

    # 23:00 — итоги дня
    jq.run_daily(reminder_night_stats, time=t("23:00"))

    # Понедельник 09:00 — план на неделю
    jq.run_daily(reminder_weekly, time=t("09:00"), days=(0,))

    # Тестостерон — пн и чт 09:00
    jq.run_daily(reminder_testosterone, time=t("09:00"), days=(0, 3))

    # Воскресенье 21:00 — итоги недели
    jq.run_daily(reminder_weekly_stats, time=t("21:00"), days=(6,))

    # Каждый день 21:00 — проверка конца месяца (отправит только в последний день)
    jq.run_daily(reminder_monthly_stats, time=t("21:00"))

    logger.info("Bot started!")
    app.run_polling()

if __name__ == "__main__":
    main()
