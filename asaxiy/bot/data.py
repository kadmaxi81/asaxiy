from sqlmodel import select

from asaxiy.database import make_engine, make_session
from asaxiy.models import Kategoriya, Mahsulot, Mijoz


# 15-DARS: Telefon raqamini tozalash
def telefonni_tozalash(telefon: str) -> str:
    raqamlar = "".join(
        belgi for belgi in telefon if belgi.isdigit()
    )
    return f"+{raqamlar}"


# 15-DARS: Kategoriyalar ro'yxatini olish
def kategoriyalar_royxati() -> list[Kategoriya]:
    engine = make_engine()

    try:
        with make_session(engine) as session:
            statement = select(Kategoriya).order_by(Kategoriya.id)

            return list(session.exec(statement).all())
    finally:
        engine.dispose()


# 15-DARS: Kategoriya bo'yicha mahsulotlarni olish
def mahsulotlar_kategoriya_boyicha(
    kategoriya_id: int,
) -> list[Mahsulot]:
    engine = make_engine()

    try:
        with make_session(engine) as session:
            statement = (
                select(Mahsulot)
                .where(Mahsulot.kategoriya_id == kategoriya_id)
                .order_by(Mahsulot.id)
            )

            return list(session.exec(statement).all())
    finally:
        engine.dispose()


# 15-DARS: Telefon raqami bo'yicha mijozni qidirish
def mijozni_telefon_boyicha(
    telefon: str,
) -> Mijoz | None:
    engine = make_engine()

    try:
        with make_session(engine) as session:
            statement = select(Mijoz).where(
                Mijoz.telefon == telefonni_tozalash(telefon)
            )

            return session.exec(statement).first()
    finally:
        engine.dispose()