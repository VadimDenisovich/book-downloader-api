from pathlib import Path

import typer
from rich.console import Console

from books.config import get_settings
from books.core.enums import Format
from books.exceptions import BooksError

console = Console()


def convert(
    input_file: Path = typer.Argument(..., exists=True, readable=True),
    to: Format = typer.Option(None, "--to", "-t", help="Целевой формат (по умолчанию epub)"),
    output_dir: Path = typer.Option(None, "--output-dir", "-o"),
    ocr: bool = typer.Option(False, "--ocr", help="OCR для сканированных PDF/DjVu"),
    queue: bool = typer.Option(False, "--queue", help="Выполнить через Celery"),
) -> None:
    """Конвертировать файл книги в другой формат."""
    settings = get_settings()
    to = to or settings.default_format
    output_dir = output_dir or settings.output_dir

    if queue or settings.use_queue:
        from books.queue.tasks import convert_task

        task = convert_task.delay(str(input_file), to.value, str(output_dir), ocr)
        console.print(f"Задача поставлена в очередь: [bold]{task.id}[/]")
        return

    from books.convert.engine import ConversionEngine

    try:
        with console.status(f"Конвертирую → {to.value}…"):
            result = ConversionEngine().convert(input_file, to, output_dir, ocr=ocr)
    except BooksError as e:
        console.print(f"[red]Ошибка:[/] {e}")
        raise typer.Exit(1)
    console.print(f"[green]Готово:[/] {result}")
