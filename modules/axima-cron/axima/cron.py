"""时间/时序工具与时间调度 / Time utilities & scheduling.

Cron 表达式解析与下次触发计算、可验证时间戳（哈希绑定）、UTC 偏移、
日程匹配。纯标准库，无第三方依赖。
Cron parsing & next-run, verifiable timestamps, UTC offsets, schedule matching.
Standard library only.

标准库实现，零重依赖 / Standard library only, no heavy deps.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class Timestamp:
    """可验证时间戳：UTC 时刻 + 载荷哈希承诺。"""

    epoch: int
    payload_hash: str = ""

    @classmethod
    def now(cls, payload: Any = None) -> "Timestamp":
        epoch = int(datetime.now(timezone.utc).timestamp())
        return cls(epoch, _hash(payload) if payload is not None else "")

    def verify(self, payload: Any) -> bool:
        return self.payload_hash == _hash(payload)

    def to_dict(self) -> Dict[str, Any]:
        return {"epoch": self.epoch, "payload_hash": self.payload_hash}


def _hash(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def utc_offset(hours: int) -> timezone:
    """构造 UTC 偏移时区 / Build a fixed UTC offset timezone."""
    return timezone(timedelta(hours=hours))


class CronExpr:
    """简化 5 字段 cron：min hour dom month dow，支持 * / , - / n。

    字段顺序：minute(0-59) hour(0-23) dom(1-31) month(1-12) dow(0-6, 0=Mon).
    """

    def __init__(self, expr: str) -> None:
        parts = expr.split()
        if len(parts) != 5:
            raise ValueError("cron needs 5 fields: min hour dom month dow")
        bounds = [(0, 59), (0, 23), (1, 31), (1, 12), (0, 6)]
        self.fields = [self._parse(p, lo, hi) for p, (lo, hi) in zip(parts, bounds)]

    @staticmethod
    def _parse(field: str, lo: int, hi: int) -> set:
        result: set = set()
        for chunk in field.split(","):
            if "/" in chunk:
                base, step_s = chunk.split("/", 1)
                step = int(step_s)
                if step < 1:
                    raise ValueError("step must be >= 1")
                start = lo if base == "*" else int(base.split("-", 1)[0])
                end = hi if base == "*" else (int(base.split("-", 1)[1]) if "-" in base else hi)
            elif "-" in chunk:
                start, end = (int(x) for x in chunk.split("-", 1))
                step = 1
            elif chunk == "*":
                start, end, step = lo, hi, 1
            else:
                start = end = int(chunk)
                step = 1
            for v in range(start, end + 1, step):
                if lo <= v <= hi:
                    result.add(v)
        return result

    def match(self, dt: datetime) -> bool:
        """判断某时刻是否命中 / Whether dt matches the cron."""
        dow = (dt.weekday() + 1) % 7  # 0=Mon -> 0
        values = [dt.minute, dt.hour, dt.day, dt.month, dow]
        return all(v in f for v, f in zip(values, self.fields))

    def next_after(self, dt: datetime, limit_minutes: int = 527040) -> Optional[datetime]:
        """返回 dt 之后的下一次触发时间（分钟步进，上限约 1 年）。

        Next trigger after dt (minute-step search, ~1 year horizon).
        """
        cur = dt.replace(second=0, microsecond=0) + timedelta(minutes=1)
        for _ in range(limit_minutes):
            if self.match(cur):
                return cur
            cur += timedelta(minutes=1)
        return None


def cr_next(expr: str, after: str) -> Optional[str]:
    """cron 表达式 + ISO 时刻 -> 下次触发 ISO 字符串。"""
    dt = datetime.fromisoformat(after)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    nxt = CronExpr(expr).next_after(dt)
    return nxt.isoformat() if nxt else None


def cr_match(expr: str, at: str) -> bool:
    """cron 表达式 + ISO 时刻 -> 是否命中。"""
    dt = datetime.fromisoformat(at)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return CronExpr(expr).match(dt)
