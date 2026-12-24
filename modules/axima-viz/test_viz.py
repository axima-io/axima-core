"""axima-viz 算法测试 / Algorithm tests (pure stdlib, unittest-style)."""
from __future__ import annotations
import os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from viz import BarChart, LineChart, PieChart, TreeChart, svg_document, svg_fingerprint


def test_svg_document():
    svg = svg_document(100, 50, "<circle cx='10' cy='10' r='5'/>", "demo")
    assert svg.startswith("<svg") and svg.endswith("</svg>")
    assert "<title>demo</title>" in svg
    assert 'width="100"' in svg


def test_deterministic_svg():
    c1 = BarChart({"a": 3, "b": 7}).render()
    c2 = BarChart({"a": 3, "b": 7}).render()
    assert c1 == c2
    assert svg_fingerprint(c1) == svg_fingerprint(c2)


def test_bar_chart():
    svg = BarChart({"x": 1, "y": 5, "z": 3}).render()
    assert svg.count("<rect") >= 3  # 背景 + 3 柱
    assert ">x<" in svg and ">y<" in svg


def test_line_chart():
    svg = LineChart([1, 4, 2, 6]).render()
    assert "<polyline" in svg
    assert svg.count("<circle") == 4


def test_pie_chart():
    svg = PieChart({"a": 50, "b": 30, "c": 20}).render()
    assert svg.count("<path") == 3
    assert svg.count("<title>") >= 3


def test_tree_chart():
    tree = {"root": {"a": {"a1": None, "a2": None}, "b": None}}
    svg = TreeChart(tree).render()
    assert svg.count("<circle") == 5  # root, a, a1, a2, b
    assert ">root<" in svg


def test_empty_charts():
    for c in [BarChart({}), LineChart([]), PieChart({}), TreeChart({})]:
        assert c.render().startswith("<svg")


def test_html_escape():
    svg = BarChart({"<script>": 1}).render()
    assert "<script>" not in svg
    assert "&lt;script&gt;" in svg


def main():
    tests = [test_svg_document, test_deterministic_svg, test_bar_chart,
             test_line_chart, test_pie_chart, test_tree_chart,
             test_empty_charts, test_html_escape]
    fails = 0
    for fn in tests:
        try:
            fn(); print(f"[PASS] {fn.__name__}")
        except Exception:
            fails += 1; print(f"[FAIL] {fn.__name__}"); traceback.print_exc()
    if fails:
        print(f"[FAIL] axima-viz: {fails} failed"); return 1
    print("[PASS] axima-viz all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
