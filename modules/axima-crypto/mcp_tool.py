from mcp import Tool


def _commit(args):
    from crypto import Commitment
    c = Commitment.create(args.get("value", ""))
    return {"commitment": c.to_dict(), "verify": c.verify(args.get("value", ""))}


def register(server):
    server.register(Tool("crypto_commit", "Create a hash commitment",
        {"type": "object", "properties": {"value": {"type": "string"}}}, _commit))
