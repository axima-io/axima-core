"""axima-cron 算法测试 / Algorithm tests."""
from __future__ import annotations
import os, sys, traceback
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cron import CronExpr, Timestamp, cr_match, cr_next, utc_offset


def test_timestamp_verify():
    ts = Timestamp.now({"event": "deploy"})
    assert ts.verify({"event": "deploy"})
    assert not ts.verify({"event": "other"})


def test_utc_offset():
    tz = utc_offset(8)
    dt = datetime(2026, 1, 1, 8, 0, tzinfo=tz)
    assert dt.astimezone(timezone.utc).hour == 0


def test_cron_every_minute():
    c = CronExpr("* * * * *")
    assert c.match(datetime(2026, 1, 1, 12, 30, tzinfo=timezone.utc))


def test_cron_specific():
    c = CronExpr("0 9 * * 1")  # 每周一 09:00
    dt = datetime(2026, 1, 5, 9, 0, tzinfo=timezone.utc)  # 2026-01-05 是周一
    assert c.match(dt)
    assert not c.match(datetime(2026, 1, 5, 10, 0, tzinfo=timezone.utc))


def test_cron_step_and_list():
    c = CronExpr("*/15 0,12 * * *")
    assert c.match(datetime(2026, 1, 1, 12, 45, tzinfo=timezone.utc))
    assert not c.match(datetime(2026, 1, 1, 12, 10, tzinfo=timezone.utc))


def test_cr_next():
    nxt = cr_next("0 9 * * *", "2026-01-01T10:00:00+00:00")
    assert nxt.startswith("2026-01-02T09:00:00")


def test_cr_match_helper():
    assert cr_match("* * * * *", "2026-01-01T00:00:00+00:00")


def main():
    tests = [test_timestamp_verify, test_utc_offset, test_cron_every_minute,
             test_cron_specific, test_cron_step_and_list, test_cr_next, test_cr_match_helper]
    fails = 0
    for fn in tests:
        try:
            fn(); print(f"[PASS] {fn.__name__}")
        except Exception:
            fails += 1; print(f"[FAIL] {fn.__name__}"); traceback.print_exc()
    if fails:
        print(f"[FAIL] axima-cron: {fails} failed"); return 1
    print("[PASS] axima-cron all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
