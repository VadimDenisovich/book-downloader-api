from pathlib import Path

from books.convert.adapters.base import BaseAdapter
from books.convert.graph import Edge
from books.convert.runner import run_tool
from books.core.enums import Format


class DjvuLibreAdapter(BaseAdapter):
    """ddjvu/djvutxt (DjVuLibre): чтение DjVu через PDF-хаб."""

    name = "djvulibre"
    binary = "ddjvu"

    def edges(self) -> list[Edge]:
        return [
            Edge(Format.DJVU, Format.PDF, self.name, 2),
            Edge(Format.DJVU, Format.TXT, self.name, 2),
        ]

    def convert(self, src: Path, dst: Path, edge: Edge) -> None:
        if edge.dst == Format.PDF:
            run_tool(["ddjvu", "-format=pdf", str(src), str(dst)])
        else:
            run_tool(["djvutxt", str(src), str(dst)])


class Pdf2DjvuAdapter(BaseAdapter):
    """pdf2djvu: запись DjVu из PDF-хаба."""

    name = "pdf2djvu"
    binary = "pdf2djvu"

    def edges(self) -> list[Edge]:
        return [Edge(Format.PDF, Format.DJVU, self.name, 2)]

    def convert(self, src: Path, dst: Path, edge: Edge) -> None:
        run_tool(["pdf2djvu", "-o", str(dst), str(src)])
