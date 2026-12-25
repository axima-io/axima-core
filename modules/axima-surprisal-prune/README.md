<div align="center"><img src="https://raw.githubusercontent.com/axima-io/.github/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-surprisal-prune · 零模型 surprisal 上下文修剪

参照 LLMLingua 路线的「按信息量修剪 token」思路，用纯标准库 n-gram surprisal 做确定性修剪，并强制保留数字、路径、标识符与哈希。

## 这是什么 / What is it

**中文**：参照 *LLMLingua*（arXiv:2310.05736）与 *LLMLingua-2*（arXiv:2403.12968）的 token 级信息筛选思想，本模块不调用任何神经网络或大模型，而是用参考语料的二元组条件概率计算每个 token 的 surprisal（信息熵代理分数），支持 query 相关性加权，并对文件路径、数字参数、下划线标识符、hex 哈希强制保护。与「先摘要再提问」不同，它按 token 原顺序保留原文片段，不做幻觉式改写。

**English**: A zero-model, zero-dependency surprisal pruner inspired by LLMLingua / LLMLingua-2. Scores tokens with n-gram conditional entropy (not neural perplexity), supports query relevance weighting, and always protects paths, numbers, snake_case identifiers, and hex hashes. Rebuilds original-order text spans without rewriting.

## 如何使用 / How to use

**中文**：

```python
from surprisal import SurprisalPruner

pruner = SurprisalPruner().fit(reference_texts)
res = pruner.prune(
    "Status normal normal normal. Read src/api/config.py and set timeout_ms=3000.",
    keep_ratio=0.4,
    query="timeout",
)
print(res["text"], res["compression_ratio"])
```

CLI：`axima surprisal-prune 0.5`（经宿主注册命令 `surprisal-prune`）。MCP 工具：`surprisal_prune`。

**English**: `SurprisalPruner().fit(corpus).prune(text, keep_ratio=..., query=...)` returns pruned text plus token counts and honest `budget_exceeded` flags.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 命令 `surprisal-prune`（支持 `discover()` 自动加载）、`axima-mcp` 工具 `surprisal_prune`（标准 `tools/call`）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文**：评分是 n-gram 统计 surprisal 代理，**不是** LLM 神经困惑度，压缩效果不等同于 LLMLingua 原论文数字。当受保护 token 数量本身超过预算时，保护优先，模块如实返回 `budget_exceeded: true` 而绝不丢弃关键参数。输出是原文子串拼接，衔接处可能不流畅。

**English**: Surprisal here is an n-gram proxy, not neural perplexity. Protected tokens override the budget and are reported via `budget_exceeded`. Output is an excerpt, not a fluent summary.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。运行 `python test_surprisal.py` 与 `python test_integration.py`。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

补充 `axima-compress`（单元级筛选）与 `axima-bpe`（子词切分）之间的 token 级修剪层，与 `axima-compress-quality` 的保真度评估互补。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
