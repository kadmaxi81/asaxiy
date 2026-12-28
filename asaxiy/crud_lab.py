from sqlmodel import Session

from .crud import (
    kategoriya_yaratish,
    mahsulot_ochirish,
    mahsulot_olish,
    mahsulot_yangilash,
    mahsulot_yaratish,
    mahsulotlar_royxati,
)
from .database import make_engine
from .schemas import (
    KategoriyaKirish,
    MahsulotKirish,
    MahsulotYangilash,
)

engine = make_engine()

with Session(engine) as session:
    # 1. CREATE — категория
    kategoriya = kategoriya_yaratish(
        session,
        KategoriyaKirish(
            nomi="13-dars kitoblar",
            tavsifi="CRUD amaliyoti",
        ),
    )
    print("Kategoriya yaratildi:", kategoriya.id)

    # 2. CREATE — товар
    mahsulot = mahsulot_yaratish(
        session,
        MahsulotKirish(
            kategoriya_id=kategoriya.id,
            nomi="13-dars Python kitobi",
            narxi=120000,
            ombor_qoldigi=5,
        ),
    )
    print("Mahsulot yaratildi:", mahsulot.id)

    # 3. READ — получение по ID
    topilgan = mahsulot_olish(session, mahsulot.id)
    print("Topildi:", topilgan.nomi)

    # 4. READ — список товаров
    mahsulotlar = mahsulotlar_royxati(session)
    print("Mahsulotlar soni:", len(mahsulotlar))

    # 5. UPDATE — изменение цены
    yangilangan = mahsulot_yangilash(
        session,
        mahsulot,
        MahsulotYangilash(narxi=135000),
    )
    print("Yangi narx:", yangilangan.narxi)

    # 6. DELETE — удаление товара
    mahsulot_ochirish(session, mahsulot)
    print("Mahsulot o'chirildi")

engine.dispose()
