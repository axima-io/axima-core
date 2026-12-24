<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-reversible · 可逆无损压缩

字典编码 + 差分编码 + varint，压缩后 100% 还原——逐字可验证，零信息损失。

## 这是什么 / What is it

**中文**：`axima-reversible` 同「抽取式压缩」（保留部分原文、丢信息）完全相反：佢系**可逆无损**——`decode(encode(text)) == text` 逐字相等。技术上用三部分自研：① 字典编码（高频 token → 小 id）；② 差分编码（存相邻 id 的差）；③ varint（小整数用 1 字节）。真实语料实测 100% 还原；重复文本压缩率 0.375（20 次重复），短文本因字典开销 ratio > 1（如实列出）。

**English**: Reversible lossless compression: `decode(encode(text)) == text` exactly. Self-developed: dictionary coding (frequent tokens → small ids) + delta coding + varint. Real corpus: 100% round-trip; repeated text ratio 0.375 (x20); short text ratio > 1 due to dictionary overhead (reported honestly).

## 如何使用 / How to use

**中文**：

```python
from reversible import encode, decode, verify_roundtrip

text = "Axima 可验证压缩 Axima 可验证压缩"
packed = encode(text)
assert decode(packed) == text          # 100% 还原
assert verify_roundtrip(text)          # True
print(packed.ratio)                    # 字节压缩率
```

**English**: `encode(text)` → Packed; `decode(packed)` restores exactly; `verify_roundtrip()` checks losslessness; `ratio` is byte-level.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `rev-encode` / `rev-roundtrip` 命令（`discover()` 自动加载）、`axima-mcp` 的 `rev_encode` / `rev_roundtrip` 工具（标准 `tools/call`）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文（诚实）**：无损压缩嘅代价系——短文本/低重复文本因为字典开销，编码后可能比原文大（ratio > 1），只有重复度高嘅文本先有压缩收益。同抽取式压缩比：抽取式丢信息但一定变小，可逆式不丢信息但未必变小。呢个系信息论嘅必然取舍，如实列出。

**English (honest)**: Lossless compression's cost: short/low-redundancy text may grow (ratio > 1) due to dictionary overhead; only high-redundancy text shrinks. Unlike extractive compression (always smaller, loses info), reversible never loses info but may not shrink — an information-theoretic tradeoff, reported as-is.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。`sample.txt` 是真实语料。运行 `python test_reversible.py` 与 `python test_integration.py`。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

同 `axima-compress`（有损抽取）、`axima-agent-flux`（有损压缩）互补——提供一条「零信息损失」嘅压缩路径。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
