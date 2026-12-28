from sqlmodel import Session

from .crud import mahsulot_olish, mahsulot_yangilash
from .database import make_engine
from .schemas import MahsulotYangilash

engine = make_engine()

with Session(engine) as session:
    mahsulot = mahsulot_olish(session, 8)

    if mahsulot is None:
        print("Mahsulot topilmadi")
    else:
        print("Eski narx:", mahsulot.narxi)

        yangilangan = mahsulot_yangilash(
            session,
            mahsulot,
            MahsulotYangilash(narxi=20000),
        )

        print("Yangi narx:", yangilangan.narxi)
        print("Nomi:", yangilangan.nomi)
        print("Ombor qoldigi:", yangilangan.ombor_qoldigi)

engine.dispose()
