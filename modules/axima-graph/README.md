# axima-graph · 图算法

BFS/DFS、Dijkstra、Kruskal MST、拓扑排序、连通分量。纯标准库。

## 这是什么 / What is it

**中文**：`axima-graph` 补齐 Axima 的图论层。邻接表有向/无向图，实现 BFS、DFS、Dijkstra 非负权最短路、Kruskal 最小生成树、拓扑排序（检测环）、连通分量。

**English**: `axima-graph` provides BFS/DFS, Dijkstra, Kruskal MST, toposort and connected components on an adjacency-list graph.

## 如何使用 / How to use

```python
from graph import Graph, dijkstra
g = Graph(); g.add_edge("a", "b", 1); g.add_edge("b", "c", 2)
assert dijkstra(g, "a")["c"] == 3
```

## 边界 / Limits

**中文**：非负权最短路；Dijkstra 无负权检测；内存邻接表，适合中小图。

**English**: Non-negative weights for Dijkstra; in-memory adjacency list for small/medium graphs.

## 免费 / Free

Axima 全系列完全免费。

## 许可 / License

MIT © 2026 alanchan-io
