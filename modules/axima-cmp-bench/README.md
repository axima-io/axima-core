<div align="center"><img src="https://raw.githubusercontent.com/axima-io/.github/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-cmp-bench · 多策略上下文压缩执行基准

超越「只看 token 省了多少」：同时测任务成功率、累计输入 token、压缩触发次数、重读次数，以及相对全上下文策略「多解了/少解了哪些任务」。

## 这是什么 / What is it

**中文**：参照 *Beyond Token Savings: A Systematic Study of Context Compression in LLM Agents*（arXiv:2609.32961）的研究视角，本模块把压缩策略拆成「保留什么、何时压缩、保留多少」来独立评估。内置 `full`、`keep_last_n`、`threshold_tail`、`greedy_coverage`、`random_keep` 五种确定性策略，对带关键针（needles）的多步任务序列回放，统计成功率、最终上下文 token、累计输入 token（含失败后的重读成本）、压缩次数、重读次数与 `gained_vs_full` / `lost_vs_full` 任务名集合。全部数字由实际回放计算，固定随机种子。

**English**: An honest, deterministic benchmark harness comparing five context compaction strategies on multi-step tasks with gold needles. Reports solve rate, final and cumulative input tokens, compaction counts, recheck calls, and exact task-set gains/losses relative to full context. Pure standard library, fixed seed.

## 如何使用 / How to use

**中文**：

```python
import json
from cmp_bench import run_benchmark, format_report

tasks = json.load(open("benchmark_tasks.json", encoding="utf-8"))
report = run_benchmark(tasks, budgets=[25, 100])
print(format_report(report))
# keep_last_n 在紧预算下会丢掉早期关键针，lost_vs_full 直接列出丢了哪几个任务
```

CLI：`axima cmp-bench`（可选参数 `tasks.json budget1 budget2...`）。MCP 工具：`cmp_bench`。

**English**: `run_benchmark(tasks, budgets=[...])` returns structured results; `format_report(report)` renders a compact table.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 命令 `cmp-bench`（`discover()` 可自动加载）、`axima-mcp` 工具 `cmp_bench`（标准 `tools/call`）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文**：token 数使用确定性代理估算（英文词/数字或每个汉字计 1），**不是**任何真实模型 tokenizer 输出；基准不调用 LLM，成功率表示「关键针是否留在最终上下文」，不是真实模型任务完成率，也不测真实网络延迟。用于策略对比与回归测试，不用于宣称原论文模型结论。

**English**: Tokens use a deterministic word/CJK proxy, not a model tokenizer. Solve rate measures needle retention in replayed context, not LLM task completion. Pure simulation, no network or API calls.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。随附真实结构样例 `benchmark_tasks.json`（5 个任务）。运行 `python test_cmp_bench.py` 与 `python test_integration.py`。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

为 `axima-compress`、`axima-compress-quality`、`axima-surprisal-prune` 提供统一的横向对比基准，补足 `axima-benchmark` 侧重信息单元保真度之外的「任务成败 + 累计成本」视角。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
