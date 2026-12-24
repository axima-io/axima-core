"""axima-graph 的 axima-cli 插件."""
from __future__ import annotations
import json
from graph import Graph, dijkstra, toposort

def _cmd_dijkstra(args) -> int:
    g = Graph()
    g.add_edge("a", "b", 1); g.add_edge("b", "c", 2); g.add_edge("a", "c", 10)
    print(json.dumps({"shortest_from_a": dijkstra(g, "a")}, ensure_ascii=False, indent=2))
    return 0


def register(cli):
    cli.register(__import__("cli").Command("graph-dijkstra", "Shortest paths", _cmd_dijkstra, "axima-graph"))
