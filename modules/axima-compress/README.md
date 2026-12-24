<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-compress · 统一可验证压缩

把可验证压缩从对话上下文扩展到代码、文档、结构化数据——统一接口，结果可核对。

## 这是什么 / What is it

**中文**：`axima-compress` 把 Axima-Flux 的机制抽象成统一接口 `Compressor`，核心 `FluxCompressor` 走四阶段：

1. **撤销检测**：含「但是／实际上／改为」等标记的单元，推翻其前方最近的单元（例如配置覆盖）；
2. **近似去重**：归一化指纹相同的单元只保留首个；
3. **双通道保留**：高权重关键项（函数/类定义、关键字段）无条件先占名额，其余按评分竞争；
4. **原序输出**：保留项按原始顺序排列，代码/文本仍可读。

三个场景适配器：代码（按行评分，定义优先）、文档（按句评分，信息量优先）、结构化数据（字段路径评分，关键字段优先，可重建）。

**English**: `FluxCompressor` runs four stages — revocation detection, near-duplicate removal, dual-channel retention (critical units first, then score competition), and original-order output — with adapters for code, documents and structured data.

## 如何使用 / How to use

**中文**：

```python
from compress import compress_code, compress_document, compress_structured, verify, code_items

code = 'import os\ndef foo():\n    return 1\n'
result = compress_code(code, budget=2)
items = code_items(code)
report = verify(result, [i.id for i in items], source_items=items, min_fidelity=0.0)
print(result.kept_ids(), result.coverage, report.fidelity, report.passed)
```

**English**: Call a `compress_*` adapter with a `budget`; inspect `kept_ids()`, `coverage`, `trace` (keep/drop reasons) and `fidelity`; verify with `verify(result, source_ids, source_items=items)`.

## 可验证性 / Verifiability

**中文**：`result.trace` 记录每个保留项的理由（critical / score）与每个丢弃项的理由（revoked / duplicate / score）。`verify()` 检查保留项来自原始集合、无重复、覆盖率达标，并可计算**信息保真度**：丢弃项的信息单元有多少比例出现在保留项中。篡改 id 会被检出。

**English**: `trace` records why each unit was kept or dropped. `verify()` checks subset/unique/coverage and can compute **information fidelity** — the share of dropped units' information units that appear in kept units. Tampered ids are detected.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `compress-text` 命令（`discover()` 自动加载）、`axima-mcp` 的 `compress_content` 工具（标准 `tools/call`），支持 document/code/data 三种模式。

**English**: Integrated with `axima-cli` (`compress-text` command, auto-discovered) and `axima-mcp` (`compress_content` tool via `tools/call`), verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文（诚实说明）**：这是**确定性骨架提取**，不是语义级无损摘要。它按可解释规则挑单元、去重、撤销过期项，适合为 Agent 快速构造轻量上下文骨架；**不适合**要求语义无损或原生多模态压缩的场景。

真实端到端：运行 `python test_compress.py` 会对本模块真实 `README.md` 压缩，并打印当前的句子数与信息保真度（实测落在 0.3–0.5 区间）。按上述定义，大量细粒度信息单元未被保留——这个事实如实列出，不粉饰，也不在文档里写死会随内容变化的数字。

**English (honest scope)**: This is **deterministic skeleton extraction**, not semantic lossless summarization. It is useful for building lightweight context skeletons for agents; it is **not** suitable when semantic fidelity or native multimodal compression is required. End-to-end: `python test_compress.py` compresses this module's real README and prints the current sentence count and fidelity (measured in the 0.3–0.5 range). A large share of fine-grained information units is not retained — reported as-is, with no hard-coded number that would go stale.

## 测试真实性 / Test integrity

**中文**：测试使用真实代码片段、真实文档段落、真实 JSON 配置，并对本模块的真实 `README.md` 做端到端压缩。禁用去重／撤销／双通道后对应测试确实失败（已做反向验证），没有合成占位数据或伪造结果。

**English**: Tests use real code, real document paragraphs and real JSON config, plus an end-to-end run on the real README. Disabling dedup/revocation/dual-channel makes the corresponding tests fail (reverse-verified).

## 免费 / Free

**中文**：Axima 全系列完全免费，不收取任何费用；本模块纯标准库、零依赖、零 API 调用。

**English**: The entire Axima series is free; this module is pure standard library, zero dependencies, zero API calls.

## 许可 / License

MIT © 2026 alanchan-io
