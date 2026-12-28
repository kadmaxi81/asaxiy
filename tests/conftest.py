import pytest
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlmodel import SQLModel

from asaxiy.config import Settings
from asaxiy.database import make_engine
from asaxiy.models import Buyurtma


@pytest.fixture
def engine():
    settings = Settings()
    test_url = settings.test_database_url

    if not test_url:
        pytest.fail("TEST_DATABASE_URL sozlanmagan")

    url = make_url(test_url)

    if url.get_backend_name() != "postgresql":
        pytest.fail("PostgreSQL test bazasi kerak")

    if url.database != "test_asaxiy_db":
        pytest.fail("Faqat test_asaxiy_db ishlatilishi mumkin")

    test_engine = make_engine(test_url)

    try:
        with test_engine.connect() as connection:
            database_name = connection.execute(
                text("SELECT current_database()")
            ).scalar_one()

        if database_name != "test_asaxiy_db":
            pytest.fail("Xavfli baza: test to'xtatildi!")

        if Buyurtma.__tablename__ not in SQLModel.metadata.tables:
            pytest.fail("Modellar yuklanmagan")

        SQLModel.metadata.create_all(test_engine)

        try:
            yield test_engine
        finally:
            SQLModel.metadata.drop_all(test_engine)

    finally:
        test_engine.dispose()
