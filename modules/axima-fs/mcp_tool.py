from mcp import Tool


def _pack(args):
    from fs import VirtualFS, pack, root_hash
    fs = VirtualFS()
    for p, c in args.get("files", {"a.txt": "hello"}).items():
        fs.write("/" + p.lstrip("/"), c.encode())
    return {"root": root_hash(fs), "blob": pack(fs)}


def register(server):
    server.register(Tool("fs_pack", "Pack verifiable virtual FS",
        {"type": "object", "properties": {"files": {"type": "object"}}}, _pack))
