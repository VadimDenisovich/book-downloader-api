from datetime import datetime, timedelta, timezone

import pytest

from books.core.enums import Format
from books.exceptions import QuotaExceededError


async def test_gutenberg_parses_search(httpx_mock):
    httpx_mock.add_response(
        url="https://gutendex.com/books/?search=pride",
        json={"results": [{
            "id": 1342,
            "title": "Pride and Prejudice",
            "authors": [{"name": "Austen, Jane"}],
            "languages": ["en"],
            "formats": {
                "application/epub+zip": "https://gutenberg.org/ebooks/1342.epub",
                "text/html": "https://gutenberg.org/ebooks/1342.html",
                "image/jpeg": "https://gutenberg.org/cache/1342/cover.jpg",
            },
        }]},
    )
    from books.sources.gutenberg import GutenbergSource

    results = await GutenbergSource().search("pride")
    assert len(results) == 1
    r = results[0]
    assert r.source_id == "1342"
    assert r.authors == ["Austen, Jane"]
    assert {f.format for f in r.files} == {Format.EPUB, Format.HTML}  # jpeg отброшен


async def test_archive_parses_search_and_files(httpx_mock):
    httpx_mock.add_response(
        url=httpx_mock_url_matching("advancedsearch"),
        json={"response": {"docs": [{
            "identifier": "warandpeace0000tols",
            "title": "War and Peace",
            "creator": "Tolstoy, Leo",
            "publicdate": "2023-05-01T00:00:00Z",
        }]}},
    )
    httpx_mock.add_response(
        url="https://archive.org/metadata/warandpeace0000tols/files",
        json={"result": [
            {"name": "book.epub", "size": "1000"},
            {"name": "book.pdf", "size": "5000"},
            {"name": "scandata.xml", "size": "10"},
        ]},
    )
    from books.sources.archive_org import ArchiveOrgSource

    results = await ArchiveOrgSource().search("war and peace")
    assert len(results) == 1
    r = results[0]
    assert r.uploaded_at == datetime(2023, 5, 1, tzinfo=timezone.utc)
    assert {f.format for f in r.files} == {Format.EPUB, Format.PDF}


def httpx_mock_url_matching(substr):
    import re

    return re.compile(rf".*{substr}.*")


def test_telegram_quota_rotation(monkeypatch):
    monkeypatch.setenv("BOOKS_TELEGRAM_BOTS", '["bot1","bot2"]')
    monkeypatch.setenv("BOOKS_TELEGRAM_DAILY_LIMIT", "2")
    from books.config import get_settings

    get_settings.cache_clear()

    from books.sources.telegram_bots import TelegramBotsSource

    src = TelegramBotsSource()
    picked = [src.acquire_bot() for _ in range(4)]
    assert picked == ["bot1", "bot1", "bot2", "bot2"]
    with pytest.raises(QuotaExceededError):
        src.acquire_bot()


def test_telegram_quota_resets_next_day(monkeypatch):
    monkeypatch.setenv("BOOKS_TELEGRAM_BOTS", '["bot1"]')
    monkeypatch.setenv("BOOKS_TELEGRAM_DAILY_LIMIT", "1")
    from books.config import get_settings

    get_settings.cache_clear()

    from sqlalchemy import select

    from books.core.db import session_scope
    from books.core.models import BotQuota
    from books.sources.telegram_bots import TelegramBotsSource

    src = TelegramBotsSource()
    assert src.acquire_bot() == "bot1"
    with pytest.raises(QuotaExceededError):
        src.acquire_bot()

    # сутки прошли — квота должна сброситься
    with session_scope() as s:
        quota = s.scalars(select(BotQuota)).one()
        quota.reset_at = datetime.now(timezone.utc) - timedelta(seconds=1)

    assert src.acquire_bot() == "bot1"
