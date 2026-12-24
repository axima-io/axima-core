"""axima-viz 的 axima-cli 插件 / CLI plugin."""
from __future__ import annotations
import json
from viz import BarChart, PieChart, svg_fingerprint

def _cmd_bar(args) -> int:
    svg = BarChart({"A": 3, "B": 7, "C": 5}).render()
    print(json.dumps({"fingerprint": svg_fingerprint(svg), "svg": svg}, ensure_ascii=False, indent=2))
    return 0


def _cmd_pie(args) -> int:
    svg = PieChart({"x": 50, "y": 30, "z": 20}).render()
    print(json.dumps({"fingerprint": svg_fingerprint(svg), "svg": svg}, ensure_ascii=False, indent=2))
    return 0


def register(cli):
    cli.register(__import__("cli").Command("viz-bar", "Deterministic bar chart SVG", _cmd_bar, "axima-viz"))
    cli.register(__import__("cli").Command("viz-pie", "Deterministic pie chart SVG", _cmd_pie, "axima-viz"))
