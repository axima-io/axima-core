from mcp import Tool


def _actor(args):
    from conc import Actor
    a = Actor("c", lambda x: x + 1)
    for i in range(3): a.send(i)
    return {"log": a.drain()}


def register(server):
    server.register(Tool("conc_actor", "Actor mailbox demo", {"type": "object", "properties": {}}, _actor))
