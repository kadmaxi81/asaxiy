from decimal import Decimal

import pytest
from sqlmodel import Session, select

from asaxiy.models import (
    Buyurtma,
    BuyurtmaQatori,
    Kategoriya,
    Mahsulot,
    Mijoz,
)
from asaxiy.schemas import BuyurtmaSorovi, SavatQatori
from asaxiy.service import (
    buyurtma_ber,
    buyurtmalar_tarkibi_bilan,
)


@pytest.fixture
def namunalar(engine):
    with Session(engine, expire_on_commit=False) as session:
        kategoriya = Kategoriya(nomi="Kanselyariya")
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
            telefon="+998900000001",
            manzil="Toshkent",
        )

        session.add(mahsulot)
        session.add(mijoz)
        session.commit()

        return mijoz.id, mahsulot.id


# 1. Muvaffaqiyatli buyurtma
def test_buyurtma_ber(engine, namunalar):
    mijoz_id, mahsulot_id = namunalar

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

    assert buyurtma.id is not None
    assert buyurtma.umumiy_summa == Decimal("36000.00")
    assert buyurtma.holati == "yangi"

    with Session(engine) as session:
        mahsulot = session.get(Mahsulot, mahsulot_id)
        assert mahsulot.ombor_qoldigi == 7

        saqlangan = session.get(Buyurtma, buyurtma.id)
        assert saqlangan.umumiy_summa == Decimal("36000.00")

        qatorlar = session.exec(
            select(BuyurtmaQatori).where(BuyurtmaQatori.buyurtma_id == buyurtma.id)
        ).all()

        assert len(qatorlar) == 1
        assert qatorlar[0].soni == 3
        assert qatorlar[0].narxi == Decimal("12000.00")


# 2. Mijoz mavjud emas
def test_mijoz_topilmadi(engine, namunalar):
    _, mahsulot_id = namunalar

    sorov = BuyurtmaSorovi(
        mijoz_id=999999,
        qatorlar=[
            SavatQatori(
                mahsulot_id=mahsulot_id,
                soni=3,
            )
        ],
    )

    with pytest.raises(ValueError, match="Mijoz topilmadi"):
        buyurtma_ber(engine, sorov)


# 3. Mahsulot mavjud emas
def test_mahsulot_topilmadi(engine, namunalar):
    mijoz_id, _ = namunalar

    sorov = BuyurtmaSorovi(
        mijoz_id=mijoz_id,
        qatorlar=[
            SavatQatori(
                mahsulot_id=999999,
                soni=3,
            )
        ],
    )

    with pytest.raises(ValueError, match="Mahsulot topilmadi"):
        buyurtma_ber(engine, sorov)


# 4. Omborda mahsulot yetarli emas
def test_omborda_yetarli_emas(engine, namunalar):
    mijoz_id, mahsulot_id = namunalar

    sorov = BuyurtmaSorovi(
        mijoz_id=mijoz_id,
        qatorlar=[
            SavatQatori(
                mahsulot_id=mahsulot_id,
                soni=11,
            )
        ],
    )

    with pytest.raises(ValueError, match="Omborda yetarli emas"):
        buyurtma_ber(engine, sorov)

    with Session(engine) as session:
        mahsulot = session.get(Mahsulot, mahsulot_id)

        assert mahsulot.ombor_qoldigi == 10
        assert len(session.exec(select(Buyurtma)).all()) == 0
        assert len(session.exec(select(BuyurtmaQatori)).all()) == 0


# 5. Tarixiy narx saqlanishi
def test_tarixiy_narx(engine, namunalar):
    mijoz_id, mahsulot_id = namunalar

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
        mahsulot.narxi = Decimal("15000.00")
        session.add(mahsulot)
        session.commit()

    with Session(engine) as session:
        eski_buyurtma = session.get(Buyurtma, buyurtma.id)

        assert eski_buyurtma.umumiy_summa == Decimal("36000.00")
        assert eski_buyurtma.qatorlar[0].narxi == Decimal("12000.00")


# 6. Eager va lazy loading
@pytest.mark.parametrize(
    "usul",
    ["lazy", "selectin", "joined"],
)
def test_buyurtmalar_tarkibi(engine, namunalar, usul):
    mijoz_id, mahsulot_id = namunalar

    sorov = BuyurtmaSorovi(
        mijoz_id=mijoz_id,
        qatorlar=[
            SavatQatori(
                mahsulot_id=mahsulot_id,
                soni=3,
            )
        ],
    )

    buyurtma_ber(engine, sorov)

    with Session(engine) as session:
        buyurtmalar = buyurtmalar_tarkibi_bilan(session, usul)

        assert len(buyurtmalar) == 1
        assert len(buyurtmalar[0].qatorlar) == 1
        assert buyurtmalar[0].umumiy_summa == Decimal("36000.00")
