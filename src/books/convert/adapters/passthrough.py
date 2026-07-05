import shutil
from pathlib import Path

from books.convert.adapters.base import BaseAdapter
from books.convert.graph import Edge
from books.core.enums import Format


class PassthroughAdapter(BaseAdapter):
    """txt → md: любой plain text — валидный Markdown, просто копируем."""

    name = "passthrough"
    binary = "true"  # всегда доступен

    def edges(self) -> list[Edge]:
        return [Edge(Format.TXT, Format.MD, self.name, 1)]

    def convert(self, src: Path, dst: Path, edge: Edge) -> None:
        shutil.copy2(src, dst)
