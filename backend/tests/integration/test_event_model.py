from sqlalchemy import inspect

from app.db.database import Base, engine
from app.models.event import Event


def test_event_table_has_expected_columns():
    Base.metadata.create_all(bind=engine)

    inspector = inspect(engine)

    columns = inspector.get_columns("events")

    column_names = {
        column["name"]
        for column in columns
    }

    expected_columns = {
        "id",
        "event_code",
        "name",
        "venue",
        "category",
        "date_time",
        "ticket_price",
        "seats_available",
        "created_at",
        "updated_at",
    }

    assert expected_columns.issubset(column_names)