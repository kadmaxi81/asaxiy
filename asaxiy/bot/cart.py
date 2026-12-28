import asyncio

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from asaxiy.bot.catalog import mahsulotni_olish
from asaxiy.bot.ui import (
    callback_id,
    savat_klaviaturasi,
)
from asaxiy.database import make_engine
from asaxiy.schemas import BuyurtmaSorovi, SavatQatori
from asaxiy.service import buyurtma_ber


router = Router()


# ==========================================
# 1. Mahsulotni savatga qo'shish
# ==========================================

@router.callback_query(F.data.startswith("add:"))
async def savatga_qoshish(
    callback: CallbackQuery,
    state: FSMContext,
):
    data = await state.get_data()

    if not data.get("mijoz_id"):
        await callback.answer(
            "Avval /start orqali ro'yxatdan o'ting.",
            show_alert=True,
        )
        return

    mahsulot_id = callback_id(
        callback.data or "",
        "add",
    )

    if mahsulot_id is None:
        await callback.answer(
            "Mahsulot ID noto'g'ri.",
            show_alert=True,
        )
        return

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

    savat = data.get("savat", {}).copy()

    kalit = str(mahsulot_id)
    mavjud_miqdor = savat.get(kalit, 0)

    if mavjud_miqdor + 1 > mahsulot.ombor_qoldigi:
        await callback.answer(
            "Omborda yetarli mahsulot mavjud emas.",
            show_alert=True,
        )
        return

    savat[kalit] = mavjud_miqdor + 1

    await state.update_data(savat=savat)

    if callback.message is not None:
        await callback.message.answer(
            f"✅ {mahsulot.nomi} savatga qo'shildi!\n\n"
            f"📦 Miqdor: {savat[kalit]} dona",
            reply_markup=savat_klaviaturasi(),
        )

    await callback.answer()


# ==========================================
# 2. Savatni ko'rish
# ==========================================

@router.callback_query(F.data == "savat")
async def savatni_korish(
    callback: CallbackQuery,
    state: FSMContext,
):
    data = await state.get_data()
    savat = data.get("savat", {})

    if not savat:
        await callback.answer(
            "Savatingiz bo'sh.",
            show_alert=True,
        )
        return

    matn = "🛒 Sizning savatingiz:\n\n"
    umumiy_summa = 0

    for mahsulot_id, miqdor in savat.items():
        mahsulot = await asyncio.to_thread(
            mahsulotni_olish,
            int(mahsulot_id),
        )

        if mahsulot is None:
            continue

        jami = mahsulot.narxi * miqdor
        umumiy_summa += jami

        matn += (
            f"📦 {mahsulot.nomi}\n"
            f"Miqdor: {miqdor} dona\n"
            f"Narxi: {mahsulot.narxi} so'm\n"
            f"Jami: {jami} so'm\n\n"
        )

    matn += (
        "━━━━━━━━━━━━━━━━\n"
        f"💰 Umumiy summa: {umumiy_summa} so'm"
    )

    if callback.message is not None:
        await callback.message.answer(
            matn,
            reply_markup=savat_klaviaturasi(),
        )

    await callback.answer()


# ==========================================
# 3. Savatni tozalash
# ==========================================

@router.callback_query(F.data == "clear")
async def savatni_tozalash(
    callback: CallbackQuery,
    state: FSMContext,
):
    await state.update_data(savat={})

    if callback.message is not None:
        await callback.message.answer(
            "🗑 Savatingiz tozalandi.\n\n"
            "Xaridni davom ettirishingiz mumkin.",
            reply_markup=savat_klaviaturasi(),
        )

    await callback.answer()


# ==========================================
# 4. Buyurtmani PostgreSQL bazasiga saqlash
# ==========================================

def buyurtmani_saqlash(sorov: BuyurtmaSorovi):
    engine = make_engine()

    try:
        return buyurtma_ber(engine, sorov)
    finally:
        engine.dispose()


# ==========================================
# 5. Buyurtma berish
# ==========================================

@router.callback_query(F.data == "checkout")
async def buyurtmani_rasmiylashtirish(
    callback: CallbackQuery,
    state: FSMContext,
):
    data = await state.get_data()

    mijoz_id = data.get("mijoz_id")
    savat = data.get("savat", {})

    if not mijoz_id:
        await callback.answer(
            "Avval /start orqali ro'yxatdan o'ting.",
            show_alert=True,
        )
        return

    if not savat:
        await callback.answer(
            "Savatingiz bo'sh.",
            show_alert=True,
        )
        return

    try:
        qatorlar = [
            SavatQatori(
                mahsulot_id=int(mahsulot_id),
                soni=int(miqdor),
            )
            for mahsulot_id, miqdor in savat.items()
        ]

        sorov = BuyurtmaSorovi(
            mijoz_id=mijoz_id,
            qatorlar=qatorlar,
        )

        buyurtma = await asyncio.to_thread(
            buyurtmani_saqlash,
            sorov,
        )

    except ValueError as error:
        await callback.answer(
            str(error)[:200],
            show_alert=True,
        )
        return

    except Exception:
        await callback.answer(
            "Buyurtmani saqlashda xatolik yuz berdi.",
            show_alert=True,
        )
        return

    # Faqat muvaffaqiyatli buyurtmadan keyin
    await state.update_data(savat={})

    if callback.message is not None:
        await callback.message.answer(
            "✅ Buyurtmangiz muvaffaqiyatli qabul qilindi!\n\n"
            f"🧾 Buyurtma ID: {buyurtma.id}\n"
            f"💰 Umumiy summa: {buyurtma.umumiy_summa} so'm\n"
            f"📋 Holati: {buyurtma.holati}\n\n"
            "Xaridingiz uchun rahmat!",
        )

    await callback.answer()