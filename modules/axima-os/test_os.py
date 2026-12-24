"""统一测试入口 / Unified test entry point.

运行全部测试，全部通过则打印 ``[PASS] axima-os all tests passed``。

调度对照 textbook 例子、内存分配不变量，纯标准库。
"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from os_core import (
    MemoryAllocator, Process, fcfs, priority_scheduling, round_robin, sjf,
)

# textbook 例子：到达时间错开，各算法顺序应不同
PROCS = [
    Process("P1", 0, 5, 2),
    Process("P2", 2, 3, 1),   # 晚到但短
    Process("P3", 4, 2, 3),   # 更晚更短
]


def test_fcfs_order() -> None:
    r = fcfs(PROCS)
    assert r.order == ["P1", "P2", "P3"]
    print(f"    [INFO] FCFS order={r.order} avg_wait={r.avg_waiting:.2f}")


def test_sjf_differs_from_fcfs() -> None:
    # P1 在 t=0 到达，SJF 先跑 P1（唯一可用），t=5 时 P2/P3 都到，选 P3（更短）
    r = sjf(PROCS)
    assert r.order == ["P1", "P3", "P2"]
    print(f"    [INFO] SJF order={r.order} avg_wait={r.avg_waiting:.2f}")


def test_priority_order() -> None:
    # P2 priority 1 最高，但 t=0 只有 P1；t=5 后 P2(1) 优先于 P3(3)
    r = priority_scheduling(PROCS)
    assert r.order == ["P1", "P2", "P3"]
    print(f"    [INFO] PRIO order={r.order}")


def test_round_robin_all_complete() -> None:
    r = round_robin(PROCS, quantum=2)
    assert set(r.order) == {"P1", "P2", "P3"}
    assert all(w >= 0 for w in r.waiting.values())
    print(f"    [INFO] RR avg_wait={r.avg_waiting:.2f}")


def test_round_robin_invalid_quantum() -> None:
    try:
        round_robin(PROCS, 0)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_waiting_nonnegative() -> None:
    for fn in (fcfs, sjf, priority_scheduling):
        r = fn(PROCS)
        assert all(w >= 0 for w in r.waiting.values())
        assert all(t >= p for t, p in zip(r.turnaround.values(), [0, 0, 0]))


def test_memory_invariants_all_strategies() -> None:
    for strategy in ("first", "best", "worst"):
        m = MemoryAllocator(100, strategy)
        assert m.check_invariants()
        m.allocate(20, "a")
        m.allocate(30, "b")
        m.allocate(15, "c")
        assert m.check_invariants(), f"{strategy} 分配后不变量失败"
        assert m.fragmentation() == 1
        m.free("b")
        assert m.check_invariants(), f"{strategy} 释放后不变量失败"
        assert m.fragmentation() == 2  # 两个空闲块
    print("    [INFO] 3 strategies invariants OK")


def test_memory_no_overlap() -> None:
    m = MemoryAllocator(50)
    a = m.allocate(10, "a")
    b = m.allocate(10, "b")
    assert a == 0 and b == 10
    assert m.check_invariants()


def test_memory_allocation_failure() -> None:
    m = MemoryAllocator(10)
    assert m.allocate(20, "big") is None  # 装不下
    assert m.check_invariants()


def test_memory_coalesce() -> None:
    m = MemoryAllocator(100)
    m.allocate(30, "a")
    m.allocate(30, "b")
    m.allocate(40, "c")
    m.free("a")
    m.free("b")
    assert m.fragmentation() == 1  # a+b 合并成一个 60 的空闲块
    assert m.check_invariants()


def test_invalid_config() -> None:
    try:
        MemoryAllocator(0)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass
    try:
        MemoryAllocator(100, "unknown")
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def main() -> int:
    tests = [
        test_fcfs_order,
        test_sjf_differs_from_fcfs,
        test_priority_order,
        test_round_robin_all_complete,
        test_round_robin_invalid_quantum,
        test_waiting_nonnegative,
        test_memory_invariants_all_strategies,
        test_memory_no_overlap,
        test_memory_allocation_failure,
        test_memory_coalesce,
        test_invalid_config,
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
        print(f"[FAIL] axima-os: {failures} failed")
        return 1
    print("[PASS] axima-os all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
