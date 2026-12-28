from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from .crud import mahsulot_yaratish
from .database import make_engine
from .schemas import MahsulotKirish

engine = make_engine()

with Session(engine) as session:
    try:
        mahsulot = mahsulot_yaratish(
            session,
            MahsulotKirish(
                kategoriya_id=99999,
                nomi="Sinov mahsuloti",
                narxi=10000,
                ombor_qoldigi=1,
            ),
        )
        print("Mahsulot yaratildi:", mahsulot.id)

    except IntegrityError:
        session.rollback()
        print("XATO: Bunday kategoriya mavjud emas!")
        print("PostgreSQL FOREIGN KEY cheklovi ishladi.")

engine.dispose()
