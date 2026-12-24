"""统一测试入口 / Unified test entry point.

运行 Agent 任务调度策略层全部测试，全部通过则打印
``[PASS] axima-os scheduler all tests passed``。

依赖约束 + 策略差异 + 反向验证，纯标准库。
"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from scheduler import AgentTaskScheduler, ContextBudgetAllocator, Task

# read 后 a/b/c 都就绪，三策略选不同
TASKS = [
    Task("read"),
    Task("a", depends_on=["read"], cost=9, priority=5),
    Task("b", depends_on=["read"], cost=5, priority=1),
    Task("c", depends_on=["read"], cost=1, priority=3),
    Task("final", depends_on=["a", "b", "c"]),
]


def test_three_strategies_differ() -> None:
    orders = {}
    for s in ("fcfs", "sjf", "priority"):
        sch = AgentTaskScheduler(s)
        plan = sch.schedule(TASKS)
        orders[s] = plan.order
        assert sch.verify(TASKS, plan)
    assert orders["fcfs"][1] == "a"      # 按 id
    assert orders["sjf"][1] == "c"       # 按 cost 最小
    assert orders["priority"][1] == "b"  # 按 priority 最小
    print(f"    [INFO] fcfs={orders['fcfs'][1]} sjf={orders['sjf'][1]} prio={orders['priority'][1]}")


def test_dependency_constraint() -> None:
    """依赖约束：final 必须在 a/b/c 之后。"""
    plan = AgentTaskScheduler("sjf").schedule(TASKS)
    assert plan.order.index("final") > max(plan.order.index(x) for x in ("a", "b", "c"))


def test_ready_snapshots() -> None:
    plan = AgentTaskScheduler("sjf").schedule(TASKS)
    assert set(plan.ready_snapshots[0]) == {"read"}
    assert set(plan.ready_snapshots[1]) == {"a", "b", "c"}


def test_from_dict() -> None:
    tasks = [Task.from_dict({"id": "x", "depends_on": ["y"], "cost": 3, "priority": 2})]
    assert tasks[0].cost == 3 and tasks[0].depends_on == ["y"]


def test_reverse_cycle_detected() -> None:
    """反向验证：环依赖应检测到死锁 / Cycle must raise."""
    cyclic = [Task("x", depends_on=["y"]), Task("y", depends_on=["x"])]
    try:
        AgentTaskScheduler("sjf").schedule(cyclic)
        raise AssertionError("expected deadlock error")
    except ValueError as e:
        assert "deadlock" in str(e)


def test_reverse_missing_dependency() -> None:
    """反向验证：依赖不存在的步骤应死锁 / Missing dependency must raise."""
    bad = [Task("x", depends_on=["ghost"])]
    try:
        AgentTaskScheduler("sjf").schedule(bad)
        raise AssertionError("expected deadlock error")
    except ValueError:
        pass


def test_verify_rejects_wrong_order() -> None:
    """反向验证：违反依赖的顺序验不过 / Dependency-violating order fails verify."""
    sch = AgentTaskScheduler("sjf")
    plan = sch.schedule(TASKS)
    plan.order = ["final"] + [x for x in plan.order if x != "final"]  # final 提前
    assert not sch.verify(TASKS, plan)


def test_invalid_strategy() -> None:
    try:
        AgentTaskScheduler("random")
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_context_budget() -> None:
    b = ContextBudgetAllocator(1000)
    assert b.allocate("memory", 200)
    assert b.allocate("retrieval", 400)
    assert b.allocate("tools", 300)
    assert b.used == 900 and b.free == 100 and b.verify()
    assert b.budget_for("retrieval") == 400
    print(f"    [INFO] budget used={b.used} free={b.free} valid=True")


def test_context_budget_rejects_overrun() -> None:
    b = ContextBudgetAllocator(100)
    assert b.allocate("memory", 80)
    assert not b.allocate("tools", 50)  # 超额，拒绝
    assert b.verify()  # 拒绝后状态仍有效


def test_context_budget_invalid() -> None:
    try:
        ContextBudgetAllocator(0)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def main() -> int:
    tests = [
        test_three_strategies_differ,
        test_dependency_constraint,
        test_ready_snapshots,
        test_from_dict,
        test_reverse_cycle_detected,
        test_reverse_missing_dependency,
        test_verify_rejects_wrong_order,
        test_invalid_strategy,
        test_context_budget,
        test_context_budget_rejects_overrun,
        test_context_budget_invalid,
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
        print(f"[FAIL] axima-os scheduler: {failures} failed")
        return 1
    print("[PASS] axima-os scheduler all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
