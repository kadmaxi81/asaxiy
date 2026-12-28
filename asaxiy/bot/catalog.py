import asyncio

from aiogram import F, Router
from aiogram.types import CallbackQuery

from asaxiy.bot.data import (
    kategoriyalar_royxati,
    mahsulotlar_kategoriya_boyicha,
)

from asaxiy.bot.ui import (
    callback_id,
    kategoriyalar_klaviaturasi,
    mahsulotlar_klaviaturasi,
    mahsulot_klaviaturasi,
)

from asaxiy.database import make_engine, make_session
from asaxiy.models import Mahsulot


# 15-DARS: Mahsulotlar katalogi
router = Router()


# 1. Kategoriyalarni ko'rsatish
@router.callback_query(F.data == "kategoriyalar")
async def kategoriyalarni_korsatish(
    callback: CallbackQuery,
):
    # PostgreSQL bazasidan kategoriyalarni olish
    kategoriyalar = await asyncio.to_thread(
        kategoriyalar_royxati
    )

    if not kategoriyalar:
        await callback.answer(
            "Hozircha kategoriyalar mavjud emas.",
            show_alert=True,
        )
        return

    if callback.message is None:
        await callback.answer()
        return

    # Kategoriyalar ro'yxatini chiqarish
    await callback.message.edit_text(
        "📚 Mahsulot kategoriyasini tanlang:",
        reply_markup=kategoriyalar_klaviaturasi(
            kategoriyalar
        ),
    )

    await callback.answer()


# 2. Tanlangan kategoriya mahsulotlarini ko'rsatish
@router.callback_query(F.data.startswith("kat:"))
async def kategoriya_tanlash(
    callback: CallbackQuery,
):
    # Kategoriya ID ni olish
    kategoriya_id = callback_id(
        callback.data or "",
        "kat",
    )

    if kategoriya_id is None:
        await callback.answer(
            "Kategoriya ID noto'g'ri.",
            show_alert=True,
        )
        return

    # PostgreSQL bazasidan mahsulotlarni olish
    mahsulotlar = await asyncio.to_thread(
        mahsulotlar_kategoriya_boyicha,
        kategoriya_id,
    )

    if callback.message is None:
        await callback.answer()
        return

    # Mahsulotlar mavjud bo'lmasa
    if not mahsulotlar:
        await callback.message.edit_text(
            "Bu kategoriyada hozircha mahsulotlar mavjud emas.",
            reply_markup=mahsulotlar_klaviaturasi([]),
        )

        await callback.answer()
        return

    # Mahsulotlar ro'yxatini chiqarish
    await callback.message.edit_text(
        "🛍 Mahsulotni tanlang:",
        reply_markup=mahsulotlar_klaviaturasi(
            mahsulotlar
        ),
    )

    await callback.answer()


# 3. Mahsulotni ID bo'yicha PostgreSQL bazasidan olish
def mahsulotni_olish(
    mahsulot_id: int,
) -> Mahsulot | None:

    engine = make_engine()

    try:
        with make_session(engine) as session:
            return session.get(
                Mahsulot,
                mahsulot_id,
            )
    finally:
        engine.dispose()


# 4. Mahsulot kartochkasini ko'rsatish
@router.callback_query(F.data.startswith("mah:"))
async def mahsulot_tanlash(
    callback: CallbackQuery,
):
    # Callback ma'lumotidan mahsulot ID olish
    mahsulot_id = callback_id(
        callback.data or "",
        "mah",
    )

    if mahsulot_id is None:
        await callback.answer(
            "Mahsulot ID noto'g'ri.",
            show_alert=True,
        )
        return

    # PostgreSQL bazasidan mahsulotni olish
    mahsulot = await asyncio.to_thread(
        mahsulotni_olish,
        mahsulot_id,
    )

    if mahsulot is None:
        await callback.answer(
            "Mahsulot topilmadi.",
            show_alert=True,
        )
        return

    if callback.message is None:
        await callback.answer()
        return

    # Mahsulot ma'lumotlarini tayyorlash
    matn = (
        f"📦 Mahsulot: {mahsulot.nomi}\n\n"
        f"💰 Narxi: {mahsulot.narxi} so'm\n"
        f"🏬 Omborda: {mahsulot.ombor_qoldigi} dona"
    )

    # Mahsulot kartochkasini chiqarish
    await callback.message.edit_text(
        matn,
        reply_markup=mahsulot_klaviaturasi(
            mahsulot.id
        ),
    )

    await callback.answer()