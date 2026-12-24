from mcp import Tool


def _summary(args):
    from stats import mean, percentile
    xs = args.get("values", [2, 4, 4, 4, 5, 5, 7, 9])
    return {"mean": mean(xs), "p50": percentile(xs, 50)}


def register(server):
    server.register(Tool("stats_summary", "Descriptive stats",
        {"type": "object", "properties": {"values": {"type": "array"}}}, _summary))
