"""axima-graph 算法测试."""
from __future__ import annotations
import os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from graph import Graph, bfs, dfs, dijkstra, kruskal, toposort, connected_components


def test_bfs_dfs():
    g = Graph()
    g.add_edge("a", "b"); g.add_edge("a", "c"); g.add_edge("b", "d")
    assert bfs(g, "a") == ["a", "b", "c", "d"]
    assert set(dfs(g, "a")) == {"a", "b", "c", "d"}


def test_dijkstra():
    g = Graph()
    g.add_edge("a", "b", 1); g.add_edge("b", "c", 2); g.add_edge("a", "c", 10)
    d = dijkstra(g, "a")
    assert d["c"] == 3 and d["b"] == 1


def test_kruskal():
    g = Graph()
    g.add_edge("a", "b", 1); g.add_edge("b", "c", 2); g.add_edge("a", "c", 5)
    mst = kruskal(g)
    assert sum(w for _, _, w in mst) == 3
    assert len(mst) == 2


def test_toposort():
    g = Graph(directed=True)
    g.add_edge("a", "b"); g.add_edge("b", "c")
    assert toposort(g) == ["a", "b", "c"]
    g.add_edge("c", "a")
    assert toposort(g) is None


def test_components():
    g = Graph()
    g.add_edge("a", "b"); g.add_edge("c", "d")
    comps = connected_components(g)
    assert len(comps) == 2


def main():
    tests = [test_bfs_dfs, test_dijkstra, test_kruskal, test_toposort, test_components]
    fails = 0
    for fn in tests:
        try: fn(); print(f"[PASS] {fn.__name__}")
        except Exception: fails += 1; print(f"[FAIL] {fn.__name__}"); traceback.print_exc()
    if fails: print(f"[FAIL] axima-graph: {fails} failed"); return 1
    print("[PASS] axima-graph all tests passed")
    return 0


if __name__ == "__main__": raise SystemExit(main())
