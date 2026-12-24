<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-benchmark · 真实可复现压缩基准

压缩保真度基准，独立计算、不接受自报数字。实测保真度 0.641、单元召回率 0.613（11→5 单元，固定真实语料，可复现：`py test_benchmark.py`）。

## 这是什么 / What is it

**中文**：压缩保真度如果由实现方自己报，就会出现「报 81.6%、实测四十几」的情况。本模块把测量权收归基准：给定同一份真实语料与同一个压缩器，任何人跑出同一个数字。`measure()` 不接受外部传入的保真率参数，指标全部在基准内部算。这是 Axima 系列中的技术模块，可单独使用，也可与其他 Axima 模块组合。

**English**: When implementers self-report fidelity, numbers drift (81.6% claimed vs ~40% measured). This benchmark takes measurement away from implementers: same real corpus + same compressor = same number. `measure()` exposes no parameter to inject a fidelity figure. Standalone or composable within the Axima series.

## 如何使用 / How to use

**中文**：

```python
from benchmark import Corpus, measure

corpus = Corpus.from_file("Axima umbrella 摘录", "corpus.txt")
result = measure(corpus, my_compressor, budget=5, algorithm="my-algorithm")
print(result.fidelity, result.unit_recall, result.deterministic)
```

运行 `py test_benchmark.py` 复现实测数字。

**English**: Build a `Corpus` from a real file, call `measure(corpus, compress_fn, budget)`, read computed metrics. Run `py test_benchmark.py` to reproduce.

## 两个指标 / Two metrics

**中文**：`unit_recall`（单元召回率）= 原始信息单元有多少比例保留下来（全局覆盖）；`fidelity`（保真度）= 每个原始单元的信息被保留比例再取平均（逐项覆盖）。信息单元 = 英文按词、中文按字（去停用词），定义写死在代码里、公开可复核。不同定义会得到不同数字，所以公布数字必须同时公布定义——这正是本模块的价值。

**English**: `unit_recall` is global coverage of original information units; `fidelity` is mean per-item coverage. Units = English words / Chinese characters, stopwords removed. Definitions are fixed in code and reproducible.

## 单独使用 / Standalone use

**中文**：克隆本仓库即可使用，零第三方依赖。`corpus.txt` 是固定真实语料（摘录自 GitHub 上 `alanchan-io/Axima` 总入口 README），保证数字可复现。

**English**: Clone and use with zero dependencies. `corpus.txt` is a fixed real corpus excerpted from the Axima umbrella README, keeping numbers reproducible.

## 接入其他 Axima 模块 / Integration

**中文**：与 `axima-agent-bench` 互补——Bench 测端到端任务的 Token/正确率，本模块测压缩的信息保真度，且指标由基准独立计算、不接受自报。可与 `axima-compress` 组合测量其真实保真度。系列总览见 https://github.com/alanchan-io/Axima

**English**: Complements `axima-agent-bench` (task-level token/accuracy) by measuring compression information fidelity with independently computed metrics. Composes with `axima-compress`. Overview: https://github.com/alanchan-io/Axima

**真正能在 Agent 上使用 / Callable by real Agents**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `bench-measure` 命令（`discover()` 自动加载）、`axima-mcp` 的 `bench_measure` 工具（标准 `tools/call`）。指标由基准独立计算，不接受自报数字。

## 能力与边界 / Scope and limits

**中文**：这两个指标是「信息单元覆盖」的近似，不等于语义等价或人类可读性。适合做可复现的相对比较与防虚报，不适合当作唯一的质量结论。

**English**: These metrics approximate information-unit coverage, not semantic equivalence. Use for reproducible comparison and anti-inflation, not as the sole quality verdict.

## 测试真实性 / Test integrity

**中文**：测试使用固定真实语料，数字实时打印并写死为回归基准（11→5，fidelity 0.641，unit_recall 0.613）；禁用独立计算后相应测试会失败（已做反向验证）。

**English**: Tests use the fixed real corpus; numbers are printed live and pinned as regression values; reverse verification confirms failures when computation is broken.

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
