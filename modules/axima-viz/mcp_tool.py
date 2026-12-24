from mcp import Tool


def _bar(args):
    from viz import BarChart, svg_fingerprint
    data = args.get("data", {"A": 3, "B": 7})
    svg = BarChart(data).render()
    return {"svg": svg, "fingerprint": svg_fingerprint(svg)}


def register(server):
    server.register(Tool("viz_bar", "Deterministic bar chart SVG",
        {"type": "object", "properties": {"data": {"type": "object"}}}, _bar))
