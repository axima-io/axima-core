# axima-viz · 确定性 2D SVG 可视化

纯标准库生成 SVG：柱状/折线/饼/树图。同样输入字节级相同，可验证、可版本控制。

## 这是什么 / What is it

**中文**：`axima-viz` 是确定性 2D 可视化模块，与 Axima-RT（3D WebGPU 渲染）定位不同——它用纯标准库输出 SVG 文本，无需浏览器。同样输入产生字节级相同的 SVG，配 SHA-256 指纹，可验证、可复现、可 diff。

**English**: `axima-viz` is deterministic 2D SVG visualization (distinct from Axima-RT's 3D WebGPU). Pure standard library, byte-identical output with SHA-256 fingerprint.

## 如何使用 / How to use

```python
from viz import BarChart, LineChart, PieChart, TreeChart, svg_fingerprint
svg = BarChart({"A": 3, "B": 7}).render()
print(svg_fingerprint(svg))
```

## 边界 / Limits

**中文**：固定配色与布局的基础图表，不含交互、动画或坐标轴刻度自动优化；适合报告、徽章、可复现数据图。

**English**: Basic charts with fixed palette/layout; no interactivity or animation; suited for reports, badges, reproducible figures.

## 免费 / Free

Axima 全系列完全免费，不收取任何费用。

## 许可 / License

MIT © 2026 alanchan-io
