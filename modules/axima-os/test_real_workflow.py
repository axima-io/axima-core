"""真实工作流集成测试 / Real workflow integration test.

将「曾经做过嘅模块」嘅真实任务 DAG 放入调度器，验证佢真系可以处理
Agent 工作流（唔系只跑 toy 数据）。51 个任务：16 模块 × test/integ/commit
+ full_retest/umbrella/push。纯标准库。
"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from scheduler import AgentTaskScheduler, Task

# 本轮真实做过嘅模块（全部曾经做过、需要测试/集成/提交）
MODULES = [
    "compress", "standard", "benchmark", "proof", "redact", "compiler",
    "kb", "audit", "ds", "diff", "info", "bpe", "linalg", "opt", "db", "os",
]


def build_real_dag() -> list:
    tasks = []
    for module in MODULES:
        tasks += [
            Task(f"test_{module}", cost=3, priority=1),
            Task(f"integ_{module}", depends_on=[f"test_{module}"], cost=2, priority=2),
            Task(f"commit_{module}", depends_on=[f"integ_{module}"], cost=1, priority=1),
        ]
    commits = [f"commit_{m}" for m in MODULES]
    tasks += [
        Task("full_retest", depends_on=commits, cost=20, priority=2),
        Task("umbrella", depends_on=["full_retest"], cost=3, priority=1),
        Task("push", depends_on=["umbrella"], cost=8, priority=3),
    ]
    return tasks


def test_real_dag_size() -> None:
    tasks = build_real_dag()
    assert len(tasks) == 51  # 16*3 + 3
    print(f"    [INFO] real DAG: {len(tasks)} tasks from {len(MODULES)} modules")


def test_all_strategies_schedule_real_dag() -> None:
    tasks = build_real_dag()
    for strategy in ("fcfs", "sjf", "priority"):
        sch = AgentTaskScheduler(strategy)
        plan = sch.schedule(tasks)
        assert len(plan.order) == len(tasks)
        assert sch.verify(tasks, plan), f"{strategy} 违反依赖约束"
    print("    [INFO] 3 strategies all respect real DAG dependencies")


def test_dependency_chain_ordering() -> None:
    """真实链：test→integ→commit 顺序必须正确。"""
    tasks = build_real_dag()
    plan = AgentTaskScheduler("sjf").schedule(tasks)
    for module in MODULES:
        t = plan.order.index(f"test_{module}")
        i = plan.order.index(f"integ_{module}")
        c = plan.order.index(f"commit_{module}")
        assert t < i < c, f"{module} 依赖链顺序错"
    print("    [INFO] all 16 modules test<integ<commit")


def test_final_tasks_last() -> None:
    """full_retest/umbrella/push 必须在所有 commit 之后。"""
    tasks = build_real_dag()
    plan = AgentTaskScheduler("priority").schedule(tasks)
    last_commit = max(plan.order.index(f"commit_{m}") for m in MODULES)
    assert plan.order.index("full_retest") > last_commit
    assert plan.order.index("umbrella") > plan.order.index("full_retest")
    assert plan.order.index("push") > plan.order.index("umbrella")


def main() -> int:
    tests = [
        test_real_dag_size,
        test_all_strategies_schedule_real_dag,
        test_dependency_chain_ordering,
        test_final_tasks_last,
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
        print(f"[FAIL] axima-os real-workflow: {failures} failed")
        return 1
    print("[PASS] axima-os real-workflow all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
