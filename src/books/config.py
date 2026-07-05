from functools import lru_cache
from pathlib import Path

from platformdirs import user_data_dir
from pydantic_settings import BaseSettings, SettingsConfigDict

from books.core.enums import Format


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="BOOKS_", env_file=".env", extra="ignore")

    data_dir: Path = Path(user_data_dir("books"))
    output_dir: Path = Path.home() / "Books"
    default_format: Format = Format.EPUB
    tool_timeout: int = 600  # сек на один шаг конвертации

    # определение формата
    tika_enabled: bool = False
    tika_url: str = "http://localhost:9998"

    # очередь (опционально)
    use_queue: bool = False
    broker_url: str = "amqp://guest:guest@localhost:5672//"

    # OCR
    ocr_languages: str = "eng+rus"

    # опциональные адаптеры
    docling_enabled: bool = False

    # шаблонные источники
    generic_api_base_url: str = ""
    generic_api_key: str = ""
    telegram_bots: list[str] = []          # ["bot1", "bot2"]
    telegram_daily_limit: int = 10         # запросов на бота в сутки

    @property
    def db_url(self) -> str:
        return f"sqlite:///{self.data_dir / 'books.db'}"


@lru_cache
def get_settings() -> Settings:
    s = Settings()
    s.data_dir.mkdir(parents=True, exist_ok=True)
    return s
