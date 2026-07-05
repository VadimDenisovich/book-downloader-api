from rich.console import Console
from rich.table import Table
from sqlalchemy import select

from books.core.db import session_scope
from books.core.models import ConversionJob

console = Console()


def history(limit: int = 20) -> None:
    """Последние задачи конвертации."""
    with session_scope() as s:
        jobs = s.scalars(
            select(ConversionJob).order_by(ConversionJob.id.desc()).limit(limit)
        ).all()
        table = Table(title="История конвертаций")
        for col in ("id", "когда", "из", "в", "статус", "результат"):
            table.add_column(col)
        for j in jobs:
            table.add_row(
                str(j.id), j.created_at.strftime("%Y-%m-%d %H:%M"),
                j.src_format.value, j.dst_format.value, j.status.value,
                j.dst_path or (j.error or "")[:60],
            )
        console.print(table)
