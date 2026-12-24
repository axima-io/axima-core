"""流式可验证压缩 / Streaming verifiable compression.

批量压缩每轮全量重压，对话场景浪费。本模块增量处理：维护「已保留单元 +
增量缓冲」，每次 feed 只处理新增文本，并输出一个 hash 承诺凭证串成链，
任何历史篡改都会断链。纯标准库，不依赖其他 Axima 模块。

Batch compression re-compresses everything each turn. This module processes
increments: keeps retained units + a buffer, handles only new text per feed,
and emits a hash-commitment receipt chained so any history edit breaks it.
Standard library only.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Sequence

_WORD_RE = re.compile(r"[a-z0-9]+")
_STOPWORDS = {"the", "a", "an", "of", "and", "or", "to", "in", "的", "了", "是", "和"}


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _canonical(obj: Any) -> str:
    import json
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _units(text: str) -> set:
    words = [w for w in _WORD_RE.findall(text.lower()) if w not in _STOPWORDS]
    cjk = [ch for ch in text if "\u4e00" <= ch <= "\u9fff" and ch not in _STOPWORDS]
    return set(words + cjk)


def _score(text: str) -> float:
    units = _units(text)
    return float(len(units)) + len(text) * 0.01


@dataclass
class Receipt:
    """一条增量凭证 / One incremental receipt."""

    step: int
    added: int
    kept_total: int
    buffer_size: int
    state_hash: str
    previous: str
    chain_hash: str

    def to_dict(self) -> dict:
        """转为字典 / Convert to a dict."""
        return asdict(self)


@dataclass
class StreamState:
    """流式状态 / Streaming state."""

    retained: List[str] = field(default_factory=list)
    buffer: List[str] = field(default_factory=list)
    receipts: List[Receipt] = field(default_factory=list)

    @property
    def head(self) -> str:
        """链头 / Chain head."""
        return self.receipts[-1].chain_hash if self.receipts else ""

    @property
    def text(self) -> str:
        """当前压缩摘要 / Current compressed summary."""
        return "\n".join(self.retained)

    def to_dict(self) -> dict:
        """转为字典 / Convert to a dict."""
        return {
            "retained": list(self.retained),
            "buffer": list(self.buffer),
            "head": self.head,
            "receipts": [r.to_dict() for r in self.receipts],
        }


class StreamCompressor:
    """增量压缩器 / Incremental compressor.

    capacity: 保留单元数上限；buffer_limit: 增量缓冲上限（超出才触发压缩）。
    """

    def __init__(self, capacity: int = 8, buffer_limit: int = 4) -> None:
        if capacity < 1 or buffer_limit < 1:
            raise ValueError("capacity and buffer_limit must be >= 1")
        self.capacity = capacity
        self.buffer_limit = buffer_limit
        self.state = StreamState()

    def feed(self, text: str) -> Receipt:
        """喂入新文本，返回凭证 / Feed new text, return a receipt."""
        new_units = [line.strip() for line in text.splitlines() if line.strip()]
        for unit in new_units:
            self.state.buffer.append(unit)

        added = len(new_units)
        # 缓冲超限时：把 retained + buffer 一起按评分压缩，取前 capacity
        if len(self.state.buffer) >= self.buffer_limit:
            candidates = self.state.retained + self.state.buffer
            ranked = sorted(candidates, key=lambda u: (-_score(u), candidates.index(u)))
            self.state.retained = ranked[: self.capacity]
            self.state.buffer = []

        state_hash = _sha256(_canonical({
            "retained": self.state.retained,
            "buffer": self.state.buffer,
        }))
        receipt = Receipt(
            step=len(self.state.receipts) + 1,
            added=added,
            kept_total=len(self.state.retained),
            buffer_size=len(self.state.buffer),
            state_hash=state_hash,
            previous=self.state.head,
            chain_hash="",
        )
        receipt.chain_hash = _sha256(_canonical({
            "state": state_hash,
            "previous": receipt.previous,
        }))
        self.state.receipts.append(receipt)
        return receipt

    def verify(self) -> bool:
        """验证整条链 + 当前状态哈希 / Verify chain and current state hash."""
        if not self.state.receipts:
            return False
        previous = ""
        for receipt in self.state.receipts:
            if receipt.previous != previous:
                return False
            expected = _sha256(_canonical({
                "state": receipt.state_hash,
                "previous": receipt.previous,
            }))
            if receipt.chain_hash != expected:
                return False
            previous = receipt.chain_hash
        current = _sha256(_canonical({
            "retained": self.state.retained,
            "buffer": self.state.buffer,
        }))
        return current == self.state.receipts[-1].state_hash
