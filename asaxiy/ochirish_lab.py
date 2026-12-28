from sqlmodel import Session

from .crud import (
    mahsulot_ochirish,
    mahsulot_olish,
    mahsulot_yaratish,
)
from .database import make_engine
from .schemas import MahsulotKirish

engine = make_engine()

with Session(engine) as session:
    # CREATE — создаём тестовый товар
    mahsulot = mahsulot_yaratish(
        session,
        MahsulotKirish(
            kategoriya_id=1,
            nomi="Test mahsulot",
            narxi=10000,
            ombor_qoldigi=2,
        ),
    )

    mahsulot_id = mahsulot.id
    print("Yaratildi:", mahsulot_id)

    # READ — проверяем наличие товара
    topilgan = mahsulot_olish(session, mahsulot_id)

    if topilgan is not None:
        print("Topildi:", topilgan.nomi)

        # DELETE — удаляем тестовый товар
        mahsulot_ochirish(session, topilgan)
        print("Mahsulot o'chirildi")

    # READ — проверяем удаление
    tekshiruv = mahsulot_olish(session, mahsulot_id)

    if tekshiruv is None:
        print("Tekshiruv: mahsulot bazada yo'q")

engine.dispose()
