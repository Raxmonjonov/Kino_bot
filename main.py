import asyncio
import html
import logging
import os

import aiohttp
from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
OMDB_API_KEY = os.getenv("OMDB_API_KEY")
OMDB_URL = "https://www.omdbapi.com/"
TIMEOUT = aiohttp.ClientTimeout(total=15)

dp = Dispatcher()

HELP_TEXT = (
    "🎬 <b>Kino Bot</b> — yordam\n\n"
    "• Kino yoki serial nomini yozing → natijalardan tanlang → to'liq ma'lumot\n"
    "• /start — boshlash\n"
    "• /help — yordam\n\n"
    "Masalan: <i>Inception</i>, <i>Breaking Bad</i>"
)


async def omdb_get(params: dict) -> dict | None:
    """OMDb so'rovi. Tarmoq xatosida None qaytaradi."""
    try:
        async with aiohttp.ClientSession(timeout=TIMEOUT) as session:
            async with session.get(OMDB_URL, params={"apikey": OMDB_API_KEY, **params}) as resp:
                return await resp.json()
    except (aiohttp.ClientError, asyncio.TimeoutError):
        return None


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "🎬 <b>Kino Bot</b>ga xush kelibsiz!\n\n"
        "Kino yoki serial nomini yozing — men uni topib beraman.\n"
        "Masalan: <i>Inception</i>"
    )


@dp.message(Command("help"))
async def help_cmd(message: Message):
    await message.answer(HELP_TEXT)


@dp.message(F.text)
async def search_movie(message: Message):
    if not OMDB_API_KEY or OMDB_API_KEY == "your_omdb_api_key":
        await message.answer("⚠️ OMDB_API_KEY sozlanmagan. .env faylini tekshiring.")
        return

    await message.bot.send_chat_action(message.chat.id, "typing")
    data = await omdb_get({"s": message.text.strip()})
    if data is None:
        await message.answer("🌐 Tarmoqda muammo. Birozdan so'ng qayta urinib ko'ring.")
        return

    results = data.get("Search", []) if data.get("Response") == "True" else []
    if not results:
        await message.answer("❌ Hech narsa topilmadi. Boshqa nom bilan urinib ko'ring.")
        return

    builder = InlineKeyboardBuilder()
    for item in results[:6]:
        builder.button(
            text=f"{item.get('Title')} ({item.get('Year')})",
            callback_data=f"film:{item['imdbID']}",
        )
    builder.adjust(1)
    await message.answer(
        f"🔎 <b>{html.escape(message.text.strip())}</b> — {data.get('totalResults', '?')} ta natija:",
        reply_markup=builder.as_markup(),
    )


@dp.callback_query(F.data.startswith("film:"))
async def film_detail(callback: CallbackQuery):
    imdb_id = callback.data.split(":", 1)[1]
    await callback.answer()
    await callback.message.bot.send_chat_action(callback.message.chat.id, "typing")

    data = await omdb_get({"i": imdb_id, "plot": "short"})
    if not data or data.get("Response") != "True":
        await callback.message.answer("🌐 Ma'lumotni olishda muammo. Qayta urinib ko'ring.")
        return

    title = html.escape(data.get("Title", ""))
    genre = html.escape(data.get("Genre", "N/A"))
    director = html.escape(data.get("Director", "N/A"))
    plot = html.escape(data.get("Plot", "N/A"))
    caption = (
        f"🎬 <b>{title}</b> ({data.get('Year', '')})\n\n"
        f"⭐ IMDb: {data.get('imdbRating', 'N/A')}\n"
        f"🎭 Janr: {genre}\n"
        f"🕒 {data.get('Runtime', 'N/A')}\n"
        f"🎥 Rejissyor: {director}\n\n"
        f"📖 {plot}"
    )
    kb = InlineKeyboardBuilder()
    kb.button(text="🔗 IMDb sahifasi", url=f"https://www.imdb.com/title/{imdb_id}/")

    poster = data.get("Poster")
    if poster and poster != "N/A":
        await callback.message.answer_photo(poster, caption=caption, reply_markup=kb.as_markup())
    else:
        await callback.message.answer(caption, reply_markup=kb.as_markup())


async def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN topilmadi. .env faylini to'ldiring.")
    bot = Bot(BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
