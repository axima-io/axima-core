from mcp import Tool


def _next(args):
    from cron import cr_next
    return {"next": cr_next(args.get("expr", "0 9 * * *"),
                            args.get("after", "2026-01-01T10:00:00+00:00"))}


def register(server):
    server.register(Tool("time_next", "Next cron trigger",
        {"type": "object", "properties": {"expr": {"type": "string"}, "after": {"type": "string"}}}, _next))
