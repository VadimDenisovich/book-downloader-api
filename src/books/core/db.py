from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from books.config import get_settings

_engine = None
_session_factory = None


def get_engine():
    global _engine, _session_factory
    if _engine is None:
        _engine = create_engine(get_settings().db_url)
        _session_factory = sessionmaker(bind=_engine, expire_on_commit=False)
        # для локального инструмента таблицы создаём сразу; alembic — для эволюции схемы
        from books.core.models import Base

        Base.metadata.create_all(_engine)
    return _engine


def reset_engine() -> None:
    """Для тестов: сбросить синглтон (напр., после смены BOOKS_DATA_DIR)."""
    global _engine, _session_factory
    if _engine is not None:
        _engine.dispose()
    _engine = None
    _session_factory = None


@contextmanager
def session_scope() -> Iterator[Session]:
    get_engine()
    session = _session_factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
