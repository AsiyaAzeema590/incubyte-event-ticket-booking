from sqlalchemy import inspect

from app.db.database import Base, engine
from app.models.user import User


def test_users_table_has_expected_columns():
    Base.metadata.create_all(bind=engine)

    inspector = inspect(engine)
    columns = inspector.get_columns("users")

    column_names = {column["name"] for column in columns}

    assert "id" in column_names
    assert "name" in column_names
    assert "email" in column_names
    assert "password_hash" in column_names
    assert "role" in column_names