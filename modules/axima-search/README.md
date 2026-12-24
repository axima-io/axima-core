# axima-search · 经典搜索与索引

倒排索引、Trie、编辑距离模糊匹配、布尔查询。纯标准库，无模型。

## 这是什么 / What is it

**中文**：`axima-search` 补齐 Axima 的经典信息检索层（与 `axima-rag` 的 BM25 互补，零模型、零依赖）。Trie 前缀树、`levenshtein` 编辑距离、`fuzzy_search`、`InvertedIndex` 倒排索引与 AND/OR/NOT/括号布尔查询，支持中英文 token。

**English**: `axima-search` provides Trie, Levenshtein fuzzy matching and an inverted index with AND/OR/NOT boolean queries — model-free, standard library only.

## 如何使用 / How to use

```python
from search import InvertedIndex, levenshtein
idx = InvertedIndex()
idx.add("d1", "cat dog"); idx.add("d2", "cat bird")
assert idx.boolean_query("cat NOT dog") == ["d2"]
```

## 边界 / Limits

**中文**：精确/布尔检索与编辑距离，不含 BM25 排序（见 axima-rag）、语义向量或中文分词词典（见 axima-cjk）。

**English**: Exact/boolean retrieval and edit distance; no BM25 ranking (axima-rag), semantic vectors or CJK dictionary segmentation (axima-cjk).

## 免费 / Free

Axima 全系列完全免费。

## 许可 / License

MIT © 2026 alanchan-io
