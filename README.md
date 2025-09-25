# KUAF Murojaat Bot (TeleBot versiyasi)

Telegram murojaat boti `pyTelegramBotAPI (telebot)` asosida.
- 🇺🇿🇷🇺🇬🇧 3 til: UZ/RU/EN
- Xabarlar admin guruhiga (`ADMIN_GROUP_ID`) va `ADMIN_IDS` dagi adminlarga yuboriladi
- Admin panel: `/admin` → 📊 Statistika, 📥 Excel eksport, 🧹 Hisobotlarni tozalash

## O'rnatish
```bash
git clone https://github.com/yourname/kuaf-contact-bot-telebot.git
cd kuaf-contact-bot-telebot
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# .env ni to'ldiring
python main.py
```

## ENV
- `BOT_TOKEN` — BotFather dan olingan token
- `ADMIN_IDS` — vergul bilan ajratilgan admin user ID lar (masalan, `111,222`)
- `ADMIN_GROUP_ID` — admin guruh chat ID (superguruh: `-100...`)

## Fayl tarkibi
```
kuaf_contact_bot_telebot/
├─ main.py
├─ requirements.txt
├─ .env.example
├─ data/
├─ exports/
└─ README.md
```

## Izohlar
- Ma'lumotlar `data/` ichida JSONL ko'rinishida.
- Excel eksport `exports/` ichida yaratiladi.
- `.gitignore` orqali `.env`, `data/`, `exports/` va cache fayllar gitga kiritilmaydi.



## GitHub'ga yuklash (qo'llanma)

1) Yangi repo yarating (GitHub’da `New Repository`). Bo‘sh repo oling (README/Licence/ .gitignore qo‘shmasangiz ham bo‘ladi).
2) Localda (yoki Replit/Codespaces’da) buyruqlar:
```bash
git init
git add .
git commit -m "Initial commit: KUAF TeleBot"
git branch -M main
git remote add origin https://github.com/<username>/<repo>.git
git push -u origin main
```
3) **Secrets** (deploy platformangizda emas, GitHub Actions uchun kerak bo‘lsa): `Settings → Secrets and variables → Actions`
   - `BOT_TOKEN`, `ADMIN_IDS`, `ADMIN_GROUP_ID` (ixtiyoriy — CI’da ishlatmasak ham bo‘ladi).

> GitHub Actions bu repoda `CI` tekshiruvlarini (lint/smoke) bajaradi, lekin **botni doimiy ishga tushirmaydi**. 24/7 uchun Railway/Render/VPS ta tavsiya:
- **Docker**: `docker build -t kuaf-telebot . && docker run --env-file .env kuaf-telebot`
- **Railway**: repo’ni bog‘lang → Variables bo‘limida env vars kiriting → Deploy.
- **Render**: New Web Service → repo tanlang → Start Command: `python main.py` → Environment Variables kiriting.
