"""可验证审计链 / Verifiable audit log for Agent actions.

append-only 事件日志：每条事件（who/when/what/result）带 hash 链，
任何篡改或删除都会被检出。与 axima-proof（压缩凭证）不同——本模块专注
Agent 行为审计（安全治理 AUDIT 方向）。纯标准库。

Append-only event log with hash chaining: each event (who/when/what/result)
is linked so any edit or deletion is detected. Distinct from axima-proof
(which certifies compression metrics) — this is Agent action auditing.
Standard library only.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _canonical(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


@dataclass
class Event:
    """一条审计事件 / An audit event."""

    seq: int
    actor: str
    action: str
    detail: str
    timestamp: str
    result: str = "ok"
    previous: str = ""
    event_hash: str = ""

    def to_dict(self) -> dict:
        """转为字典 / Convert to a dict."""
        return asdict(self)


def _event_hash(event: Event) -> str:
    """事件哈希：绑定内容与前序 / Hash binding content and predecessor."""
    return _sha256(_canonical({
        "seq": event.seq,
        "actor": event.actor,
        "action": event.action,
        "detail": event.detail,
        "timestamp": event.timestamp,
        "result": event.result,
        "previous": event.previous,
    }))


class AuditLog:
    """append-only 审计链 / Append-only audit chain."""

    def __init__(self) -> None:
        self.events: List[Event] = []

    @property
    def head(self) -> str:
        """链头 / Chain head."""
        return self.events[-1].event_hash if self.events else ""

    def append(
        self,
        actor: str,
        action: str,
        detail: str,
        timestamp: str,
        result: str = "ok",
    ) -> Event:
        """追加事件（不可修改历史）/ Append an event (history immutable)."""
        event = Event(
            seq=len(self.events) + 1,
            actor=actor,
            action=action,
            detail=detail,
            timestamp=timestamp,
            result=result,
            previous=self.head,
        )
        event.event_hash = _event_hash(event)
        self.events.append(event)
        return event

    def verify(self) -> bool:
        """验证整链完整 / Verify chain integrity."""
        if not self.events:
            return False
        previous = ""
        for event in self.events:
            if event.previous != previous:
                return False
            if event.event_hash != _event_hash(event):
                return False
            previous = event.event_hash
        return True

    def query(self, actor: Optional[str] = None, action: Optional[str] = None) -> List[Event]:
        """按 actor/action 查询 / Query by actor/action."""
        result = self.events
        if actor is not None:
            result = [e for e in result if e.actor == actor]
        if action is not None:
            result = [e for e in result if e.action == action]
        return result

    def snapshot(self) -> dict:
        """导出可验证快照 / Export a verifiable snapshot."""
        return {
            "head": self.head,
            "count": len(self.events),
            "events": [e.to_dict() for e in self.events],
            "verified": self.verify(),
        }

    def to_dict(self) -> dict:
        """序列化 / Serialize."""
        return self.snapshot()
