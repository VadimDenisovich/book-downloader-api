import pytest

from books.config import get_settings


@pytest.fixture(autouse=True)
def _isolated_settings(tmp_path, monkeypatch):
    """Каждый тест — со своим data_dir, без чтения .env пользователя."""
    monkeypatch.setenv("BOOKS_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("BOOKS_TIKA_ENABLED", "false")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
