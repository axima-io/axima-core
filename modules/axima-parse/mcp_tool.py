from mcp import Tool


def _parse(args):
    from parse import digits
    return {"result": digits().parse(args.get("text", "42abc"))}


def register(server):
    server.register(Tool("parse_digits", "Parse leading digits",
        {"type": "object", "properties": {"text": {"type": "string"}}}, _parse))
