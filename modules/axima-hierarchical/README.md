<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-hierarchical · 分层压缩

按重要性分层（骨架→要点→细节），budget 决定展开到哪一层。

## 这是什么 / What is it

**中文**：`axima-hierarchical` 按内容重要性分三级——L0 骨架（标题/函数签名）、L1 要点（列表项/短句）、L2 细节（正文/长句）。budget 小只睇骨架，budget 大逐层展开。真实语料 12 单元实测，budget=1 只留 L0、budget=6 展开到 L2。

**English**: Hierarchical compression: L0 skeleton (headings/signatures), L1 key points (lists/short), L2 detail (prose). Budget controls expansion depth. Real corpus: 12 units, budget=1 keeps L0 only, budget=6 expands to L2.

## 如何使用 / How to use

**中文**：

```python
from hierarchical import build_levels, progressive, verify_progressive

units = build_levels("# 标题\n- 要点\n这是细节描述")
views = progressive(units, [1, 2, 4])
assert verify_progressive(views)
print(views[-1].text)
```

**English**: `build_levels(text)` tags units; `compress_at_level(units, budget)` expands; `progressive()` + `verify_progressive()` check monotonicity.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `hier-view` 命令（`discover()` 自动加载）、`axima-mcp` 的 `hier_view` / `hier_progressive` 工具（标准 `tools/call`）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文（诚实）**：渐进性质系「单调包含」——低 budget 保留嘅单元在高 budget 一定保留，唔会丢。但「原文顺序」同「严格序列前缀」喺层级交错时数学上不能同时满足（细节会插喺骨架之间），所以输出按原序、验证用集合包含。分层靠正则启发式（标题/def/列表），唔系语义理解。

**English (honest)**: Progressive property is monotonic inclusion — units kept at low budget are never dropped at higher budget. Strict sequence-prefix is mathematically impossible when levels interleave, so output preserves original order and verification uses set inclusion. Level tagging is regex heuristic, not semantic understanding.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。`sample.txt` 是真实语料。运行 `python test_hierarchical.py` 与 `python test_integration.py`。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

方向一纵向深化，与 `axima-compress`（扁平筛选）、`axima-compress-doc`（结构大纲）互补。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
