from itertools import product
from pathlib import Path

from books.convert.adapters.base import BaseAdapter
from books.convert.graph import Edge
from books.convert.runner import run_tool
from books.core.enums import Format


class CalibreAdapter(BaseAdapter):
    name = "calibre"
    binary = "ebook-convert"

    _INPUTS = {Format.EPUB, Format.FB2, Format.DOCX, Format.HTML, Format.TXT, Format.RTF}
    _OUTPUTS = {Format.EPUB, Format.FB2, Format.DOCX, Format.PDF, Format.TXT, Format.RTF}

    def edges(self) -> list[Edge]:
        result = []
        for src, dst in product(self._INPUTS, self._OUTPUTS):
            if src == dst:
                continue
            cost = 2 if dst == Format.PDF else 1
            result.append(Edge(src, dst, self.name, cost))
        # чтение PDF — отдельно и дорого (lossy)
        for dst in self._OUTPUTS - {Format.PDF}:
            result.append(Edge(Format.PDF, dst, self.name, 4))
        return result

    def convert(self, src: Path, dst: Path, edge: Edge) -> None:
        run_tool(["ebook-convert", str(src), str(dst)])
