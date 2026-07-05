import shutil
from pathlib import Path

from books.convert.adapters import ALL_ADAPTERS
from books.convert.adapters.base import BaseAdapter
from books.convert.graph import Edge, build_graph, find_route
from books.convert.workspace import Workspace
from books.core.enums import Format
from books.detect.detector import detect_format


class ConversionEngine:
    def __init__(self, adapters: list[BaseAdapter] | None = None, tmp_dir: Path | None = None):
        from books.config import get_settings

        self.adapters = {a.name: a for a in (adapters if adapters is not None else ALL_ADAPTERS)}
        self.tmp_dir = tmp_dir if tmp_dir is not None else get_settings().data_dir / "tmp"
        edges = [e for a in self.adapters.values() if a.available() for e in a.edges()]
        self.graph = build_graph(edges)

    def plan_route(self, src_format: Format, dst_format: Format) -> list[Edge]:
        return find_route(self.graph, src_format, dst_format)

    def convert(
        self,
        src: Path,
        dst_format: Format,
        output_dir: Path,
        *,
        src_format: Format | None = None,
        ocr: bool = False,
    ) -> Path:
        src_format = src_format or detect_format(src)
        output_dir.mkdir(parents=True, exist_ok=True)
        final = output_dir / f"{src.stem}.{dst_format.value}"
        route = self.plan_route(src_format, dst_format)

        if not route:
            shutil.copy2(src, final)
            return final

        with Workspace(self.tmp_dir) as ws:
            current = src
            for i, edge in enumerate(route):
                step_out = ws.path / f"step{i}.{edge.dst.value}"
                self.adapters[edge.adapter].convert(current, step_out, edge)
                current = step_out
                if ocr and edge.dst == Format.PDF and "ocrmypdf" in self.adapters:
                    ocred = ws.path / f"step{i}-ocr.pdf"
                    self.adapters["ocrmypdf"].convert(current, ocred, edge)
                    current = ocred
            shutil.copy2(current, final)
        return final
