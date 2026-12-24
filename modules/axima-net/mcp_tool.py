from mcp import Tool


def _frame(args):
    from net import Frame, FrameCodec
    f = Frame(1, args.get("payload", "Axima").encode())
    got = FrameCodec().feed(f.to_bytes())
    return {"frame": f.to_dict(), "roundtrip_ok": got[0].payload == f.payload}


def register(server):
    server.register(Tool("net_frame", "Verified frame roundtrip",
        {"type": "object", "properties": {"payload": {"type": "string"}}}, _frame))
