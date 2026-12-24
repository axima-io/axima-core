<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-compress-quality · 压缩保真度提升

用确定性算法提高保真度：语义去重 + 贪心最大覆盖，真实对比、数字不虚报。

## 这是什么 / What is it

**中文**：Axima 现有压缩按「信息单元数」top-k 筛选，会重复保留重叠信息、丢掉只被少数单元覆盖的信息。本模块用两种确定性改进：**语义指纹去重**（词序无关，`hello world` 与 `world hello` 同指纹）和**贪心最大覆盖**（每步选覆盖最多「尚未覆盖的原始信息」的单元）。真实 Axima 语料实测：budget=2/3/4 保真度分别 0.394→0.544、0.572→0.659、0.646→0.784（+0.151/+0.087/+0.138）。数字由基准计算，不虚报。

**English**: Deterministic fidelity improvements: order-independent semantic dedup plus greedy maximum coverage. Real corpus: fidelity 0.394→0.544 (budget 2), 0.572→0.659 (3), 0.646→0.784 (4). Numbers computed by the benchmark, not self-reported.

## 如何使用 / How to use

**中文**：

```python
from quality import compare, greedy_cover_compress

corpus = ["Axima 可验证压缩引擎", "评分竞争双通道去重", "零模型零成本"]
result = compare(corpus, budget=2)
print(result["old_fidelity"], result["new_fidelity"], result["improvement"])

better = greedy_cover_compress(corpus, budget=2)
```

**English**: `compare(corpus, budget)` honestly compares top-k vs greedy coverage using the shared fidelity definition; `greedy_cover_compress()` returns the improved result.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `quality-compare` 命令（`discover()` 自动加载）、`axima-mcp` 的 `quality_compare` 工具（标准 `tools/call`）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文**：保真度是「信息单元覆盖」的近似，不等于语义等价；贪心覆盖优化的是覆盖度，不是可读性。提升幅度因语料而异，实时打印、不写死。

**English**: Fidelity approximates information-unit coverage, not semantic equivalence; gains vary by corpus and are printed live, not hard-coded.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。`sample.txt` 是真实语料。运行 `python test_quality.py` 与 `python test_integration.py`。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

补 Axima 核心「可验证压缩」的技术软肋（保真度），与 `axima-compress`（筛选式）、`axima-benchmark`（测量）协同。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
