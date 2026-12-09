from sqlalchemy import text

from app.database import get_db


def test_get_db_session_executes_select_1() -> None:
    db_generator = get_db()
    db = next(db_generator)
    try:
        assert db.execute(text("SELECT 1")).scalar_one() == 1
    finally:
        db_generator.close()
