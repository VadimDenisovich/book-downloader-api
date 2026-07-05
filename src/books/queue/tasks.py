from pathlib import Path

from books.core.enums import Format
from books.queue.celery_app import celery_app


@celery_app.task(name="books.convert")
def convert_task(src_path: str, dst_format: str, output_dir: str, ocr: bool = False) -> str:
    from books.convert.engine import ConversionEngine

    result = ConversionEngine().convert(
        Path(src_path), Format(dst_format), Path(output_dir), ocr=ocr
    )
    return str(result)


@celery_app.task(name="books.download_and_convert")
def download_and_convert_task(book_id: int, dst_format: str, output_dir: str) -> None:
    from books.cli.download_cmd import perform_download

    perform_download(book_id, Format(dst_format), Path(output_dir))
