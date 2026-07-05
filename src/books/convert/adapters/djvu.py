from pathlib import Path

from books.convert.adapters.base import BaseAdapter
from books.convert.graph import Edge
from books.convert.runner import run_tool
from books.core.enums import Format


class DjvuAdapter(BaseAdapter):
    """ddjvu/djvutxt (DjVuLibre) + pdf2djvu. DjVu ходит через PDF-хаб."""

    name = "djvu"
    binary = "ddjvu"

    def edges(self) -> list[Edge]:
        return [
            Edge(Format.DJVU, Format.PDF, self.name, 2),
            Edge(Format.DJVU, Format.TXT, self.name, 2),
            Edge(Format.PDF, Format.DJVU, self.name, 2),
        ]

    def convert(self, src: Path, dst: Path, edge: Edge) -> None:
        match (edge.src, edge.dst):
            case (Format.DJVU, Format.PDF):
                run_tool(["ddjvu", "-format=pdf", str(src), str(dst)])
            case (Format.DJVU, Format.TXT):
                run_tool(["djvutxt", str(src), str(dst)])
            case (Format.PDF, Format.DJVU):
                run_tool(["pdf2djvu", "-o", str(dst), str(src)])
