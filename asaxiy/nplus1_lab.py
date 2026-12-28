from sqlalchemy import event
from sqlmodel import Session

from .database import make_engine
from .service import buyurtmalar_tarkibi_bilan


def main():
    engine = make_engine()

    for usul in ("lazy", "selectin", "joined"):
        select_soni = 0

        def sanash(
            conn,
            cursor,
            statement,
            parameters,
            context,
            executemany,
        ):
            nonlocal select_soni

            if statement.lstrip().upper().startswith("SELECT"):
                select_soni += 1

        event.listen(
            engine,
            "before_cursor_execute",
            sanash,
        )

        try:
            with Session(engine) as session:
                buyurtmalar = buyurtmalar_tarkibi_bilan(session, usul)

                buyurtmalar_soni = len(buyurtmalar)

                qatorlar_soni = sum(len(buyurtma.qatorlar) for buyurtma in buyurtmalar)

            print(f"Usul: {usul}")
            print(f"SELECT soni: {select_soni}")
            print(f"Buyurtmalar soni: {buyurtmalar_soni}")
            print(f"Qatorlar soni: {qatorlar_soni}")
            print("-" * 35)

        finally:
            event.remove(
                engine,
                "before_cursor_execute",
                sanash,
            )

    engine.dispose()


if __name__ == "__main__":
    main()
