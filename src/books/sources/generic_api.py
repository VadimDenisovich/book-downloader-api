"""ШАБЛОН источника для библиотеки с REST API.

Чтобы подключить реальную библиотеку:
1. Заполнить BOOKS_GENERIC_API_BASE_URL и BOOKS_GENERIC_API_KEY в .env.
2. Реализовать _parse_item под схему ответа конкретного API.
3. Раскомментировать источник в sources/registry.py.
"""
from pathlib import Path

import httpx

from books.config import get_settings
from books.core.enums import Format
from books.exceptions import SourceError
from books.sources.base import BaseSource, FileVariant, SearchResult


class GenericApiSource(BaseSource):
    name = "generic_api"

    def __init__(self) -> None:
        s = get_settings()
        if not s.generic_api_base_url:
            raise SourceError("generic_api: не задан BOOKS_GENERIC_API_BASE_URL")
        self.base_url = s.generic_api_base_url
        self.headers = {"Authorization": f"Bearer {s.generic_api_key}"}

    async def search(self, query: str, limit: int = 20) -> list[SearchResult]:
        async with httpx.AsyncClient(timeout=30, headers=self.headers) as client:
            resp = await client.get(
                f"{self.base_url}/search", params={"q": query, "limit": limit}
            )
            resp.raise_for_status()
        return [self._parse_item(item) for item in resp.json().get("items", [])]

    def _parse_item(self, item: dict) -> SearchResult:
        # Подогнать поля под схему конкретного API.
        return SearchResult(
            source=self.name,
            source_id=str(item["id"]),
            title=item["title"],
            authors=item.get("authors", []),
            files=[
                FileVariant(Format(f["format"]), f["url"], f.get("size"))
                for f in item.get("files", [])
                if f.get("format") in {fmt.value for fmt in Format}
            ],
        )

    async def download(self, result: SearchResult, fmt: Format, dest_dir: Path) -> Path:
        variant = next((f for f in result.files if f.format == fmt), None)
        if variant is None:
            raise SourceError(f"{self.name}: нет файла в формате {fmt.value}")
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / f"{result.source_id}.{fmt.value}"
        async with httpx.AsyncClient(timeout=300, headers=self.headers,
                                     follow_redirects=True) as client:
            resp = await client.get(variant.url)
            resp.raise_for_status()
            dest.write_bytes(resp.content)
        return dest
