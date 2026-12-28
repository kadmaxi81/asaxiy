import asyncio

from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, ReplyKeyboardRemove

from asaxiy.bot.data import (
    kategoriyalar_royxati,
    mijozni_telefon_boyicha,
    telefonni_tozalash,
)

from asaxiy.bot.ui import (
    kategoriyalar_klaviaturasi,
    telefon_klaviaturasi,
)

from asaxiy.crud import mijoz_yaratish
from asaxiy.database import make_engine, make_session
from asaxiy.schemas import MijozKirish


# ==========================================
# 15-DARS: RO'YXATDAN O'TISH
# ==========================================

class Royxat(StatesGroup):
    telefon = State()
    ism = State()
    manzil = State()


router = Router()


# ==========================================
# 1. /start buyrug'i
# ==========================================

@router.message(CommandStart())
async def start(
    message: Message,
    state: FSMContext,
):
    # Oldingi holatni tozalash
    await state.clear()

    # Telefon raqamini kutish
    await state.set_state(Royxat.telefon)

    await message.answer(
        "🛍 Asaxiy o'quv do'koniga xush kelibsiz!\n\n"
        "Ro'yxatdan o'tish uchun telefon raqamingizni yuboring.",
        reply_markup=telefon_klaviaturasi(),
    )


# ==========================================
# 2. Telefon raqamini qabul qilish
# ==========================================

@router.message(Royxat.telefon, F.contact)
async def telefon_qabul_qilish(
    message: Message,
    state: FSMContext,
):
    contact = message.contact

    # Faqat foydalanuvchining o'z kontaktini qabul qilish
    if (
        contact is None
        or message.from_user is None
        or contact.user_id != message.from_user.id
    ):
        await message.answer(
            "Iltimos, faqat o'zingizning telefon raqamingizni yuboring."
        )
        return

    # Telefon raqamini tozalash
    telefon = telefonni_tozalash(
        contact.phone_number
    )

    # Telefonni FSM xotirasida saqlash
    await state.update_data(
        telefon=telefon
    )

    # Keyingi bosqich
    await state.set_state(Royxat.ism)

    await message.answer(
        "✅ Telefon raqamingiz qabul qilindi.\n\n"
        "Ism va familiyangizni kiriting.\n"
        "Masalan: Ali Valiyev",
        reply_markup=ReplyKeyboardRemove(),
    )


# ==========================================
# 3. Ism va familiyani qabul qilish
# ==========================================

@router.message(Royxat.ism, F.text)
async def ism_qabul_qilish(
    message: Message,
    state: FSMContext,
):
    matn = message.text.strip()

    qismlar = matn.split(maxsplit=1)

    # Ism va familiyani tekshirish
    if len(qismlar) != 2:
        await message.answer(
            "Iltimos, ism va familiyangizni kiriting.\n"
            "Masalan: Ali Valiyev"
        )
        return

    ism, familiya = qismlar

    if len(ism) < 2 or len(familiya) < 2:
        await message.answer(
            "Ism va familiya kamida 2 ta belgidan iborat bo'lishi kerak."
        )
        return

    # Ma'lumotlarni FSM xotirasida saqlash
    await state.update_data(
        ism=ism,
        familiya=familiya,
    )

    # Manzil bosqichiga o'tish
    await state.set_state(Royxat.manzil)

    await message.answer(
        "✅ Ism va familiyangiz qabul qilindi.\n\n"
        "Endi yetkazib berish manzilini kiriting.\n"
        "Masalan: Toshkent shahri, Chilonzor tumani"
    )


# ==========================================
# 4. Mijozni PostgreSQL bazasiga saqlash
# ==========================================

def mijozni_saqlash(
    kirish: MijozKirish,
) -> int:

    # Telefon raqami bazada mavjudligini tekshirish
    mavjud_mijoz = mijozni_telefon_boyicha(
        kirish.telefon
    )

    # Mijoz avval ro'yxatdan o'tgan bo'lsa
    if mavjud_mijoz is not None:
        return mavjud_mijoz.id

    # Yangi mijoz yaratish
    engine = make_engine()

    try:
        with make_session(engine) as session:
            mijoz = mijoz_yaratish(
                session,
                kirish,
            )

            return mijoz.id

    finally:
        engine.dispose()


# ==========================================
# 5. Yetkazib berish manzilini qabul qilish
# ==========================================

@router.message(Royxat.manzil, F.text)
async def manzil_qabul_qilish(
    message: Message,
    state: FSMContext,
):
    manzil = message.text.strip()

    # Manzilni tekshirish
    if len(manzil) < 3:
        await message.answer(
            "Manzil kamida 3 ta belgidan iborat bo'lishi kerak."
        )
        return

    # FSM xotirasidagi ma'lumotlarni olish
    data = await state.get_data()

    # Pydantic orqali ma'lumotlarni tekshirish
    kirish = MijozKirish(
        ism=data["ism"],
        familiya=data["familiya"],
        telefon=data["telefon"],
        manzil=manzil,
    )

    # PostgreSQL bazasiga saqlash
    try:
        mijoz_id = await asyncio.to_thread(
            mijozni_saqlash,
            kirish,
        )

    except Exception:
        await message.answer(
            "❌ Ma'lumotlarni saqlashda xatolik yuz berdi.\n"
            "Iltimos, qayta urinib ko'ring."
        )
        return

    # ======================================
    # 6. Mijoz ID ni FSM xotirasida saqlash
    # ======================================

    # Ro'yxatdan o'tish holatini tozalash
    await state.clear()

    # Mijoz ID ni saqlash
    await state.update_data(
        mijoz_id=mijoz_id,
        savat={},
    )

    # Ro'yxatdan o'tish yakunlandi
    await message.answer(
        "✅ Ro'yxatdan o'tish muvaffaqiyatli yakunlandi!\n\n"
        f"👤 Mijoz ID: {mijoz_id}\n\n"
        "🛍 Endi mahsulotlarni tanlashingiz mumkin."
    )

    # ======================================
    # 7. Kategoriyalarni avtomatik ko'rsatish
    # ======================================

    try:
        kategoriyalar = await asyncio.to_thread(
            kategoriyalar_royxati
        )

    except Exception:
        await message.answer(
            "❌ Kategoriyalarni yuklashda xatolik yuz berdi."
        )
        return

    # Kategoriyalar mavjud bo'lmasa
    if not kategoriyalar:
        await message.answer(
            "Hozircha kategoriyalar mavjud emas."
        )
        return

    # Kategoriyalarni ko'rsatish
    await message.answer(
        "📚 Mahsulot kategoriyasini tanlang:",
        reply_markup=kategoriyalar_klaviaturasi(
            kategoriyalar
        ),
    )