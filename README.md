# 🎬 Kino Bot

Kino va seriallarni nomi orqali topib beruvchi Telegram bot.

## ✨ Imkoniyatlar
- Kino/serial nomini yozib qidirish
- Natijalardan tanlash (inline tugmalar)
- Poster, IMDb reyting, janr, davomiylik, rejissyor va qisqacha syujet
- IMDb sahifasiga havola
- Tarmoq xatolarini ushlash (bot yiqilmaydi), `/help` buyrug'i

## 🛠 Texnologiyalar
- Python 3.11+
- [aiogram 3.x](https://docs.aiogram.dev/)
- [OMDb API](https://www.omdbapi.com/)

## 🚀 O'rnatish

1. Kutubxonalarni o'rnating:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate      # Windows
   # source .venv/bin/activate # Linux/macOS
   pip install -r requirements.txt
   ```

2. `.env.example` dan nusxa olib `.env` yarating va to'ldiring:
   ```
   BOT_TOKEN=...
   OMDB_API_KEY=...
   ```
   - `BOT_TOKEN` — [@BotFather](https://t.me/BotFather) dan oling.
   - `OMDB_API_KEY` — https://www.omdbapi.com/apikey.aspx dan bepul oling.

3. Ishga tushiring:
   ```bash
   python main.py
   ```

## 💬 Foydalanish
- `/start` — botni ishga tushirish
- `/help` — yordam
- Kino nomini yozing → natijalardan birini tanlang → to'liq ma'lumot
