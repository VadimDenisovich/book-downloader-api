import heapq
from dataclasses import dataclass

from books.core.enums import Format
from books.exceptions import RouteNotFoundError


@dataclass(frozen=True)
class Edge:
    src: Format
    dst: Format
    adapter: str
    cost: int = 1


def build_graph(edges: list[Edge]) -> dict[Format, list[Edge]]:
    graph: dict[Format, list[Edge]] = {}
    for e in edges:
        graph.setdefault(e.src, []).append(e)
    return graph


def find_route(graph: dict[Format, list[Edge]], src: Format, dst: Format) -> list[Edge]:
    if src == dst:
        return []
    # (стоимость, счётчик для стабильности heapq, текущий формат, путь)
    queue: list[tuple[int, int, Format, list[Edge]]] = [(0, 0, src, [])]
    best: dict[Format, int] = {src: 0}
    counter = 1
    while queue:
        cost, _, fmt, path = heapq.heappop(queue)
        if fmt == dst:
            return path
        for edge in graph.get(fmt, []):
            new_cost = cost + edge.cost
            if new_cost < best.get(edge.dst, 1 << 30):
                best[edge.dst] = new_cost
                heapq.heappush(queue, (new_cost, counter, edge.dst, path + [edge]))
                counter += 1
    raise RouteNotFoundError(f"Нет маршрута {src.value} → {dst.value}")
