from datetime import datetime, timezone

from books.core.enums import Format
from books.sources.base import SearchResult

FORMAT_PRIORITY: dict[Format, int] = {
    Format.EPUB: 0,
    Format.PDF: 1,
    Format.FB2: 2,
    Format.TXT: 3,
    # остальные — 4
}

_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def sort_results(results: list[SearchResult]) -> list[SearchResult]:
    def key(r: SearchResult):
        uploaded = r.uploaded_at or _EPOCH
        fmt = r.best_format()
        min_size = min((f.size_bytes or 1 << 60) for f in r.files) if r.files else 1 << 60
        return (
            -uploaded.timestamp(),
            FORMAT_PRIORITY.get(fmt, 4) if fmt else 5,
            min_size,
        )

    return sorted(results, key=key)
