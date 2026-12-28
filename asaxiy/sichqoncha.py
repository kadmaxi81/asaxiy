from sqlmodel import Session

from .crud import (
    mahsulot_olish,
    mahsulot_yangilash,
    mahsulot_yaratish,
)
from .database import make_engine
from .schemas import MahsulotKirish, MahsulotYangilash

engine = make_engine()

with Session(engine) as session:
    # CREATE — создаём компьютерную мышь
    mahsulot = mahsulot_yaratish(
        session,
        MahsulotKirish(
            kategoriya_id=2,
            nomi="Sichqoncha",
            narxi=80000,
            ombor_qoldigi=4,
        ),
    )

    print("Yaratildi:", mahsulot.id)
    print("Eski narx:", mahsulot.narxi)

    # UPDATE — изменяем цену
    yangilangan = mahsulot_yangilash(
        session,
        mahsulot,
        MahsulotYangilash(narxi=95000),
    )

    print("Yangi narx:", yangilangan.narxi)

    # READ — проверяем товар
    topilgan = mahsulot_olish(session, mahsulot.id)

    print("Nomi:", topilgan.nomi)
    print("Ombor qoldigi:", topilgan.ombor_qoldigi)

engine.dispose()
