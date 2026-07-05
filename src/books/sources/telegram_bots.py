"""ШАБЛОН источника, работающего через пул телеграм-ботов с суточными лимитами.

Логика квот рабочая (таблица bot_quotas в SQLite): каждый запрос списывается
с текущего бота; когда лимит исчерпан — переключаемся на следующего; в новые
сутки счётчики сбрасываются. Транспорт (реальные запросы к ботам через Bot API
или MTProto/Telethon) оставлен для реализации под конкретную библиотеку.

Чтобы подключить:
1. BOOKS_TELEGRAM_BOTS='["bot_one","bot_two"]' и BOOKS_TELEGRAM_DAILY_LIMIT в .env.
2. Реализовать _ask_bot_search и _ask_bot_download (например, через Telethon).
3. Раскомментировать источник в sources/registry.py.
"""
from datetime import datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy import select

from books.config import get_settings
from books.core.db import session_scope
from books.core.enums import Format
from books.core.models import BotQuota
from books.exceptions import QuotaExceededError
from books.sources.base import BaseSource, SearchResult


class TelegramBotsSource(BaseSource):
    name = "telegram"

    def acquire_bot(self) -> str:
        """Вернуть имя бота с оставшейся квотой и списать 1 запрос."""
        s = get_settings()
        now = datetime.now(timezone.utc)
        with session_scope() as db:
            for bot_name in s.telegram_bots:
                quota = db.scalar(select(BotQuota).where(BotQuota.bot_name == bot_name))
                if quota is None:
                    quota = BotQuota(bot_name=bot_name,
                                     daily_limit=s.telegram_daily_limit,
                                     used_today=0, reset_at=now + timedelta(days=1))
                    db.add(quota)
                if quota.reset_at.replace(tzinfo=timezone.utc) <= now:
                    quota.used_today = 0
                    quota.reset_at = now + timedelta(days=1)
                if quota.used_today < quota.daily_limit:
                    quota.used_today += 1
                    return bot_name
        raise QuotaExceededError("telegram: лимиты всех ботов исчерпаны, попробуйте позже")

    async def search(self, query: str, limit: int = 20) -> list[SearchResult]:
        bot = self.acquire_bot()
        return await self._ask_bot_search(bot, query, limit)

    async def download(self, result: SearchResult, fmt: Format, dest_dir: Path) -> Path:
        bot = self.acquire_bot()
        return await self._ask_bot_download(bot, result, fmt, dest_dir)

    async def _ask_bot_search(self, bot: str, query: str, limit: int) -> list[SearchResult]:
        raise NotImplementedError(
            "Реализовать под конкретную библиотеку: отправить запрос боту "
            f"@{bot}, распарсить ответ в list[SearchResult]"
        )

    async def _ask_bot_download(self, bot: str, result: SearchResult,
                                fmt: Format, dest_dir: Path) -> Path:
        raise NotImplementedError(
            f"Реализовать: запросить у @{bot} файл {result.source_id} ({fmt.value}) "
            "и сохранить в dest_dir"
        )
