from rich.console import Console
from rich.table import Table
from sqlalchemy import select

from books.core.db import session_scope
from books.core.models import Book, BookFile
from books.sources.base import SearchResult

console = Console()


def _human_size(size: int | None) -> str:
    if size is None:
        return "?"
    if size < 1024 * 1024:
        return f"{size // 1024} КБ"
    return f"{size / (1024 * 1024):.1f} МБ"


def render_results(results: list[SearchResult]) -> list[int]:
    """Сохранить выдачу в БД (upsert по source+source_id), напечатать таблицу.

    Возвращает список db-id в порядке строк таблицы — по этим id работает
    books download.
    """
    ids: list[int] = []
    with session_scope() as s:
        for r in results:
            book = s.scalar(
                select(Book).where(Book.source == r.source, Book.source_id == r.source_id)
            )
            if book is None:
                book = Book(source=r.source, source_id=r.source_id, title=r.title)
                s.add(book)
            book.title = r.title
            book.authors = "; ".join(r.authors)
            book.language = r.language
            book.uploaded_at = r.uploaded_at
            book.files.clear()
            for f in r.files:
                book.files.append(
                    BookFile(format=f.format, size_bytes=f.size_bytes, url=f.url)
                )
            s.flush()
            ids.append(book.id)

    table = Table(title=f"Найдено: {len(results)}")
    for col in ("№", "id", "Название", "Авторы", "Дата", "Форматы", "Размер", "Источник"):
        table.add_column(col)
    for n, (r, db_id) in enumerate(zip(results, ids), start=1):
        min_size = min((f.size_bytes for f in r.files if f.size_bytes), default=None)
        table.add_row(
            str(n), str(db_id),
            r.title[:60],
            "; ".join(r.authors)[:40],
            r.uploaded_at.strftime("%Y-%m-%d") if r.uploaded_at else "?",
            ", ".join(sorted({f.format.value for f in r.files})),
            _human_size(min_size),
            r.source,
        )
    console.print(table)
    return ids
