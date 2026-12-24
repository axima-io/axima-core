"""零成本可验证检索 / Zero-cost verifiable retrieval.

不依赖 embedding 模型或向量库：文档切块 + BM25 词频检索，结果带可解释的
词频贡献。中文按字切分、英文按词切分（复用 Axima-CJK 的思路），
可与 ``axima-agent-flux`` 压缩组合。

No embedding model or vector DB: document chunking + BM25 term retrieval,
with interpretable term contributions. Chinese tokenized by character, English
by word (reusing Axima-CJK ideas); composable with ``axima-agent-flux``.

标准库实现，零重依赖 / Standard library only, no heavy deps.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Tuple

_CJK_START = 0x4E00
_CJK_END = 0x9FFF
_WORD_RE = re.compile(r"[a-z0-9]+")


def _is_cjk(ch: str) -> bool:
    return len(ch) == 1 and _CJK_START <= ord(ch) <= _CJK_END


def tokenize(text: str, cjk_bigrams: bool = True) -> List[str]:
    """分词：中文按字（可加 bigram），英文按词 / Tokenize text.

    cjk_bigrams=True 时，相邻 CJK 字额外组成 bigram，提升中文检索精度。
    With cjk_bigrams, adjacent CJK chars also form bigrams for better recall.
    """
    tokens: List[str] = []
    for match in _WORD_RE.findall(text.lower()):
        tokens.append(match)
    cjk_chars = [ch for ch in text if _is_cjk(ch)]
    tokens.extend(cjk_chars)
    if cjk_bigrams:
        tokens.extend(cjk_chars[i] + cjk_chars[i + 1] for i in range(len(cjk_chars) - 1))
    return tokens


@dataclass
class Document:
    """一篇文档 / A document."""

    id: str
    text: str

    def to_dict(self) -> Dict[str, Any]:
        """转为字典 / Convert to a dict."""
        return asdict(self)


@dataclass
class Chunk:
    """一个文档块 / A document chunk."""

    id: str
    doc_id: str
    text: str

    def to_dict(self) -> Dict[str, Any]:
        """转为字典 / Convert to a dict."""
        return asdict(self)


@dataclass
class Hit:
    """一条检索命中 / A retrieval hit."""

    chunk_id: str
    doc_id: str
    score: float
    contributions: Dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """转为字典 / Convert to a dict."""
        return asdict(self)


def chunk_text(text: str, size: int, overlap: int = 0) -> List[str]:
    """把文本切成固定大小的块，可带重叠 / Split text into sized chunks with overlap."""
    if size < 1:
        raise ValueError("size must be >= 1")
    if overlap < 0 or overlap >= size:
        raise ValueError("overlap must be >= 0 and < size")
    chunks: List[str] = []
    start = 0
    step = size - overlap
    while start < len(text):
        chunks.append(text[start:start + size])
        if start + size >= len(text):
            break
        start += step
    return chunks


class BM25Index:
    """BM25 检索索引 / BM25 retrieval index.

    BM25 参数 k1 / b 可配置。索引只保存词频与文档长度，不保存模型。
    BM25 params k1 / b configurable. The index stores only term frequencies
    and document lengths — no model.
    """

    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self._chunks: Dict[str, Chunk] = {}
        self._term_freqs: Dict[str, Counter] = {}
        self._lengths: Dict[str, int] = {}
        self._avg_len = 0.0
        self._df: Counter = Counter()

    @property
    def size(self) -> int:
        """块数量 / Number of chunks."""
        return len(self._chunks)

    def add(self, chunk: Chunk) -> None:
        """添加一个块到索引 / Add a chunk to the index."""
        if chunk.id in self._chunks:
            raise ValueError(f"duplicate chunk id: {chunk.id}")
        tokens = tokenize(chunk.text)
        tf = Counter(tokens)
        self._chunks[chunk.id] = chunk
        self._term_freqs[chunk.id] = tf
        self._lengths[chunk.id] = len(tokens)
        for term in tf:
            self._df[term] += 1
        total = sum(self._lengths.values())
        self._avg_len = total / len(self._lengths) if self._lengths else 0.0

    def add_documents(self, docs: List[Document], chunk_size: int = 500, overlap: int = 50) -> List[Chunk]:
        """把文档切块并全部加入索引 / Chunk documents and add all to the index."""
        added: List[Chunk] = []
        for doc in docs:
            for i, piece in enumerate(chunk_text(doc.text, chunk_size, overlap)):
                chunk = Chunk(id=f"{doc.id}::{i}", doc_id=doc.id, text=piece)
                self.add(chunk)
                added.append(chunk)
        return added

    def _idf(self, term: str) -> float:
        n = len(self._chunks)
        df = self._df.get(term, 0)
        return math.log(1.0 + (n - df + 0.5) / (df + 0.5))

    def search(self, query: str, top_k: int = 5) -> List[Hit]:
        """检索返回 top-k 命中（带词频贡献）/ Retrieve top-k hits with term contributions."""
        q_terms = Counter(tokenize(query))
        hits: List[Hit] = []
        for chunk_id, tf in self._term_freqs.items():
            length = self._lengths[chunk_id]
            score = 0.0
            contributions: Dict[str, float] = {}
            for term, qtf in q_terms.items():
                freq = tf.get(term, 0)
                if not freq:
                    continue
                denom = freq + self.k1 * (1 - self.b + self.b * length / (self._avg_len or 1.0))
                contribution = qtf * self._idf(term) * (freq * (self.k1 + 1)) / denom
                contributions[term] = contribution
                score += contribution
            if score > 0:
                chunk = self._chunks[chunk_id]
                hits.append(Hit(chunk_id, chunk.doc_id, score, contributions))
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:top_k]
