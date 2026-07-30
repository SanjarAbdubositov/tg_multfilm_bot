# main.py
import asyncio
import logging
import os

from aiohttp import web

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN
from database import init_db
from handlers import user, admin


# --- Render.com "Web Service" uchun soxta web-server ---
# Render bepul tarifida dastur biror portni tinglashini kutadi,
# aks holda uni "unhealthy" deb hisoblab qayta-qayta ishga tushiraveradi.
# Bu server botning ishiga hech qanday ta'sir qilmaydi, faqat Render'ga
# "men tirikman" deb signal berib turadi.
async def start_fake_web_server():
    async def handle(request):
        return web.Response(text="Bot ishlayapti")

    app = web.Application()
    app.router.add_get("/", handle)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    print(f"✅ Web-server {port}-portda ishga tushdi (Render uchun)...")


async def main():
    logging.basicConfig(level=logging.INFO)

    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=MemoryStorage())

    await init_db()

    # admin router birinchi bo'lishi kerak, aks holda user.py dagi
    # "har qanday matn = kod" handleri admin xabarlarini "yeb qo'yishi" mumkin
    dp.include_router(admin.router)
    dp.include_router(user.router)

    await start_fake_web_server()

    print("✅ Bot ishga tushdi...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
