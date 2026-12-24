<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-bpe · BPE 子词切分

真正的 Byte-Pair Encoding：从语料学合并规则，encode/decode 100% 可逆。

## 这是什么 / What is it

**中文**：`axima-bpe` 系 LLM 时代最基础嘅表示层技术。纯标准库实现真正嘅 BPE——从语料统计相邻 pair 频次、学合并规则、编码成子词。经典样例学出 `lo/low/er/est` 等规则；真实 Axima 语料 7 句全部 roundtrip 无损。补 `axima-agent-harness`「每 4 字符 1 token」近似计数嘅缺口——提供确定性、可复核嘅子词 token 计数。

**English**: Real BPE: learns merge rules from a corpus by pair frequency, encodes into subwords, decode is lossless. Classic `low/lower/lowest` rules learned; 7 real Axima sentences roundtrip. Augments the harness's rough token estimate with exact subword counts.

## 如何使用 / How to use

**中文**：

```python
from bpe import BPETokenizer

tok = BPETokenizer().learn(["low lower lowest"] * 5, num_merges=10)
tokens = tok.encode("lower")        # ['low', 'er</w>']
assert tok.decode(tokens) == "lower"
print(tok.token_count("lower"))     # 2
```

**English**: `learn(corpus, num_merges)` then `encode` / `decode` / `token_count`; all deterministic.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `bpe-learn` / `bpe-encode` 命令（`discover()` 自动加载）、`axima-mcp` 的 `bpe_encode` / `bpe_count` 工具（标准 `tools/call`）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文（诚实）**：呢个系**字符级 BPE**（用词尾标记 `</w>`），唔系 byte-level BPE（GPT-2 那种处理任意 Unicode 字节）；词表靠语料学出，未见过嘅词 fallback 到字符。确定性、可复现、无损，适合 token 计数同教学，唔系生产级 tokenizer。

**English (honest)**: This is character-level BPE (with `</w>` marker), not byte-level BPE (GPT-2 style); unseen words fall back to characters. Deterministic, reproducible, lossless — suitable for token counting and teaching, not a production tokenizer.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。运行 `python test_bpe.py` 与 `python test_integration.py`。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

表示层技术，补 `axima-agent-harness` token 计数缺口，与 `axima-cjk`（分词）互补。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
