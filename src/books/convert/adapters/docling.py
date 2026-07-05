from pathlib import Path

from books.config import get_settings
from books.convert.adapters.base import BaseAdapter
from books.convert.graph import Edge
from books.convert.runner import run_tool
from books.core.enums import Format


class DoclingAdapter(BaseAdapter):
    """Опционально: качественный разбор сложных PDF (таблицы, колонки)."""

    name = "docling"
    binary = "docling"

    def available(self) -> bool:
        return get_settings().docling_enabled and super().available()

    def edges(self) -> list[Edge]:
        return [
            Edge(Format.PDF, Format.MD, self.name, 3),
            Edge(Format.PDF, Format.HTML, self.name, 3),
        ]

    def convert(self, src: Path, dst: Path, edge: Edge) -> None:
        fmt = "md" if edge.dst == Format.MD else "html"
        run_tool(["docling", "--to", fmt, "--output", str(dst.parent), str(src)])
        produced = dst.parent / f"{src.stem}.{fmt}"
        if produced != dst:
            produced.rename(dst)
