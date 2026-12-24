"""Byte-Pair Encoding / BPE 子词切分.

纯标准库实现真正的 BPE：从语料学合并规则，encode/decode 100% 可逆。
补 axima-agent-harness「每 4 字符 1 token」近似计数嘅缺口——提供确定性、
可复核嘅子词 token 计数。

Standard library BPE with learned merge rules and lossless encode/decode.

Real BPE (Byte-Pair Encoding) from the LLM world, implemented with the standard
library. Learns merge rules from a corpus; encode/decode are lossless. Provides
deterministic, reproducible subword token counts (augmenting the harness's
rough 4-chars-per-token estimate).
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, List, Sequence, Tuple

_WORD_RE = re.compile(r"\w+|[^\w\s]|\s+", re.UNICODE)
_EOW = "</w>"  # 词尾标记（区分 "ing" 在词中/词尾）


def _split_word(word: str) -> List[str]:
    """把词拆成字符 + 词尾标记 / Split a word into chars + end-of-word."""
    return list(word) + [_EOW]


@dataclass
class BPETokenizer:
    """BPE tokenizer，学完规则后使用 / Learned BPE tokenizer."""

    merges: List[Tuple[str, str]] = field(default_factory=list)
    vocab: set = field(default_factory=set)

    @property
    def merge_rules(self) -> List[Tuple[str, str]]:
        return list(self.merges)

    @property
    def vocab_size(self) -> int:
        return len(self.vocab)

    def learn(self, corpus: Sequence[str], num_merges: int = 50) -> "BPETokenizer":
        """从语料学 BPE 合并规则 / Learn merge rules from a corpus."""
        if num_merges < 0:
            raise ValueError("num_merges must be >= 0")
        # 统计每个词的字符序列频次
        word_counts: Counter = Counter()
        for text in corpus:
            for word in _WORD_RE.findall(text):
                word_counts[tuple(_split_word(word))] += 1

        self.merges = []
        for _ in range(num_merges):
            # 统计相邻 pair 频次
            pairs: Counter = Counter()
            for word_tuple, freq in word_counts.items():
                for i in range(len(word_tuple) - 1):
                    pairs[(word_tuple[i], word_tuple[i + 1])] += freq
            if not pairs:
                break
            # 频次最高，平局按 pair 字典序（确定性）
            best = min(pairs, key=lambda p: (-pairs[p], p))
            if pairs[best] < 2:  # 只合并出现 >=2 次的（否则无意义）
                break
            self.merges.append(best)
            # 应用合并到所有词
            new_counts: Counter = Counter()
            for word_tuple, freq in word_counts.items():
                merged = []
                i = 0
                while i < len(word_tuple):
                    if i + 1 < len(word_tuple) and (word_tuple[i], word_tuple[i + 1]) == best:
                        merged.append(word_tuple[i] + word_tuple[i + 1])
                        i += 2
                    else:
                        merged.append(word_tuple[i])
                        i += 1
                new_counts[tuple(merged)] += freq
            word_counts = new_counts

        # 建词表：所有最终单元
        self.vocab = set()
        for word_tuple in word_counts:
            self.vocab.update(word_tuple)
        return self

    def _apply_merges(self, word: str) -> List[str]:
        parts = _split_word(word)
        for pair in self.merges:
            merged = []
            i = 0
            while i < len(parts):
                if i + 1 < len(parts) and (parts[i], parts[i + 1]) == pair:
                    merged.append(parts[i] + parts[i + 1])
                    i += 2
                else:
                    merged.append(parts[i])
                    i += 1
            parts = merged
        return parts

    def encode(self, text: str) -> List[str]:
        """编码为子词序列 / Encode text into subword tokens."""
        tokens: List[str] = []
        for match in _WORD_RE.finditer(text):
            piece = match.group(0)
            if piece.isspace():
                tokens.append(piece)  # 空白独立保留
            else:
                tokens.extend(self._apply_merges(piece))
        return tokens

    def decode(self, tokens: Sequence[str]) -> str:
        """解码还原原文 / Decode tokens back to text."""
        text = "".join(tokens)
        return text.replace(_EOW, "")

    def token_count(self, text: str) -> int:
        """精确子词 token 数 / Exact subword token count."""
        return len(self.encode(text))

    def to_dict(self) -> dict:
        return {
            "num_merges": len(self.merges),
            "vocab_size": self.vocab_size,
            "merge_rules": [f"{a}+{b}" for a, b in self.merges[:20]],
        }
