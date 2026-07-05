import asyncio

from fastapi import APIRouter

from books.sources.ranking import sort_results
from books.sources.registry import get_sources

router = APIRouter()


@router.get("")
async def search(q: str, limit: int = 20) -> list[dict]:
    outs = await asyncio.gather(*(s.search(q, limit) for s in get_sources()),
                                return_exceptions=True)
    results = [r for out in outs if not isinstance(out, BaseException) for r in out]
    return [
        {"source": r.source, "source_id": r.source_id, "title": r.title,
         "authors": r.authors, "formats": [f.format.value for f in r.files]}
        for r in sort_results(results)
    ]
