from pathlib import Path

from books.config import get_settings
from books.convert.adapters.base import BaseAdapter
from books.convert.graph import Edge
from books.convert.runner import run_tool


class OcrAdapter(BaseAdapter):
    """Не участвует в графе: PDF→PDF модификатор для --ocr."""

    name = "ocrmypdf"
    binary = "ocrmypdf"

    def edges(self) -> list[Edge]:
        return []

    def convert(self, src: Path, dst: Path, edge: Edge) -> None:
        run_tool([
            "ocrmypdf", "-l", get_settings().ocr_languages,
            "--skip-text", str(src), str(dst),
        ])
