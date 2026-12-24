<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-rag · 零成本可验证检索

不靠 embedding 模型：文档切块 + BM25 词频检索，结果可解释。

## 这是什么 / What is it

**中文**：`axima-rag` 是 Axima 的核心技术模块，提供**零成本、可验证**的检索。别人的 RAG 靠 embedding 模型（要钱、要 API、要向量库），本模块用经典 BM25 词频检索——纯标准库、无需模型。中文按字 + bigram 切分，英文按词；每条命中带词频贡献，透明可解释。可与 `axima-agent-flux` 压缩、`axima-cjk` 分词组合。

**English**: `axima-rag` is a core technology module providing **zero-cost, verifiable** retrieval. Unlike embedding-based RAG (costly, API/DB dependent), it uses classic BM25 term retrieval — pure standard library, no model. Chinese is tokenized by char + bigram, English by word; each hit carries interpretable term contributions.

## 如何使用 / How to use

**中文**：

```python
from rag import BM25Index, Document

idx = BM25Index()
idx.add_documents([Document("d1", "Axima 是可验证的上下文压缩技术栈")], chunk_size=100)
hits = idx.search("可验证 压缩", top_k=3)
for h in hits:
    print(h.doc_id, h.score, h.contributions)
```

**English**: Build a `BM25Index`, `add_documents()` (auto-chunked), `search(query)` for ranked hits with contributions.

## 可验证性 / Verifiability

**中文**：每条命中返回 `contributions`（每个查询词的得分贡献），你能看到为什么这篇文档被检索到，而不是黑盒向量相似度。

**English**: Each hit returns `contributions` (per-query-term score), so you can see why a document was retrieved — not a black-box vector similarity.

## 免费 / Free

**中文**：Axima 全系列完全免费，不收取任何费用；本模块不需要任何付费 embedding API。

**English**: The entire Axima series is free; this module needs no paid embedding API.

## 许可 / License

MIT © 2026 alanchan-io
