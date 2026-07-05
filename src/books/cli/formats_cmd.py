from rich.console import Console
from rich.table import Table

from books.convert.engine import ConversionEngine
from books.core.enums import Format
from books.exceptions import RouteNotFoundError

console = Console()


def formats() -> None:
    """Матрица доступных конвертаций (с учётом установленных инструментов)."""
    engine = ConversionEngine()
    table = Table(title="из \\ в")
    table.add_column("")
    for dst in Format:
        table.add_column(dst.value)
    for src in Format:
        row = [src.value]
        for dst in Format:
            if src == dst:
                row.append("—")
                continue
            try:
                hops = len(engine.plan_route(src, dst))
                row.append(f"[green]{hops}[/]")
            except RouteNotFoundError:
                row.append("[red]✗[/]")
        table.add_row(*row)
    console.print(table)
