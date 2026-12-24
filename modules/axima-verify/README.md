<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-verify · 跨实现等价性差分验证

把「A 实现与 B 实现核心算法一致」这类声明，变成**可证伪、可复算、防篡改**的差分实验：固定真实输入 → 跑两个实现 → 逐字段差分（区分「相等 / 仅标点 / 实质分歧」）→ 诚实报告一致率 → 整轮 hash 承诺 + 反向验证。

> 真实实测见 [REAL_DATA.md](REAL_DATA.md)：对 `axima-agent-flux` 的 Rust 核心与 `py_compress.py`「核心算法一致」声明做差分，严格一致率 0.0、实质分歧 4 项，声明被证伪。全部由真实双实现运行得出。

## 这是什么 / What is it

**中文**：这不是又一个压缩器、评测基准或证据链——是一个**通用差分验证引擎**。输入任意两份「声称一致」的实现输出，即可逐字段核验。内置首个真实用例：Axima 系列自己声明「Python fallback 核心算法与 Rust 版本一致 / 对齐 Rust 版」（见 `axima-agent-flux/agent/py_compress.py` 头部与 `is_detail` 注释），本模块实测发现分类优先级（Rust 撤销优先 vs Python 细节优先）、英文大小写、评分公式、句末标点均有分歧，该声明不成立。

与现有 70+ 仓库完全不同：suite 横向比不同压缩器保真度、benchmark 算单压缩器保真率、proof/audit 管证据链；本模块验证**两份实现是否真的等价**，是全新维度，且是「可验证」核心主张的终极自检。

**English**: A general cross-implementation differential testing engine. Given two outputs claimed to be equivalent, it compares field-by-field and separates exact equality, punctuation-only differences, and real mismatches, with a tamper-evident hash commitment. Built-in real case: Axima's own claim that its Python fallback matches its Rust core is falsified (4 real mismatches). Distinct from all 70+ existing repos.

## 单独使用 / Standalone use

**中文**：**完全独立可用**——纯标准库、零第三方依赖、零兄弟仓库依赖。仓库自带 `flux_snapshot.json`（真实双实现采集的输出快照），clone 后 `python test_verify.py` 与 `python test_integration.py` 即可跑，无需 Rust 或任何 Axima 兄弟模块。若要实时重跑双实现，设 `AXIMA_FLUX_PY=<py_compress.py>` 与 `AXIMA_FLUX_RUST_CLI=<cli.exe>` 即可（可选）。

**English**: Fully standalone — standard library only, no sibling dependency. Self-contained `flux_snapshot.json` lets both test files run on a fresh clone. Optionally set `AXIMA_FLUX_PY` / `AXIMA_FLUX_RUST_CLI` to re-run live against both real implementations.

## 如何使用 / How to use

**中文**：

```python
import verify as vf

# 1. 通用引擎：验证任意两份「声称一致」的实现输出
r = vf.verify_equivalence("my claim", input_data, out_a, out_b, ["field1", "field2"])
print(r.agreement, r.equivalent, vf.verify(r))

# 2. 内置真实用例：Flux Rust 核心 vs Python fallback
r = vf.flux_snapshot_report()
print(vf.report_table(r))      # 真实差分表
print(vf.verify(r))            # True：承诺成立（注意承诺成立 ≠ 两实现等价）
```

**English**: See code above. `verify(report)` checks commitment integrity; `report.equivalent` answers whether the equivalence claim holds.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：`axima-cli` 的 `verify-diff` / `verify-check`（`discover()` 自动加载）、`axima-mcp` 的 `verify_diff` / `verify_check` / `verify_generic`（标准 `tools/call`，handler 返回 JSON 字符串）。`verify_generic` 让 Agent 直接对任意两份输出做差分。集成测试实测通过。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文（诚实）**：差分基于同结构 dict 的字段值对比；`normalize()` 仅去标点与空白来标记「仅标点差异」，不做语义等价判断；hash 承诺保证「差分结果未被篡改 + 可复算」，不保证采集快照的准确性（快照来自一次真实运行，实时验证请用 `run_live` 或设环境变量）。发现分歧后修复实现不在本模块范围，本模块只负责诚实揭露。

**English (honest)**: Field-value diff over same-shape dicts; `normalize()` only strips punctuation/whitespace, not semantic equivalence. Commitment guarantees report integrity/reproducibility, not snapshot provenance (use `run_live` for live re-collection). Finding divergence is the scope; fixing the compared implementations is not.

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
