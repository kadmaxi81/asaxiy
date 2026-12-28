import asyncio

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from asaxiy.config import Settings
from asaxiy.bot.registration import router as registration_router
from asaxiy.bot.catalog import router as catalog_router
from asaxiy.bot.cart import router as cart_router


async def main():
    settings = Settings()

    bot = Bot(token=settings.bot_token.get_secret_value())

    dp = Dispatcher(storage=MemoryStorage())

    dp.include_router(registration_router)
    dp.include_router(catalog_router)
    dp.include_router(cart_router)

    print("Asaxiy Telegram bot ishga tushdi!")

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())