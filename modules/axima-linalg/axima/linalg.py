"""轻量线性代数 / Lightweight linear algebra.

纯标准库实现向量/矩阵运算同 TF-IDF 向量化：点积、范数、余弦相似度、
矩阵乘/转置、TF-IDF。支撑 rag 检索同相似度计算，确定性、可验证。

Standard library only. Vectors, matrices, cosine similarity and TF-IDF
for retrieval and similarity. Deterministic and verifiable.
"""

from __future__ import annotations

import math
from collections import Counter
from typing import Dict, List, Sequence

Vector = List[float]
Matrix = List[List[float]]


def dot(a: Vector, b: Vector) -> float:
    """点积 / Dot product."""
    if len(a) != len(b):
        raise ValueError("dimension mismatch")
    return sum(x * y for x, y in zip(a, b))


def norm(v: Vector) -> float:
    """欧氏范数 / Euclidean norm."""
    return math.sqrt(sum(x * x for x in v))


def cosine(a: Vector, b: Vector) -> float:
    """余弦相似度 / Cosine similarity ∈ [-1, 1]."""
    denom = norm(a) * norm(b)
    if denom == 0:
        return 0.0
    return dot(a, b) / denom


def add(a: Vector, b: Vector) -> Vector:
    if len(a) != len(b):
        raise ValueError("dimension mismatch")
    return [x + y for x, y in zip(a, b)]


def scale(v: Vector, k: float) -> Vector:
    return [x * k for x in v]


def transpose(m: Matrix) -> Matrix:
    """矩阵转置 / Matrix transpose."""
    if not m:
        return []
    return [list(col) for col in zip(*m)]


def matmul(a: Matrix, b: Matrix) -> Matrix:
    """矩阵乘 / Matrix multiplication."""
    if not a or not b:
        return []
    b_t = transpose(b)
    if any(len(row) != len(b) for row in a):
        raise ValueError("matrix dimension mismatch")
    return [[dot(row, col) for col in b_t] for row in a]


def tfidf_vectors(corpus: Sequence[str], tokenizer=None) -> tuple:
    """从语料构建 TF-IDF 向量 / Build TF-IDF vectors from a corpus.

    tokenizer: 可选分词函数，默认 str.split()；中文可传按字切分函数。
    返回 (doc_vectors, vocab)；词按首次出现顺序编号。
    """
    tokenize = tokenizer or (lambda text: text.lower().split())
    tokenized = [tokenize(text) for text in corpus]
    vocab: List[str] = []
    seen = set()
    for doc in tokenized:
        for token in doc:
            if token not in seen:
                seen.add(token)
                vocab.append(token)
    n = len(tokenized)
    df = Counter()
    for doc in tokenized:
        for token in set(doc):
            df[token] += 1
    vectors: List[Vector] = []
    for doc in tokenized:
        counts = Counter(doc)
        vec = []
        for token in vocab:
            tf = counts.get(token, 0) / len(doc) if doc else 0
            idf = math.log((n + 1) / (df.get(token, 0) + 1)) + 1
            vec.append(tf * idf)
        vectors.append(vec)
    return vectors, vocab


def similarity_matrix(vectors: Sequence[Vector]) -> Matrix:
    """成对余弦相似度矩阵 / Pairwise cosine similarity matrix."""
    return [[cosine(a, b) for b in vectors] for a in vectors]


def to_dict(values: Dict[str, float]) -> dict:
    return {k: round(float(v), 6) for k, v in values.items()}
