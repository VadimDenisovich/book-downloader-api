from datetime import datetime, timezone

from books.core.enums import Format
from books.sources.base import FileVariant, SearchResult
from books.sources.ranking import sort_results


def _r(source_id, uploaded, fmt, size):
    return SearchResult(
        source="t", source_id=source_id, title="T",
        uploaded_at=uploaded, files=[FileVariant(fmt, "http://x", size)],
    )


def test_newer_first():
    old = _r("old", datetime(2020, 1, 1, tzinfo=timezone.utc), Format.EPUB, 100)
    new = _r("new", datetime(2025, 1, 1, tzinfo=timezone.utc), Format.TXT, 100)
    assert [r.source_id for r in sort_results([old, new])] == ["new", "old"]


def test_same_date_format_priority_epub_pdf_fb2_txt():
    d = datetime(2024, 1, 1, tzinfo=timezone.utc)
    rs = [_r("txt", d, Format.TXT, 1), _r("epub", d, Format.EPUB, 1),
          _r("fb2", d, Format.FB2, 1), _r("pdf", d, Format.PDF, 1)]
    assert [r.source_id for r in sort_results(rs)] == ["epub", "pdf", "fb2", "txt"]


def test_same_date_and_format_smaller_first():
    d = datetime(2024, 1, 1, tzinfo=timezone.utc)
    big = _r("big", d, Format.EPUB, 5_000_000)
    small = _r("small", d, Format.EPUB, 100_000)
    assert [r.source_id for r in sort_results([big, small])] == ["small", "big"]
