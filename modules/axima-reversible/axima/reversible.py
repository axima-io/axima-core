"""可逆无损压缩 / Reversible lossless compression.

用字典编码（高频 token → 短 id）+ 差分编码（相邻 id 的差）压缩文本，
保证 100% 还原——decode(encode(text)) == text 逐字相等。和「抽取式压缩」
不同，这里零信息损失，是最强形式的「可验证」。

Dictionary coding (frequent tokens → short ids) + delta coding of ids, with
100% lossless round-trip: decode(encode(text)) == text exactly. Unlike
extractive compression, nothing is lost — the strongest form of verifiable.

Standard library only.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, List, Sequence

# 保留所有字符：词、标点、空白 / Keep every char: words, punctuation, whitespace
_TOKEN_RE = re.compile(r"\w+|[^\w\s]|\s+", re.UNICODE)


@dataclass
class Packed:
    """压缩结果 / Compressed result."""

    dictionary: List[str] = field(default_factory=list)  # id -> token
    deltas: List[int] = field(default_factory=list)       # 差分编码后的 id 序列
    original_chars: int = 0
    original_tokens: int = 0

    @property
    def encoded_size(self) -> int:
        """编码后整数个数 / Number of encoded integers."""
        return len(self.dictionary) + len(self.deltas)

    @property
    def encoded_bytes(self) -> int:
        """编码后字节数（varint）/ Encoded bytes using variable-length integers."""
        dict_bytes = sum(len(token.encode("utf-8")) for token in self.dictionary)
        return dict_bytes + sum(_varint_size(d) for d in self.deltas)

    @property
    def ratio(self) -> float:
        """压缩率（<1 表示字节变小）/ Byte compression ratio (<1 means smaller)."""
        return self.encoded_bytes / self.original_chars if self.original_chars else 0.0

    def to_dict(self) -> dict:
        """转为字典 / Convert to a dict."""
        return {
            "dictionary_size": len(self.dictionary),
            "deltas": list(self.deltas),
            "original_chars": self.original_chars,
            "original_tokens": self.original_tokens,
            "encoded_size": self.encoded_size,
            "encoded_bytes": self.encoded_bytes,
            "ratio": self.ratio,
        }


def _varint_size(value: int) -> int:
    """varint 编码字节数：小整数用 1 字节 / Varint byte size (small ints = 1 byte)."""
    # ZigZag 映射有符号→无符号，再用 7-bit 分组
    unsigned = (value << 1) ^ (value >> 63) if value >= 0 else ((-value - 1) << 1) | 1
    size = 1
    while unsigned >= 128:
        unsigned >>= 7
        size += 1
    return size


def tokenize(text: str) -> List[str]:
    """切分并保留全部字符 / Tokenize preserving every character."""
    return _TOKEN_RE.findall(text)


def encode(text: str) -> Packed:
    """无损编码 / Lossless encode.

    步骤：tokenize → 按词频排字典（高频=小 id）→ id 序列 → 差分编码。
    """
    tokens = tokenize(text)
    if not tokens:
        return Packed([], [], len(text), 0)

    counts = Counter(tokens)
    # 高频优先，同频按首次出现顺序（确定性）/ Frequent first, stable ties
    first_seen = {}
    for idx, token in enumerate(tokens):
        if token not in first_seen:
            first_seen[token] = idx
    ordered = sorted(counts, key=lambda t: (-counts[t], first_seen[t]))
    token_to_id = {token: idx for idx, token in enumerate(ordered)}

    ids = [token_to_id[t] for t in tokens]
    # 差分编码：存相邻 id 的差，首个存原值
    deltas: List[int] = []
    prev = 0
    for value in ids:
        deltas.append(value - prev)
        prev = value

    packed = Packed(ordered, deltas, len(text), len(tokens))
    return packed


def decode(packed: Packed) -> str:
    """无损解码 / Lossless decode."""
    if not packed.deltas:
        return ""
    ids: List[int] = []
    current = 0
    for delta in packed.deltas:
        current += delta
        ids.append(current)
    return "".join(packed.dictionary[value] for value in ids)


def verify_roundtrip(text: str) -> bool:
    """逐字验证无损 / Verify lossless round-trip character by character."""
    return decode(encode(text)) == text


def compression_ratio(text: str) -> float:
    """压缩率 / Compression ratio."""
    return encode(text).ratio
