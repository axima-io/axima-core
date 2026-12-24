<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-kb · 零成本知识层

实体识别 + 关系抽取 + 三元组图谱 + 图查询，纯标准库自研，无需模型/API。

## 这是什么 / What is it

**中文**：`axima-kb` 是 roadmap「数据/知识层 KB/GRAPH/QUERY」方向的落地。纯标准库实现：实体识别（专有名词/技术术语/中文名词短语）→ 关系抽取（中文「是/提供/使用/属于」+ 英文 is/uses/provides）→ 三元组知识图谱 → 三种查询 + 多跳路径查询。每条三元组带来源句，可追溯验证。真实语料 7 句→7 三元组，查询/路径/验证全通过。与 `axima-rag`（检索片段）互补——本模块抽取「结构化事实」。

**English**: Zero-cost knowledge layer: entity recognition → relation extraction → triple graph → query + multi-hop paths. Standard library only, no model/API. Every triple is traceable to its source. Real corpus: 7 sentences → 7 triples. Complements axima-rag (retrieves fragments).

## 如何使用 / How to use

**中文**：

```python
from kb import KnowledgeGraph

g = KnowledgeGraph()
g.ingest("Axima 使用 BM25 词频检索。")
g.ingest("Axima-Flux 提供可验证压缩引擎。")
print(g.query(subject="Axima"))       # [(Axima, 使用, BM25 词频检索)]
print(g.path("Axima", max_hops=2))    # 多跳路径
print(g.verify(g.triples[0]))         # True（可追溯）
```

**English**: `ingest(text)` extracts triples; `query(subject/predicate/object)` filters; `path(start, max_hops)` does multi-hop; `verify(triple)` checks traceability.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `kb-build` / `kb-query` 命令（`discover()` 自动加载）、`axima-mcp` 的 `kb_build` / `kb_query` 工具（标准 `tools/call`）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文（诚实）**：关系抽取是**模式匹配**，只认预定义句式（「X 使用 Y」等），不认隐含/复杂语义；实体识别有规则降噪但仍有噪音。这是确定性、零成本、可验证的**浅层知识抽取**，不是 LLM 级信息抽取。适合结构化程度较高的技术文档。

**English (honest)**: Relation extraction is pattern-based (predefined sentence patterns), not semantic understanding; entity recognition still has noise. This is deterministic, zero-cost, traceable shallow extraction — not LLM-grade IE.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。`sample.txt` 是真实语料。运行 `python test_kb.py` 与 `python test_integration.py`。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

roadmap 数据/知识层，与 `axima-rag`（检索）互补。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
