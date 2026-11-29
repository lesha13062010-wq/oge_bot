import asyncio
import os
from aiohttp import web
from aiogram import Bot, Dispatcher

from app.config import BOT_TOKEN
from app.handlers import get_main_router


async def health_check(_request: web.Request) -> web.Response:
    return web.Response(text="OK")


async def start_health_server(port: int) -> web.AppRunner:
    app = web.Application()
    app.router.add_get("/", health_check)
    app.router.add_get("/health", health_check)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, host="0.0.0.0", port=port)
    await site.start()
    print(f"Health-check сервер запущен на порту {port}")
    return runner


async def main():
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(get_main_router())

    runner = None
    port = os.getenv("PORT")
    if port:
        runner = await start_health_server(int(port))

    try:
        print("Бот запущен!")
        await dp.start_polling(bot)
    finally:
        if runner:
            await runner.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
