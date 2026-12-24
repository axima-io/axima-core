from mcp import Tool


def _dijkstra(args):
    from graph import Graph, dijkstra
    g = Graph()
    for e in args.get("edges", [["a","b",1],["b","c",2]]):
        g.add_edge(e[0], e[1], e[2])
    return {"dist": dijkstra(g, args.get("start", "a"))}


def register(server):
    server.register(Tool("graph_dijkstra", "Shortest paths",
        {"type": "object", "properties": {"edges": {"type": "array"}, "start": {"type": "string"}}}, _dijkstra))
