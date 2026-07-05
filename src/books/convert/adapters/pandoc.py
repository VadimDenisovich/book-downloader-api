from itertools import product
from pathlib import Path

from books.convert.adapters.base import BaseAdapter
from books.convert.graph import Edge
from books.convert.runner import run_tool
from books.core.enums import Format


class PandocAdapter(BaseAdapter):
    name = "pandoc"
    binary = "pandoc"

    _INPUTS = {Format.MD, Format.HTML, Format.DOCX, Format.EPUB, Format.FB2, Format.RTF}
    _OUTPUTS = {Format.MD, Format.HTML, Format.DOCX, Format.EPUB, Format.FB2,
                Format.RTF, Format.TXT}

    _READERS = {Format.MD: "markdown", Format.HTML: "html", Format.DOCX: "docx",
                Format.EPUB: "epub", Format.FB2: "fb2", Format.RTF: "rtf"}
    _WRITERS = {Format.MD: "markdown", Format.HTML: "html", Format.DOCX: "docx",
                Format.EPUB: "epub", Format.FB2: "fb2", Format.RTF: "rtf",
                Format.TXT: "plain"}

    def edges(self) -> list[Edge]:
        return [
            Edge(src, dst, self.name, 1)
            for src, dst in product(self._INPUTS, self._OUTPUTS)
            if src != dst
        ]

    def convert(self, src: Path, dst: Path, edge: Edge) -> None:
        run_tool([
            "pandoc", "-f", self._READERS[edge.src], "-t", self._WRITERS[edge.dst],
            str(src), "-o", str(dst),
        ])
