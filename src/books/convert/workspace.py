import shutil
import tempfile
from pathlib import Path
from types import TracebackType


class Workspace:
    """Временная директория для многошаговой конвертации. Удаляется всегда."""

    def __init__(self, base_dir: Path):
        base_dir.mkdir(parents=True, exist_ok=True)
        self._base = base_dir
        self.path: Path

    def __enter__(self) -> "Workspace":
        self.path = Path(tempfile.mkdtemp(prefix="books-", dir=self._base))
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        shutil.rmtree(self.path, ignore_errors=True)
