from sqlmodel import Session

from .crud import mahsulot_yaratish
from .database import make_engine
from .schemas import MahsulotKirish

engine = make_engine()

with Session(engine) as session:
    mahsulot = mahsulot_yaratish(
        session,
        MahsulotKirish(
            kategoriya_id=1,
            nomi="Rangli qalam",
            narxi=18000,
            ombor_qoldigi=10,
        ),
    )

    print("Mahsulot yaratildi:", mahsulot.id)
    print("Nomi:", mahsulot.nomi)
    print("Narxi:", mahsulot.narxi)
    print("Ombor qoldigi:", mahsulot.ombor_qoldigi)

engine.dispose()
