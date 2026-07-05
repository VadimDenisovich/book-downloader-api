from datetime import datetime
from pathlib import Path

import httpx

from books.core.enums import Format
from books.exceptions import SourceError
from books.sources.base import BaseSource, FileVariant, SearchResult

_EXT_TO_FORMAT = {
    ".epub": Format.EPUB, ".pdf": Format.PDF, ".djvu": Format.DJVU,
    ".txt": Format.TXT, ".fb2": Format.FB2,
}


class ArchiveOrgSource(BaseSource):
    """Archive.org: advancedsearch для поиска, metadata API для списка файлов."""

    name = "archive"

    async def search(self, query: str, limit: int = 20) -> list[SearchResult]:
        params = {
            "q": f'title:("{query}") AND mediatype:texts',
            "fl[]": ["identifier", "title", "creator", "publicdate", "language"],
            "rows": limit,
            "output": "json",
        }
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get("https://archive.org/advancedsearch.php", params=params)
            resp.raise_for_status()
            docs = resp.json()["response"]["docs"]

            results = []
            for doc in docs:
                files = await self._list_files(client, doc["identifier"])
                if not files:
                    continue
                uploaded = None
                if doc.get("publicdate"):
                    uploaded = datetime.fromisoformat(doc["publicdate"].replace("Z", "+00:00"))
                creator = doc.get("creator")
                authors = creator if isinstance(creator, list) else [creator] if creator else []
                results.append(SearchResult(
                    source=self.name, source_id=doc["identifier"],
                    title=doc.get("title", doc["identifier"]),
                    authors=authors, uploaded_at=uploaded, files=files,
                ))
        return results

    async def _list_files(self, client: httpx.AsyncClient, identifier: str) -> list[FileVariant]:
        resp = await client.get(f"https://archive.org/metadata/{identifier}/files")
        if resp.status_code != 200:
            return []
        variants = []
        for f in resp.json().get("result", []):
            ext = Path(f["name"]).suffix.lower()
            if ext in _EXT_TO_FORMAT:
                variants.append(FileVariant(
                    _EXT_TO_FORMAT[ext],
                    f"https://archive.org/download/{identifier}/{f['name']}",
                    int(f["size"]) if f.get("size") else None,
                ))
        return variants

    async def download(self, result: SearchResult, fmt: Format, dest_dir: Path) -> Path:
        variant = next((f for f in result.files if f.format == fmt), None)
        if variant is None:
            raise SourceError(f"{self.name}: нет файла в формате {fmt.value}")
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / f"{result.source_id}.{fmt.value}"
        async with httpx.AsyncClient(timeout=300, follow_redirects=True) as client:
            async with client.stream("GET", variant.url) as resp:
                resp.raise_for_status()
                with dest.open("wb") as fh:
                    async for chunk in resp.aiter_bytes():
                        fh.write(chunk)
        return dest
