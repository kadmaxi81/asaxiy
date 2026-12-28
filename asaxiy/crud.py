from sqlmodel import Session, select

from .models import Kategoriya, Mahsulot, Mijoz

from .schemas import (
    KategoriyaKirish,
    MahsulotKirish,
    MahsulotYangilash,
    MijozKirish,
)


# CREATE — создание категории
def kategoriya_yaratish(
    session: Session,
    kirish: KategoriyaKirish,
) -> Kategoriya:

    kategoriya = Kategoriya(**kirish.model_dump())

    session.add(kategoriya)
    session.commit()
    session.refresh(kategoriya)

    return kategoriya


# CREATE — создание товара
def mahsulot_yaratish(
    session: Session,
    kirish: MahsulotKirish,
) -> Mahsulot:

    mahsulot = Mahsulot(**kirish.model_dump())

    session.add(mahsulot)
    session.commit()
    session.refresh(mahsulot)

    return mahsulot


# READ — поиск товара по ID
def mahsulot_olish(
    session: Session,
    mahsulot_id: int,
) -> Mahsulot | None:

    return session.get(Mahsulot, mahsulot_id)


# READ — список товаров
def mahsulotlar_royxati(
    session: Session,
) -> list[Mahsulot]:

    statement = select(Mahsulot).order_by(Mahsulot.id)

    return list(session.exec(statement).all())


# UPDATE — изменение товара
def mahsulot_yangilash(
    session: Session,
    mahsulot: Mahsulot,
    kirish: MahsulotYangilash,
) -> Mahsulot:

    mahsulot.sqlmodel_update(
        kirish.model_dump(exclude_unset=True)
    )

    session.add(mahsulot)
    session.commit()
    session.refresh(mahsulot)

    return mahsulot


# DELETE — удаление товара
def mahsulot_ochirish(
    session: Session,
    mahsulot: Mahsulot,
) -> None:

    session.delete(mahsulot)
    session.commit()


# 15-DARS: CREATE — создание покупателя
def mijoz_yaratish(
    session: Session,
    kirish: MijozKirish,
) -> Mijoz:

    mijoz = Mijoz(**kirish.model_dump())

    session.add(mijoz)
    session.commit()
    session.refresh(mijoz)

    return mijoz