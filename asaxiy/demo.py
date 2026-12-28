from decimal import Decimal
from uuid import uuid4

from sqlmodel import Session

from .database import make_engine
from .models import Kategoriya, Mahsulot, Mijoz
from .schemas import BuyurtmaSorovi, SavatQatori
from .service import buyurtma_ber


def main():
    engine = make_engine()
    suffix = uuid4().hex[:8]

    with Session(engine, expire_on_commit=False) as session, session.begin():
        kategoriya = Kategoriya(nomi=f"Kanselyariya-{suffix}")
        session.add(kategoriya)
        session.flush()

        mahsulot = Mahsulot(
            kategoriya_id=kategoriya.id,
            nomi="Daftar",
            narxi=Decimal("12000.00"),
            ombor_qoldigi=10,
        )

        mijoz = Mijoz(
            ism="Ali",
            familiya="Test",
            telefon=f"demo-{suffix}",
            manzil="Toshkent",
        )

        session.add(mahsulot)
        session.add(mijoz)
        session.flush()

        mahsulot_id = mahsulot.id
        mijoz_id = mijoz.id

    print("Boshlang'ich qoldiq: 10 dona")

    sorov = BuyurtmaSorovi(
        mijoz_id=mijoz_id,
        qatorlar=[
            SavatQatori(
                mahsulot_id=mahsulot_id,
                soni=3,
            )
        ],
    )

    buyurtma = buyurtma_ber(engine, sorov)

    with Session(engine) as session:
        mahsulot = session.get(Mahsulot, mahsulot_id)

        print(f"Buyurtma ID: {buyurtma.id}")
        print(f"Umumiy summa: {buyurtma.umumiy_summa} so'm")
        print(f"Holati: {buyurtma.holati}")
        print(f"Ombor qoldig'i: {mahsulot.ombor_qoldigi} dona")

        assert buyurtma.umumiy_summa == Decimal("36000.00")
        assert mahsulot.ombor_qoldigi == 7

    print("Tranzaksiya muvaffaqiyatli bajarildi!")


if __name__ == "__main__":
    main()
