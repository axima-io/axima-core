from mcp import Tool


def _sync(args):
    from crdt import GCounter
    a, b = GCounter("A"), GCounter("B")
    a.increment(3); b.increment(5)
    m = a.merge(b)
    return {"value": m.value, "merged": m.to_dict(), "commutative": a.merge(b).fingerprint == b.merge(a).fingerprint}


def register(server):
    server.register(Tool("crdt_sync", "Demonstrate GCounter convergence",
        {"type": "object", "properties": {}}, _sync))
