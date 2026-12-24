from mcp import Tool


def _run(args):
    from vm import assemble, execute
    prog = assemble(args.get("source", "PUSH 3 PUSH 4 ADD HALT"))
    return execute(prog)


def register(server):
    server.register(Tool("vm_run", "Run bytecode assembly",
        {"type": "object", "properties": {"source": {"type": "string"}}}, _run))
