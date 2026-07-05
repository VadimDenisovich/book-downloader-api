from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from books.core.enums import Format


@dataclass
class FileVariant:
    format: Format
    url: str
    size_bytes: int | None = None


@dataclass
class SearchResult:
    source: str
    source_id: str
    title: str
    authors: list[str] = field(default_factory=list)
    language: str | None = None
    uploaded_at: datetime | None = None
    files: list[FileVariant] = field(default_factory=list)

    def best_format(self) -> Format | None:
        from books.sources.ranking import FORMAT_PRIORITY

        if not self.files:
            return None
        return min(self.files, key=lambda f: FORMAT_PRIORITY.get(f.format, 99)).format


class BaseSource(ABC):
    name: str

    @abstractmethod
    async def search(self, query: str, limit: int = 20) -> list[SearchResult]: ...

    @abstractmethod
    async def download(self, result: SearchResult, fmt: Format, dest_dir: Path) -> Path: ...
