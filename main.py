#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
KUAF IT va Ijtimoiy-gumanitar fakulteti Murojaat boti (TeleBot versiyasi)
- Kutubxona: pyTelegramBotAPI (telebot)
- 3 til: UZ, RU, EN
- /start -> til tanlash -> salomlashuv -> murojaat yozish
- Xabarlar admin guruhiga (ADMIN_GROUP_ID) va ADMIN_IDS dagi har bir admin DM iga boradi
- Admin panel (/admin): Statistika, Excel eksport, Hisobotlarni tozalash
- ENV: BOT_TOKEN, ADMIN_IDS, ADMIN_GROUP_ID
"""

import os
import json
import logging
from datetime import datetime, timezone
from typing import Dict, Any, List

from dotenv import load_dotenv
import telebot
from telebot import types

# ---------------- Logging ----------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger("kuaf-telebot")

# ---------------- Env ----------------
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_IDS = [int(x.strip()) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip().isdigit()]
ADMIN_GROUP_ID = int(os.getenv("ADMIN_GROUP_ID", "0"))

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN .env da ko'rsatilmagan")
if not ADMIN_IDS:
    logger.warning("ADMIN_IDS bo'sh! Admin panelga hech kim kira olmaydi.")
if not ADMIN_GROUP_ID:
    logger.warning("ADMIN_GROUP_ID o'rnatilmagan (guruhga yuborilmaydi).")

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")

# ---------------- Constants & i18n ----------------
FACULTY_TITLE = "📌 IT va ijtimoiy-gumanitar fakulteti"
DEKAN_LINE = "Dadabayev Sardorbek Usmanovich – Dekan"
PHONE_LINE = "☎️ +998-94-561-11-18"
TAG_LINE = "😎 @sdueco"

MESSAGES = {
    "UZ": {
        "lang_name": "O‘zbekcha",
        "start_title": "Tilni tanlang / Выберите язык / Choose language",
        "hello": f"{FACULTY_TITLE}\n{DEKAN_LINE}\n{PHONE_LINE}\n{TAG_LINE}\n\ndekani murojaat botiga xush kelibsiz!",
        "ask_message": "Murojaatingizni to‘liq yuboring (masalan: bog‘lanish uchun telefon raqam ham yozib qoldirishingiz mumkin).",
        "received": "Murojaatingiz qabul qilindi! Xabar yuborildi ✅",
        "admin_new": "🆕 Yangi murojaat!",
        "admin_panel": "Admin panel",
        "not_admin": "Bu buyruq faqat adminlar uchun.",
        "btn_stats": "📊 Statistika",
        "btn_export": "📥 Excel eksport",
        "btn_clear": "🧹 Hisobotlarni tozalash",
        "stats": "Statistika:\n— Jami foydalanuvchilar: {users}\n— Jami murojaatlar: {reports}\n— Bugungi murojaatlar: {today}",
        "export_done": "Excel fayl yaratildi va yuborildi.",
        "cleared": "Barcha murojaatlar tozalandi.",
        "changed_lang": "Til o‘rnatildi: O‘zbekcha.",
        "btn_change_lang": "🌐 Tilni o‘zgartirish",
        "prompt_after_lang": "Quyida murojaatingizni yozib yuboring."
    },
    "RU": {
        "lang_name": "Русский",
        "start_title": "Tilni tanlang / Выберите язык / Choose language",
        "hello": f"{FACULTY_TITLE}\n{DEKAN_LINE}\n{PHONE_LINE}\n{TAG_LINE}\n\nДобро пожаловать в бот деканата для обращений!",
        "ask_message": "Отправьте свое обращение полностью (можете указать номер телефона для связи).",
        "received": "Ваше обращение принято! Сообщение отправлено ✅",
        "admin_new": "🆕 Новое обращение!",
        "admin_panel": "Панель администратора",
        "not_admin": "Эта команда только для администраторов.",
        "btn_stats": "📊 Статистика",
        "btn_export": "📥 Экспорт в Excel",
        "btn_clear": "🧹 Очистить отчеты",
        "stats": "Статистика:\n— Всего пользователей: {users}\n— Всего обращений: {reports}\n— Сегодня обращений: {today}",
        "export_done": "Файл Excel создан и отправлен.",
        "cleared": "Все обращения очищены.",
        "changed_lang": "Язык установлен: Русский.",
        "btn_change_lang": "🌐 Сменить язык",
        "prompt_after_lang": "Пожалуйста, отправьте ваше обращение ниже."
    },
    "EN": {
        "lang_name": "English",
        "start_title": "Tilni tanlang / Выберите язык / Choose language",
        "hello": f"{FACULTY_TITLE}\n{DEKAN_LINE}\n{PHONE_LINE}\n{TAG_LINE}\n\nWelcome to the dean’s contact bot!",
        "ask_message": "Please submit your message (you may add a phone number for contact).",
        "received": "Your message has been received! Delivered ✅",
        "admin_new": "🆕 New submission!",
        "admin_panel": "Admin panel",
        "not_admin": "This command is for admins only.",
        "btn_stats": "📊 Stats",
        "btn_export": "📥 Export Excel",
        "btn_clear": "🧹 Clear reports",
        "stats": "Stats:\n— Total users: {users}\n— Total reports: {reports}\n— Today reports: {today}",
        "export_done": "Excel file created and sent.",
        "cleared": "All reports cleared.",
        "changed_lang": "Language set: English.",
        "btn_change_lang": "🌐 Change language",
        "prompt_after_lang": "Now, please send your message below."
    }
}

def lang_keyboard() -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup()
    kb.row(
        types.InlineKeyboardButton("🇺🇿 O‘zbekcha", callback_data="LANG_UZ"),
        types.InlineKeyboardButton("🇷🇺 Русский", callback_data="LANG_RU"),
        types.InlineKeyboardButton("🇬🇧 English", callback_data="LANG_EN"),
    )
    return kb

def admin_keyboard(lang: str) -> types.InlineKeyboardMarkup:
    KB = types.InlineKeyboardMarkup()
    KB.row(
        types.InlineKeyboardButton(MESSAGES[lang]["btn_stats"], callback_data="ADMIN_STATS"),
        types.InlineKeyboardButton(MESSAGES[lang]["btn_export"], callback_data="ADMIN_EXPORT"),
    )
    KB.row(types.InlineKeyboardButton(MESSAGES[lang]["btn_clear"], callback_data="ADMIN_CLEAR"))
    return KB

# In-memory user language selections
user_lang: Dict[int, str] = {}

def get_lang_for(user_id: int) -> str:
    return user_lang.get(user_id, "UZ")

# ---------------- Storage (JSONL) ----------------
DATA_DIR = os.path.join(os.getcwd(), "data")
os.makedirs(DATA_DIR, exist_ok=True)
REPORTS_FILE = os.path.join(DATA_DIR, "reports.jsonl")
USERS_FILE = os.path.join(DATA_DIR, "users.jsonl")

def _append_jsonl(path: str, obj: Dict[str, Any]) -> None:
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")

def _read_jsonl(path: str) -> List[Dict[str, Any]]:
    if not os.path.exists(path):
        return []
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except Exception:
                pass
    return rows

def _stats_today(reports: List[Dict[str, Any]]) -> int:
    today = datetime.now(timezone.utc).date()
    c = 0
    for r in reports:
        ts = r.get("created_at_iso")
        try:
            dt = datetime.fromisoformat(ts)
            if dt.date() == today:
                c += 1
        except Exception:
            continue
    return c

def is_admin(uid: int) -> bool:
    return uid in ADMIN_IDS

# ---------------- Handlers ----------------
@bot.message_handler(commands=["start"])
def handle_start(message: types.Message):
    uid = message.from_user.id
    # default lang UZ
    user_lang.setdefault(uid, "UZ")
    bot.send_message(message.chat.id, MESSAGES["UZ"]["start_title"], reply_markup=lang_keyboard())

@bot.message_handler(commands=["language"])
def handle_language(message: types.Message):
    bot.send_message(message.chat.id, MESSAGES["UZ"]["start_title"], reply_markup=lang_keyboard())

@bot.callback_query_handler(func=lambda c: c.data and c.data.startswith("LANG_"))
def on_lang_chosen(call: types.CallbackQuery):
    uid = call.from_user.id
    code = call.data.split("_", 1)[1]  # UZ/RU/EN
    if code not in MESSAGES:
        bot.answer_callback_query(call.id)
        return
    user_lang[uid] = code
    lang = code
    # Edit previous message text then prompt
    try:
        bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=MESSAGES[lang]["hello"])
    except Exception:
        bot.send_message(call.message.chat.id, MESSAGES[lang]["hello"])
    bot.send_message(call.message.chat.id, MESSAGES[lang]["ask_message"])
    # Save user sighting
    u = call.from_user
    _append_jsonl(USERS_FILE, {
        "user_id": u.id,
        "first_name": u.first_name,
        "last_name": u.last_name,
        "username": u.username,
        "chosen_lang": lang,
        "seen_at_iso": datetime.now(timezone.utc).isoformat()
    })
    bot.answer_callback_query(call.id, MESSAGES[lang]["changed_lang"])

@bot.message_handler(commands=["admin"])
def handle_admin(message: types.Message):
    uid = message.from_user.id
    lang = get_lang_for(uid)
    if not is_admin(uid):
        bot.reply_to(message, MESSAGES[lang]["not_admin"])
        return
    bot.send_message(message.chat.id, MESSAGES[lang]["admin_panel"], reply_markup=admin_keyboard(lang))

@bot.callback_query_handler(func=lambda c: c.data and c.data.startswith("ADMIN_"))
def on_admin_cb(call: types.CallbackQuery):
    uid = call.from_user.id
    lang = get_lang_for(uid)
    if not is_admin(uid):
        bot.answer_callback_query(call.id, MESSAGES[lang]["not_admin"])
        return

    if call.data == "ADMIN_STATS":
        users = _read_jsonl(USERS_FILE)
        reports = _read_jsonl(REPORTS_FILE)
        msg = MESSAGES[lang]["stats"].format(
            users=len({u.get("user_id") for u in users}),
            reports=len(reports),
            today=_stats_today(reports)
        )
        try:
            bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=msg, reply_markup=admin_keyboard(lang))
        except Exception:
            bot.send_message(call.message.chat.id, msg, reply_markup=admin_keyboard(lang))
        bot.answer_callback_query(call.id)

    elif call.data == "ADMIN_EXPORT":
        try:
            import pandas as pd
        except Exception as e:
            bot.answer_callback_query(call.id, f"Pandas yo'q: {e}", show_alert=True)
            return
        reports = _read_jsonl(REPORTS_FILE)
        users = _read_jsonl(USERS_FILE)
        df_r = pd.DataFrame(reports)
        df_u = pd.DataFrame(users)
        out_dir = os.path.join(os.getcwd(), "exports")
        os.makedirs(out_dir, exist_ok=True)
        ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        out_path = os.path.join(out_dir, f"reports_{ts}.xlsx")
        with pd.ExcelWriter(out_path, engine="openpyxl") as xw:
            if not df_r.empty:
                df_r.to_excel(xw, index=False, sheet_name="Reports")
            else:
                pd.DataFrame(columns=["empty"]).to_excel(xw, index=False, sheet_name="Reports")
            if not df_u.empty:
                df_u.to_excel(xw, index=False, sheet_name="Users")
            else:
                pd.DataFrame(columns=["empty"]).to_excel(xw, index=False, sheet_name="Users")
        # send
        with open(out_path, "rb") as f:
            bot.send_document(call.message.chat.id, f, visible_file_name=os.path.basename(out_path))
        try:
            bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=MESSAGES[lang]["export_done"], reply_markup=admin_keyboard(lang))
        except Exception:
            bot.send_message(call.message.chat.id, MESSAGES[lang]["export_done"], reply_markup=admin_keyboard(lang))
        bot.answer_callback_query(call.id)

    elif call.data == "ADMIN_CLEAR":
        open(REPORTS_FILE, "w", encoding="utf-8").close()
        try:
            bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=MESSAGES[lang]["cleared"], reply_markup=admin_keyboard(lang))
        except Exception:
            bot.send_message(call.message.chat.id, MESSAGES[lang]["cleared"], reply_markup=admin_keyboard(lang))
        bot.answer_callback_query(call.id)

# Change language reply-keyboard label variants (for matching across languages)
CHANGE_LANG_LABELS = {MESSAGES[k]["btn_change_lang"] for k in MESSAGES.keys()}

@bot.message_handler(func=lambda m: True, content_types=["text"])
def on_text(message: types.Message):
    uid = message.from_user.id
    lang = get_lang_for(uid)

    if message.text in CHANGE_LANG_LABELS:
        bot.send_message(message.chat.id, MESSAGES["UZ"]["start_title"], reply_markup=lang_keyboard())
        return

    # Treat any text as report
    text = message.text or ""
    now_iso = datetime.now(timezone.utc).isoformat()
    report = {
        "user_id": uid,
        "first_name": message.from_user.first_name or "",
        "last_name": message.from_user.last_name or "",
        "username": message.from_user.username or "",
        "language": lang,
        "text": text,
        "created_at_iso": now_iso
    }
    _append_jsonl(REPORTS_FILE, report)

    # Notify admins
    header = MESSAGES[lang]["admin_new"]
    body = (
        f"{header}\n"
        f"👤 User: {message.from_user.full_name} (@{message.from_user.username or '—'})\n"
        f"🆔 ID: {uid}\n"
        f"🌐 Lang: {lang}\n"
        f"🕒 {now_iso}\n"
        f"💬 Text:\n{text}"
    )
    # to group
    if ADMIN_GROUP_ID:
        try:
            bot.send_message(ADMIN_GROUP_ID, body)
        except Exception as e:
            logger.error(f"Guruhga yuborilmadi: {e}")
    # to admins
    for aid in ADMIN_IDS:
        try:
            bot.send_message(aid, body)
        except Exception as e:
            logger.warning(f"Adminga yuborilmadi ({aid}): {e}")

    # Acknowledge user
    bot.reply_to(message, MESSAGES[lang]["received"])
    # Suggest change language
    rk = types.ReplyKeyboardMarkup(resize_keyboard=True)
    rk.row(types.KeyboardButton(MESSAGES[lang]["btn_change_lang"]))
    bot.send_message(message.chat.id, MESSAGES[lang]["prompt_after_lang"], reply_markup=rk)

def main():
    logger.info("Bot polling start...")
    bot.infinity_polling(skip_pending=True)

if __name__ == "__main__":
    main()
