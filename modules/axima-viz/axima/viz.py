"""确定性 2D 可视化 / Deterministic 2D visualization (SVG).

纯标准库生成 SVG：柱状图、折线图、饼图、树图。同样输入产生字节级相同的
SVG（确定性、可验证、可版本控制），无浏览器、无第三方依赖。
Generate SVG with the standard library only: bar, line, pie, tree charts.
Same input yields byte-identical SVG (deterministic, verifiable, diffable),
no browser or third-party deps.

标准库实现，零重依赖 / Standard library only, no heavy deps.
"""

from __future__ import annotations

import hashlib
import html
import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

PALETTE = ["#3b82f6", "#ef4444", "#10b981", "#f59e0b", "#8b5cf6", "#06b6d4", "#ec4899", "#84cc16"]


def svg_document(width: int, height: int, body: str, title: str = "") -> str:
    """包一层完整 SVG 文档 / Wrap body in a complete SVG document."""
    t = f"<title>{html.escape(title)}</title>" if title else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">{t}'
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>'
        f"{body}</svg>"
    )


def _esc(s: Any) -> str:
    return html.escape(str(s))


def _fmt(n: float) -> str:
    return f"{n:.2f}".rstrip("0").rstrip(".")


class BarChart:
    """柱状图 / Bar chart."""

    def __init__(self, data: Dict[str, float], width: int = 480, height: int = 300) -> None:
        self.data = data
        self.width = width
        self.height = height

    def render(self) -> str:
        items = list(self.data.items())
        if not items:
            return svg_document(self.width, self.height, "", "bar")
        pad_l, pad_b, pad_t = 50, 40, 20
        plot_w = self.width - pad_l - 20
        plot_h = self.height - pad_b - pad_t
        vmax = max(v for _, v in items)
        vmin = min(0.0, min(v for _, v in items))
        span = vmax - vmin or 1.0
        bar_w = plot_w / len(items)
        parts: List[str] = []
        # 坐标轴
        parts.append(f'<line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t + plot_h}" stroke="#333"/>')
        parts.append(f'<line x1="{pad_l}" y1="{pad_t + plot_h}" x2="{pad_l + plot_w}" y2="{pad_t + plot_h}" stroke="#333"/>')
        for i, (label, val) in enumerate(items):
            h = (val - vmin) / span * plot_h
            x = pad_l + i * bar_w + bar_w * 0.15
            y = pad_t + plot_h - h
            color = PALETTE[i % len(PALETTE)]
            parts.append(f'<rect x="{_fmt(x)}" y="{_fmt(y)}" width="{_fmt(bar_w * 0.7)}" height="{_fmt(h)}" fill="{color}"/>')
            parts.append(f'<text x="{_fmt(x + bar_w * 0.35)}" y="{_fmt(y - 4)}" font-size="11" text-anchor="middle">{_esc(_fmt(val))}</text>')
            parts.append(f'<text x="{_fmt(x + bar_w * 0.35)}" y="{self.height - 12}" font-size="11" text-anchor="middle">{_esc(label)}</text>')
        return svg_document(self.width, self.height, "".join(parts), "bar chart")


class LineChart:
    """折线图 / Line chart."""

    def __init__(self, points: Sequence[float], width: int = 480, height: int = 300) -> None:
        self.points = list(points)
        self.width = width
        self.height = height

    def render(self) -> str:
        pts = self.points
        if not pts:
            return svg_document(self.width, self.height, "", "line")
        pad_l, pad_b, pad_t = 40, 30, 20
        plot_w = self.width - pad_l - 20
        plot_h = self.height - pad_b - pad_t
        vmax, vmin = max(pts), min(pts)
        span = vmax - vmin or 1.0
        coords = []
        for i, v in enumerate(pts):
            x = pad_l + (i / max(1, len(pts) - 1)) * plot_w
            y = pad_t + plot_h - ((v - vmin) / span) * plot_h
            coords.append((x, y))
        poly = " ".join(f"{_fmt(x)},{_fmt(y)}" for x, y in coords)
        parts = [f'<polyline points="{poly}" fill="none" stroke="{PALETTE[0]}" stroke-width="2"/>']
        for x, y in coords:
            parts.append(f'<circle cx="{_fmt(x)}" cy="{_fmt(y)}" r="3" fill="{PALETTE[0]}"/>')
        return svg_document(self.width, self.height, "".join(parts), "line chart")


class PieChart:
    """饼图 / Pie chart."""

    def __init__(self, data: Dict[str, float], size: int = 300) -> None:
        self.data = data
        self.size = size

    def render(self) -> str:
        items = [(k, v) for k, v in self.data.items() if v > 0]
        total = sum(v for _, v in items)
        if total <= 0:
            return svg_document(self.size, self.size, "", "pie")
        cx = cy = self.size / 2
        r = self.size * 0.4
        parts: List[str] = []
        angle = -math.pi / 2
        for i, (label, val) in enumerate(items):
            sweep = val / total * 2 * math.pi
            x1, y1 = cx + r * math.cos(angle), cy + r * math.sin(angle)
            angle += sweep
            x2, y2 = cx + r * math.cos(angle), cy + r * math.sin(angle)
            large = 1 if sweep > math.pi else 0
            color = PALETTE[i % len(PALETTE)]
            parts.append(
                f'<path d="M {_fmt(cx)} {_fmt(cy)} L {_fmt(x1)} {_fmt(y1)} '
                f'A {_fmt(r)} {_fmt(r)} 0 {large} 1 {_fmt(x2)} {_fmt(y2)} Z" fill="{color}"/>'
                f'<title>{_esc(label)}: {_esc(_fmt(val))}</title>'
            )
        return svg_document(self.size, self.size, "".join(parts), "pie chart")


class TreeChart:
    """层级树图 / Hierarchical tree chart."""

    def __init__(self, tree: Dict[str, Any], width: int = 480, height: int = 300) -> None:
        self.tree = tree
        self.width = width
        self.height = height

    def render(self) -> str:
        nodes: List[Tuple[str, float, float]] = []
        edges: List[Tuple[float, float, float, float]] = []

        def walk(node: Any, depth: int, slot: float, span: float) -> float:
            x = pad_l + slot * plot_w
            y = pad_t + depth * level_h
            if isinstance(node, dict):
                for k, v in node.items():
                    label = k
                    break
                else:
                    label = "{}"
                child = node.get(label) if isinstance(node, dict) else None
            else:
                label, child = str(node), None
            nodes.append((label, x, y))
            if isinstance(child, dict) and child:
                first = None
                for i, (ck, cv) in enumerate(child.items()):
                    cx = walk({ck: cv}, depth + 1, slot + span * i / len(child), span / len(child))
                    edges.append((x, y, cx, pad_t + (depth + 1) * level_h))
                    if first is None:
                        first = cx
                return x
            return x

        pad_l, pad_t = 40, 30
        plot_w = self.width - 2 * pad_l
        level_h = 70
        if self.tree:
            walk(self.tree, 0, 0.5, 1.0)
        parts = [f'<line x1="{_fmt(x1)}" y1="{_fmt(y1)}" x2="{_fmt(x2)}" y2="{_fmt(y2)}" stroke="#999"/>'
                 for x1, y1, x2, y2 in edges]
        for label, x, y in nodes:
            parts.append(f'<circle cx="{_fmt(x)}" cy="{_fmt(y)}" r="14" fill="{PALETTE[0]}"/>')
            parts.append(f'<text x="{_fmt(x)}" y="{_fmt(y + 4)}" font-size="10" fill="#fff" text-anchor="middle">{_esc(label[:6])}</text>')
        return svg_document(self.width, self.height, "".join(parts), "tree chart")


def svg_fingerprint(svg: str) -> str:
    """SVG 内容 SHA-256 指纹（用于可验证/可复现）。"""
    return hashlib.sha256(svg.encode("utf-8")).hexdigest()
