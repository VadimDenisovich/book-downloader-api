import shutil
from abc import ABC, abstractmethod
from pathlib import Path

from books.convert.graph import Edge


class BaseAdapter(ABC):
    name: str          # ключ в реестре и в Edge.adapter
    binary: str        # исполняемый файл для books doctor / available()

    def available(self) -> bool:
        return shutil.which(self.binary) is not None

    @abstractmethod
    def edges(self) -> list[Edge]: ...

    @abstractmethod
    def convert(self, src: Path, dst: Path, edge: Edge) -> None:
        """Выполнить один шаг. dst — точный путь результата (создать его)."""
