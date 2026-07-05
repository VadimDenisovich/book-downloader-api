from pathlib import Path

import httpx

from books.core.enums import Format
from books.exceptions import SourceError
from books.sources.base import BaseSource, FileVariant, SearchResult

_MIME_TO_FORMAT = {
    "application/epub+zip": Format.EPUB,
    "text/html": Format.HTML,
    "text/plain; charset=us-ascii": Format.TXT,
    "text/plain; charset=utf-8": Format.TXT,
    "application/pdf": Format.PDF,
}


class GutenbergSource(BaseSource):
    """Project Gutenberg через Gutendex (JSON-зеркало каталога)."""

    name = "gutenberg"
    base_url = "https://gutendex.com"

    async def search(self, query: str, limit: int = 20) -> list[SearchResult]:
        async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
            resp = await client.get(f"{self.base_url}/books/", params={"search": query})
            resp.raise_for_status()
        results = []
        for item in resp.json()["results"][:limit]:
            files = [
                FileVariant(_MIME_TO_FORMAT[mime], url)
                for mime, url in item["formats"].items()
                if mime in _MIME_TO_FORMAT
            ]
            if not files:
                continue
            results.append(SearchResult(
                source=self.name,
                source_id=str(item["id"]),
                title=item["title"],
                authors=[a["name"] for a in item.get("authors", [])],
                language=(item.get("languages") or [None])[0],
                uploaded_at=None,  # Gutendex не отдаёт дату загрузки
                files=files,
            ))
        return results

    async def download(self, result: SearchResult, fmt: Format, dest_dir: Path) -> Path:
        variant = next((f for f in result.files if f.format == fmt), None)
        if variant is None:
            raise SourceError(f"{self.name}: нет файла в формате {fmt.value}")
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / f"{result.source_id}.{fmt.value}"
        async with httpx.AsyncClient(timeout=120, follow_redirects=True) as client:
            resp = await client.get(variant.url)
            resp.raise_for_status()
            dest.write_bytes(resp.content)
        return dest
