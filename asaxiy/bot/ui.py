from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)


# 15-DARS: Callback ma'lumotidan ID olish
def callback_id(data: str, prefix: str) -> int | None:
    if not data.startswith(f"{prefix}:"):
        return None

    try:
        value = int(data.split(":", 1)[1])
    except ValueError:
        return None

    return value if value > 0 else None


# 1. Telefon raqamini yuborish tugmasi
def telefon_klaviaturasi() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(
                    text="📱 Telefon raqamni yuborish",
                    request_contact=True,
                )
            ]
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


# 2. Kategoriyalar klaviaturasi
def kategoriyalar_klaviaturasi(
    kategoriyalar,
) -> InlineKeyboardMarkup:

    tugmalar = [
        [
            InlineKeyboardButton(
                text=kategoriya.nomi,
                callback_data=f"kat:{kategoriya.id}",
            )
        ]
        for kategoriya in kategoriyalar
    ]

    return InlineKeyboardMarkup(
        inline_keyboard=tugmalar
    )


# 3. Mahsulotlar klaviaturasi
def mahsulotlar_klaviaturasi(
    mahsulotlar,
) -> InlineKeyboardMarkup:

    tugmalar = [
        [
            InlineKeyboardButton(
                text=f"{mahsulot.nomi} — {mahsulot.narxi} so'm",
                callback_data=f"mah:{mahsulot.id}",
            )
        ]
        for mahsulot in mahsulotlar
        if mahsulot.ombor_qoldigi > 0
    ]

    tugmalar.append(
        [
            InlineKeyboardButton(
                text="⬅️ Kategoriyalarga qaytish",
                callback_data="kategoriyalar",
            )
        ]
    )

    return InlineKeyboardMarkup(
        inline_keyboard=tugmalar
    )


# 4. Mahsulot kartochkasi klaviaturasi
def mahsulot_klaviaturasi(
    mahsulot_id: int,
) -> InlineKeyboardMarkup:

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🛒 Savatga qo‘shish",
                    callback_data=f"add:{mahsulot_id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text="⬅️ Kategoriyalarga qaytish",
                    callback_data="kategoriyalar",
                )
            ],
        ]
    )


# 5. Savat klaviaturasi
def savat_klaviaturasi() -> InlineKeyboardMarkup:

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🛒 Savatni ko‘rish",
                    callback_data="savat",
                )
            ],
            [
                InlineKeyboardButton(
                    text="✅ Buyurtma berish",
                    callback_data="checkout",
                )
            ],
            [
                InlineKeyboardButton(
                    text="🗑 Savatni tozalash",
                    callback_data="clear",
                )
            ],
            [
                InlineKeyboardButton(
                    text="🛍 Xaridni davom ettirish",
                    callback_data="kategoriyalar",
                )
            ],
        ]
    )