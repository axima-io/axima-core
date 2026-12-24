"""统一测试入口 / Unified test entry point.

运行全部测试，全部通过则打印 ``[PASS] axima-audit all tests passed``。

审计事件为真实 Agent 行为场景。纯标准库。
"""

from __future__ import annotations

import sys
import traceback

HERE = __import__("os").path.dirname(__import__("os").path.abspath(__file__))
sys.path.insert(0, HERE)

from audit import AuditLog, Event


def _real_log() -> AuditLog:
    """真实 Agent 行为日志 / Real agent action log."""
    log = AuditLog()
    log.append("agent", "read_file", "axima-compress/compress.py", "2026-12-22T10:00:00Z", "ok")
    log.append("agent", "redact", "sk-... -> [REDACTED]", "2026-12-22T10:00:01Z", "ok")
    log.append("agent", "call_llm", "provider=wire model=light", "2026-12-22T10:00:02Z", "ok")
    log.append("guard", "check", "path sandbox", "2026-12-22T10:00:03Z", "allowed")
    log.append("agent", "write_file", "report.md", "2026-12-22T10:00:04Z", "ok")
    return log


def test_real_log_append_and_verify() -> None:
    log = _real_log()
    assert len(log.events) == 5
    assert log.verify()
    assert all(isinstance(e, Event) for e in log.events)
    print(f"    [INFO] 5 events -> head {log.head[:12]}")


def test_append_only_chain() -> None:
    log = _real_log()
    for i in range(1, len(log.events)):
        assert log.events[i].previous == log.events[i - 1].event_hash
    assert [e.seq for e in log.events] == [1, 2, 3, 4, 5]


def test_query() -> None:
    log = _real_log()
    agent_events = log.query(actor="agent")
    assert len(agent_events) == 4
    assert all(e.actor == "agent" for e in agent_events)
    assert len(log.query(action="redact")) == 1


def test_snapshot_verified() -> None:
    log = _real_log()
    snapshot = log.snapshot()
    assert snapshot["verified"] is True
    assert snapshot["count"] == 5
    assert snapshot["head"] == log.head


def test_reverse_tamper_detail() -> None:
    """反向验证：篡改事件内容断链 / Tampering detail breaks chain."""
    log = _real_log()
    log.events[2].detail = "篡改内容"
    assert not log.verify()


def test_reverse_delete_event() -> None:
    """反向验证：删除历史事件断链 / Deleting an event breaks chain."""
    log = _real_log()
    removed = log.events.pop(1)
    assert removed.seq == 2
    assert not log.verify()  # 后续事件 previous 仍指向被删事件


def test_reverse_tamper_result() -> None:
    """反向验证：篡改结果断链 / Tampering result breaks chain."""
    log = _real_log()
    log.events[3].result = "denied"
    assert not log.verify()


def test_empty_log_fails() -> None:
    assert AuditLog().verify() is False


def test_deterministic() -> None:
    assert _real_log().snapshot() == _real_log().snapshot()


def main() -> int:
    tests = [
        test_real_log_append_and_verify,
        test_append_only_chain,
        test_query,
        test_snapshot_verified,
        test_reverse_tamper_detail,
        test_reverse_delete_event,
        test_reverse_tamper_result,
        test_empty_log_fails,
        test_deterministic,
    ]
    failures = 0
    for fn in tests:
        try:
            fn()
            print(f"[PASS] {fn.__name__}")
        except Exception:
            failures += 1
            print(f"[FAIL] {fn.__name__}")
            traceback.print_exc()
    if failures:
        print(f"[FAIL] axima-audit: {failures} failed")
        return 1
    print("[PASS] axima-audit all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
