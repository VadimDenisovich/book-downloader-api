import pytest

from books.convert.graph import Edge, build_graph, find_route
from books.core.enums import Format
from books.exceptions import RouteNotFoundError

EDGES = [
    Edge(Format.DOC, Format.DOCX, "libreoffice", 1),
    Edge(Format.DOCX, Format.EPUB, "calibre", 1),
    Edge(Format.DOC, Format.PDF, "libreoffice", 1),
    Edge(Format.PDF, Format.EPUB, "calibre", 4),  # lossy — дороже
]


def test_direct_route():
    g = build_graph(EDGES)
    route = find_route(g, Format.DOC, Format.PDF)
    assert [(e.src, e.dst) for e in route] == [(Format.DOC, Format.PDF)]


def test_cheapest_multi_hop_route():
    g = build_graph(EDGES)
    route = find_route(g, Format.DOC, Format.EPUB)
    # doc→docx→epub (cost 2) дешевле doc→pdf→epub (cost 5)
    assert [e.adapter for e in route] == ["libreoffice", "calibre"]
    assert route[0].dst == Format.DOCX


def test_no_route_raises():
    g = build_graph(EDGES)
    with pytest.raises(RouteNotFoundError):
        find_route(g, Format.EPUB, Format.DOC)


def test_same_format_is_empty_route():
    g = build_graph(EDGES)
    assert find_route(g, Format.DOC, Format.DOC) == []


def test_all_90_pairs_reachable():
    from books.convert.adapters import ALL_ADAPTERS

    edges = [e for a in ALL_ADAPTERS if a.name != "docling" for e in a.edges()]
    g = build_graph(edges)
    unreachable = []
    for src in Format:
        for dst in Format:
            if src == dst:
                continue
            try:
                find_route(g, src, dst)
            except RouteNotFoundError:
                unreachable.append(f"{src.value}→{dst.value}")
    assert unreachable == [], f"Недостижимые пары: {unreachable}"
