<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-linalg · 轻量线性代数

向量/矩阵运算 + TF-IDF 向量化，纯标准库自研，支撑检索同相似度计算。

## 这是什么 / What is it

**中文**：`axima-linalg` 补系列嘅线性代数地基。纯标准库实现：点积、范数、余弦相似度、向量加减缩放、矩阵乘/转置、TF-IDF 向量化、相似度矩阵。真实中文语料实测：相似文档余弦相似度 0.465、不相关 0.0。可传 tokenizer 支持中文按字切分。

**English**: Lightweight linear algebra: dot/norm/cosine, vector ops, matrix multiply/transpose, TF-IDF vectors and similarity matrix. Real Chinese corpus: similar docs 0.465, unrelated 0.0. Accepts a custom tokenizer for Chinese.

## 如何使用 / How to use

**中文**：

```python
from linalg import cosine, tfidf_vectors, similarity_matrix

print(cosine([1, 2, 3], [1, 2, 3]))  # 1.0
vecs, vocab = tfidf_vectors(
    ["Axima 可验证压缩", "可验证压缩引擎", "无关内容"],
    tokenizer=lambda t: [c for c in t if c.strip()],  # 中文按字
)
print(similarity_matrix(vecs))
```

**English**: See code above; all deterministic, no numpy.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `linalg-cosine` / `linalg-tfidf` 命令（`discover()` 自动加载）、`axima-mcp` 的 `linalg_cosine` / `linalg_tfidf` 工具（标准 `tools/call`）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文（诚实）**：纯 Python 实现，规模细（教学/轻量场景），唔系 numpy 那种高性能计算；TF-IDF 系经典词频方法，唔系语义 embedding。确定性、可复现、零依赖系佢嘅价值。

**English (honest)**: Pure Python, small-scale (teaching/lightweight), not numpy-grade; TF-IDF is classical, not semantic embeddings. Value = deterministic, reproducible, zero-dependency.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。运行 `python test_linalg.py` 与 `python test_integration.py`。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

数学基础层，与 `axima-info`（信息论）、`axima-rag`（BM25 检索）、`axima-ds`（数据结构）互补。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
