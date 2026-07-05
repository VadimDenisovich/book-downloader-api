import asyncio

import typer
from rich.console import Console
from rich.prompt import IntPrompt

from books.cli.download_cmd import perform_download
from books.cli.render import render_results
from books.sources.ranking import sort_results
from books.sources.registry import get_sources

console = Console()


def get(
    query: str = typer.Argument(..., help="Название книги"),
    limit: int = typer.Option(20, "--limit", "-n"),
    source: str = typer.Option(None, "--source", help="Только один источник"),
    no_input: bool = typer.Option(False, "--no-input", help="Только показать выдачу"),
) -> None:
    """Найти книгу в подключённых библиотеках."""
    sources = [s for s in get_sources() if source is None or s.name == source]
    if not sources:
        console.print(f"[red]Источник {source} не найден[/]")
        raise typer.Exit(1)

    async def _search():
        outs = await asyncio.gather(
            *(s.search(query, limit) for s in sources), return_exceptions=True
        )
        results = []
        for src_obj, out in zip(sources, outs):
            if isinstance(out, BaseException):
                console.print(f"[yellow]{src_obj.name}: {out}[/]")
            else:
                results.extend(out)
        return results

    with console.status(f"Ищу «{query}»…"):
        results = sort_results(asyncio.run(_search()))

    if not results:
        console.print("[red]Ничего не найдено[/]")
        raise typer.Exit(1)

    ids = render_results(results)

    if no_input:
        return
    choice = IntPrompt.ask("Номер для скачивания (0 — выход)", default=0)
    if choice <= 0 or choice > len(results):
        return
    perform_download(ids[choice - 1])
