<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-corpus · 标准化评测语料集

固定真实语料（分场景）+ 跨模块对比协议：所有压缩模块用同一份语料、同一把尺，数字真正可比。

## 这是什么 / What is it

**中文**：`axima-corpus` 补上核实到嘅缺口——系列有 `axima-benchmark`（测量函数）、`axima-standard`（契约）、`axima-proof`（防篡改），但无一套标准化压缩评测语料集。本模块提供固定、可复现嘅真实语料（4 场景：技术文档/对话/代码/中文）+ 跨模块对比协议（duck typing 调用任意压缩器，零硬依赖）。Flux 嘅 63.1% 靠外部 Compact-Bench，Axima 而家有自己嘅内部基准语料。

**English**: Standardized evaluation corpus: fixed, reproducible real text (4 scenarios: tech doc / dialogue / code / Chinese) + cross-module comparison protocol (duck typing, zero hard dependencies). Axima now has its own internal benchmark corpus instead of relying only on external Compact-Bench.

## 如何使用 / How to use

**中文**：

```python
from corpus import Corpus, evaluate, compare

corpus = Corpus.load("corpus.json")
print(corpus.fingerprint)  # 整集指纹（可复现）

def my_compressor(texts, budget):
    return sorted(texts, key=len, reverse=True)[:budget]

scores = evaluate(corpus, {"mine": my_compressor}, budget=3)
print(compare(scores, "tech_doc"))
```

**English**: `Corpus.load()` loads fixed corpus; `evaluate(corpus, modules, budget)` scores every module on every case; `compare()` sorts by fidelity.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `corpus-info` / `corpus-eval` 命令（`discover()` 自动加载）、`axima-mcp` 的 `corpus_info` / `corpus_evaluate` 工具（标准 `tools/call`）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文（诚实）**：语料集规模细（4 场景各 5-6 句），系「内部可复现基准」，唔等于学术级 benchmark；保真度用信息单元覆盖定义，同 `axima-benchmark` 一致但唔等于语义等价。价值系「统一把尺、数字可比、可复现」。

**English (honest)**: Small corpus (4 scenarios × 5-6 sentences) — an internal reproducible benchmark, not academic-grade; fidelity approximates information-unit coverage, not semantics. Value = one ruler, comparable numbers, reproducibility.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。运行 `python test_corpus.py` 与 `python test_integration.py`。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

标准化护城河嘅「标准语料」环节，与 `axima-benchmark`（测量）、`axima-standard`（契约）、`axima-proof`（凭证）组成完整闭环。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
