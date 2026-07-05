import shutil
import subprocess
import tempfile
from itertools import product
from pathlib import Path

from books.convert.adapters.base import BaseAdapter
from books.convert.graph import Edge
from books.core.enums import Format
from books.exceptions import ExternalToolError


class LibreOfficeAdapter(BaseAdapter):
    name = "libreoffice"
    binary = "soffice"

    _INPUTS = {Format.DOC, Format.DOCX, Format.RTF, Format.TXT, Format.HTML}
    _OUTPUTS = {Format.PDF, Format.DOCX, Format.DOC, Format.RTF, Format.TXT, Format.HTML}

    def edges(self) -> list[Edge]:
        result = []
        for src, dst in product(self._INPUTS, self._OUTPUTS):
            if src == dst:
                continue
            # doc читает/пишет только LibreOffice — эти рёбра приоритетны
            cost = 1 if Format.DOC in (src, dst) else 2
            result.append(Edge(src, dst, self.name, cost))
        return result

    def convert(self, src: Path, dst: Path, edge: Edge) -> None:
        # soffice сам называет выходной файл — конвертируем в отдельную папку
        # и переносим; отдельный профиль, чтобы параллельные запуски не конфликтовали
        with tempfile.TemporaryDirectory(prefix="books-lo-") as outdir:
            profile = Path(outdir) / "profile"
            cmd = [
                "soffice", "--headless",
                f"-env:UserInstallation=file://{profile}",
                "--convert-to", edge.dst.value,
                "--outdir", outdir, str(src),
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            produced = Path(outdir) / f"{src.stem}.{edge.dst.value}"
            if proc.returncode != 0 or not produced.exists():
                raise ExternalToolError(
                    f"soffice не создал {produced.name}:\n{proc.stderr[-2000:]}"
                )
            shutil.move(produced, dst)
