from mcp import Tool


def _varint(args):
    from encode import varint_encode, varint_decode
    n = int(args.get("n", 300))
    raw = varint_encode(n)
    return {"hex": raw.hex(), "decoded": varint_decode(raw)[0]}


def register(server):
    server.register(Tool("encode_varint", "LEB128 varint",
        {"type": "object", "properties": {"n": {"type": "integer"}}}, _varint))
