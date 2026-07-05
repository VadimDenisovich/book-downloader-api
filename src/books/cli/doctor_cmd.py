from rich.console import Console
from rich.table import Table

from books.convert.adapters import ALL_ADAPTERS

console = Console()


def doctor() -> None:
    """Проверить, какие внешние конвертеры установлены."""
    table = Table(title="Внешние инструменты")
    table.add_column("Адаптер")
    table.add_column("Бинарь")
    table.add_column("Статус")
    for a in ALL_ADAPTERS:
        ok = a.available()
        table.add_row(a.name, a.binary, "[green]OK[/]" if ok else "[red]не найден[/]")
    console.print(table)
