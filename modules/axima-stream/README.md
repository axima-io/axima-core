<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-stream · 流式可验证压缩

增量压缩：只处理新增文本，每次输出 hash 凭证串成链，历史改动会断链。

## 这是什么 / What is it

**中文**：`axima-stream` 是新方向「流式可验证压缩」。批量压缩每轮全量重压，对话场景浪费；本模块维护「已保留单元 + 增量缓冲」，缓冲超限才压缩，每次 feed 输出一个凭证（state_hash + 前序链哈希），串成 Merkle 式链。真实语料 8 次 feed、保留 4 单元、链验证通过，篡改历史或状态都会断链。

**English**: Streaming verifiable compression: keeps retained units + a buffer, compresses only when the buffer fills, and emits a chained hash receipt per feed. Real corpus: 8 feeds, 4 retained, chain verifies; tampering with history or state breaks it.

## 如何使用 / How to use

**中文**：

```python
from stream import StreamCompressor

c = StreamCompressor(capacity=4, buffer_limit=2)
r1 = c.feed("Axima 可验证压缩引擎\n零模型零成本")
r2 = c.feed("CJK 分词与检索")
print(c.state.text)       # 当前压缩摘要
print(c.verify())         # True（链 + 状态一致）
```

**English**: `StreamCompressor(capacity, buffer_limit).feed(text)` → Receipt; `state.text` is the current summary; `verify()` checks the chain and state.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `stream-run` 命令（`discover()` 自动加载）、`axima-mcp` 的 `stream_compress` 工具（标准 `tools/call`）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文**：评分是确定性信息单元计数（英文词/中文字），不是语义理解；凭证保证「历史不可悄悄篡改」，不保证「压缩内容语义最优」。

**English**: Scoring is deterministic unit counting, not semantic understanding; receipts guarantee tamper-evidence, not semantic optimality.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。`sample.txt` 是真实语料。运行 `python test_stream.py` 与 `python test_integration.py`。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

新方向（流式压缩），与 `axima-compress`（批量压缩）、`axima-proof`（证据链）协同。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
