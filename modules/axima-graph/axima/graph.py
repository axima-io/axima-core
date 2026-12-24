"""图算法 / Graph algorithms.

邻接表有向/无向图：BFS、DFS、Dijkstra 最短路、Kruskal 最小生成树、
拓扑排序、连通分量。纯标准库，确定性可验证。
Adjacency-list graph: BFS, DFS, Dijkstra, Kruskal MST, toposort, components.
Standard library only, deterministic and verifiable.

标准库实现，零重依赖 / Standard library only, no heavy deps.
"""

from __future__ import annotations

from collections import defaultdict, deque
from typing import Any, Dict, Hashable, List, Optional, Set, Tuple


class Graph:
    """邻接表图 / Adjacency-list graph."""

    def __init__(self, directed: bool = False) -> None:
        self.directed = directed
        self._adj: Dict[Hashable, List[Tuple[Hashable, float]]] = defaultdict(list)

    def add_edge(self, u: Hashable, v: Hashable, weight: float = 1.0) -> None:
        self._adj[u].append((v, weight))
        self._adj[v]  # 确保孤立点存在
        if not self.directed:
            self._adj[v].append((u, weight))

    def neighbors(self, u: Hashable) -> List[Tuple[Hashable, float]]:
        return list(self._adj.get(u, []))

    @property
    def nodes(self) -> List[Hashable]:
        return sorted(self._adj.keys(), key=str)

    def edges(self) -> List[Tuple[Hashable, Hashable, float]]:
        out = []
        for u, nbrs in self._adj.items():
            for v, w in nbrs:
                if self.directed or str(u) <= str(v):
                    out.append((u, v, w))
        return out


def bfs(g: Graph, start: Hashable) -> List[Hashable]:
    """广度优先遍历 / Breadth-first traversal."""
    seen: Set[Hashable] = {start}
    q: Deque[Hashable] = deque([start])
    order: List[Hashable] = []
    while q:
        u = q.popleft()
        order.append(u)
        for v, _ in g.neighbors(u):
            if v not in seen:
                seen.add(v)
                q.append(v)
    return order


def dfs(g: Graph, start: Hashable) -> List[Hashable]:
    """深度优先遍历（迭代）/ Iterative depth-first traversal."""
    seen: Set[Hashable] = set()
    order: List[Hashable] = []
    stack: List[Hashable] = [start]
    while stack:
        u = stack.pop()
        if u in seen:
            continue
        seen.add(u)
        order.append(u)
        for v, _ in reversed(g.neighbors(u)):
            if v not in seen:
                stack.append(v)
    return order


def dijkstra(g: Graph, start: Hashable) -> Dict[Hashable, float]:
    """非负权最短路 / Shortest paths for non-negative weights."""
    import heapq
    dist: Dict[Hashable, float] = {start: 0.0}
    heap: List[Tuple[float, Hashable]] = [(0.0, start)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist.get(u, float("inf")):
            continue
        for v, w in g.neighbors(u):
            nd = d + w
            if nd < dist.get(v, float("inf")):
                dist[v] = nd
                heapq.heappush(heap, (nd, v))
    return dist


def kruskal(g: Graph) -> List[Tuple[Hashable, Hashable, float]]:
    """Kruskal 最小生成树（并查集）/ Minimum spanning tree."""
    parent: Dict[Hashable, Hashable] = {}

    def find(x: Hashable) -> Hashable:
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: Hashable, b: Hashable) -> bool:
        ra, rb = find(a), find(b)
        if ra == rb:
            return False
        parent[ra] = rb
        return True

    mst: List[Tuple[Hashable, Hashable, float]] = []
    for u, v, w in sorted(g.edges(), key=lambda e: e[2]):
        if union(u, v):
            mst.append((u, v, w))
    return mst


def toposort(g: Graph) -> Optional[List[Hashable]]:
    """有向图拓扑排序；有环返回 None / Toposort of DAG; None if cycle."""
    if not g.directed:
        raise ValueError("toposort requires a directed graph")
    indeg = {u: 0 for u in g.nodes}
    for u, nbrs in g._adj.items():
        for v, _ in nbrs:
            indeg[v] = indeg.get(v, 0) + 1
    q: Deque[Hashable] = deque([u for u, d in indeg.items() if d == 0])
    order: List[Hashable] = []
    while q:
        u = q.popleft()
        order.append(u)
        for v, _ in g.neighbors(u):
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    return order if len(order) == len(indeg) else None


def connected_components(g: Graph) -> List[List[Hashable]]:
    """无向图连通分量 / Connected components of an undirected graph."""
    seen: Set[Hashable] = set()
    comps: List[List[Hashable]] = []
    for start in g.nodes:
        if start in seen:
            continue
        comp = bfs(g, start)
        seen.update(comp)
        comps.append(comp)
    return comps
