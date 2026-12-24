from mcp import Tool


def _elect(args):
    from consensus import Cluster
    c = Cluster(args.get("nodes", ["a", "b", "c"]))
    camp = c.elect(c.nodes and list(c.nodes)[0])
    return {"leader": camp.leader, "term": camp.term, "won": camp.won}


def register(server):
    server.register(Tool("consensus_elect", "Raft-lite election",
        {"type": "object", "properties": {"nodes": {"type": "array"}}}, _elect))
