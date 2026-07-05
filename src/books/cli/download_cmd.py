import asyncio
from pathlib import Path

import typer
from rich.console import Console

from books.config import get_settings
from books.core.db import session_scope
from books.core.enums import Format
from books.core.models import Book
from books.sources.base import FileVariant, SearchResult
from books.sources.registry import get_sources

console = Console()


def download(
    book_id: int = typer.Argument(..., help="ID из выдачи books get"),
    convert_to: Format = typer.Option(None, "--convert-to", "-c"),
    output_dir: Path = typer.Option(None, "--output-dir", "-o"),
) -> None:
    """Скачать книгу (и опционально сконвертировать)."""
    perform_download(book_id, convert_to, output_dir)


def perform_download(
    book_id: int,
    convert_to: Format | None = None,
    output_dir: Path | None = None,
) -> None:
    settings = get_settings()
    convert_to = convert_to or settings.default_format
    output_dir = output_dir or settings.output_dir

    with session_scope() as s:
        book = s.get(Book, book_id)
        if book is None:
            console.print(f"[red]Книга id={book_id} не найдена. Сначала books get.[/]")
            raise typer.Exit(1)
        result = SearchResult(
            source=book.source, source_id=book.source_id, title=book.title,
            files=[FileVariant(f.format, f.url, f.size_bytes) for f in book.files],
        )

    source = next((s for s in get_sources() if s.name == result.source), None)
    if source is None:
        console.print(f"[red]Источник {result.source} не подключён[/]")
        raise typer.Exit(1)

    # скачиваем лучший доступный формат (сам convert_to, иначе по приоритету)
    from books.sources.ranking import FORMAT_PRIORITY

    have = {f.format for f in result.files}
    if not have:
        console.print("[red]У этой книги нет скачиваемых файлов[/]")
        raise typer.Exit(1)
    dl_fmt = convert_to if convert_to in have else min(
        have, key=lambda f: FORMAT_PRIORITY.get(f, 99)
    )

    downloads_dir = settings.data_dir / "downloads"
    with console.status(f"Скачиваю {result.title} ({dl_fmt.value})…"):
        raw = asyncio.run(source.download(result, dl_fmt, downloads_dir))
    console.print(f"Скачано: {raw}")

    output_dir.mkdir(parents=True, exist_ok=True)
    if dl_fmt == convert_to:
        final = output_dir / raw.name
        final.write_bytes(raw.read_bytes())
        console.print(f"[green]Готово:[/] {final}")
        return

    from books.convert.engine import ConversionEngine

    with console.status(f"Конвертирую {dl_fmt.value} → {convert_to.value}…"):
        final = ConversionEngine().convert(raw, convert_to, output_dir, src_format=dl_fmt)
    console.print(f"[green]Готово:[/] {final}")
