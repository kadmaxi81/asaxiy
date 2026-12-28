from decimal import Decimal
from uuid import uuid4

from sqlmodel import Session, select

from .database import make_engine
from .models import Buyurtma, Kategoriya, Mahsulot, Mijoz
from .schemas import BuyurtmaSorovi, SavatQatori
from .service import buyurtma_ber


def main():
    engine = make_engine()
    suffix = uuid4().hex[:8]

    try:
        with Session(engine, expire_on_commit=False) as session, session.begin():
            kategoriya = Kategoriya(nomi=f"Uy vazifasi 14-{suffix}")
            session.add(kategoriya)
            session.flush()

            mahsulot = Mahsulot(
                kategoriya_id=kategoriya.id,
                nomi="Uy vazifasi daftari",
                narxi=Decimal("10000.00"),
                ombor_qoldigi=5,
            )

            mijoz = Mijoz(
                ism="Ali",
                familiya="Sinov",
                telefon=f"uy14-{suffix}",
                manzil="Toshkent",
            )

            session.add(mahsulot)
            session.add(mijoz)
            session.flush()

            mahsulot_id = mahsulot.id
            mijoz_id = mijoz.id

        assert mahsulot_id is not None
        assert mijoz_id is not None

        print("Mahsulot ID:", mahsulot_id)
        print("Mijoz ID:", mijoz_id)
        print("Boshlang'ich qoldiq: 5 dona")

        for urinish, soni in enumerate((3, 4, 2), start=1):
            print("\n" + "=" * 40)
            print(f"{urinish}-urinish: {soni} dona")

            sorov = BuyurtmaSorovi(
                mijoz_id=mijoz_id,
                qatorlar=[
                    SavatQatori(
                        mahsulot_id=mahsulot_id,
                        soni=soni,
                    )
                ],
            )

            try:
                buyurtma = buyurtma_ber(engine, sorov)
                print("Buyurtma muvaffaqiyatli!")
                print("Buyurtma ID:", buyurtma.id)
                print("Umumiy summa:", buyurtma.umumiy_summa)

            except ValueError as xato:
                print("XATO:", xato)
                print("Buyurtma yaratilmadi.")

            with Session(engine) as session:
                mahsulot = session.get(Mahsulot, mahsulot_id)
                assert mahsulot is not None

                print("Ombor qoldig'i:", mahsulot.ombor_qoldigi)

            input("DBeaver'da tekshiring. Enter bosing...")

        with Session(engine) as session:
            buyurtmalar = session.exec(
                select(Buyurtma)
                .where(Buyurtma.mijoz_id == mijoz_id)
                .order_by(Buyurtma.id)
            ).all()

            mahsulot = session.get(Mahsulot, mahsulot_id)
            assert mahsulot is not None

            assert len(buyurtmalar) == 2
            assert buyurtmalar[0].umumiy_summa == Decimal(30000)
            assert buyurtmalar[1].umumiy_summa == Decimal(20000)
            assert mahsulot.ombor_qoldigi == 0

            print("\nYAKUNIY NATIJA")
            print("Buyurtmalar soni:", len(buyurtmalar))
            print("Yakuniy qoldiq:", mahsulot.ombor_qoldigi)
            print("Uy vazifasi muvaffaqiyatli bajarildi!")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
