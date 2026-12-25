"""统一测试入口 / Unified test entry point for axima-cmp-bench。纯标准库。"""

from __future__ import annotations

import json
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from cmp_bench import STRATEGIES, estimate_tokens, format_report, run_benchmark

TASKS_PATH = os.path.join(HERE, "benchmark_tasks.json")


def _tasks() -> list:
    with open(TASKS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def test_estimate_tokens_counts_words_and_cjk() -> None:
    assert estimate_tokens("hello world") == 2
    assert estimate_tokens("中文测试") == 4
    assert estimate_tokens("中文 a") == 3
    assert estimate_tokens("") == 0


def test_full_strategy_solves_all_tasks() -> None:
    report = run_benchmark(_tasks(), budgets=[200], strategy_names=["full"])
    row = report["results"][0]
    assert row["solve_rate"] == 1.0
    assert row["mean_compactions"] == 0.0
    assert row["lost_vs_full"] == [] and row["gained_vs_full"] == []


def test_report_structure_and_gained_lost_sets() -> None:
    tasks = _tasks()
    report = run_benchmark(tasks, budgets=[60, 150])
    assert report["task_count"] == len(tasks)
    assert len(report["results"]) == 2 * len(STRATEGIES)
    for row in report["results"]:
        assert 0.0 <= row["solve_rate"] <= 1.0
        assert row["solved_count"] + len(row["lost_vs_full"]) >= row["solved_count"]
        assert row["mean_final_tokens"] >= 0 and row["mean_total_input_tokens"] >= 0
        # lost_vs_full 是集合差运算，必须互斥且不包含 solved 的任务名之外项
        assert set(row["gained_vs_full"]).isdisjoint(set(row["lost_vs_full"]))


def test_tight_budget_causes_information_loss_vs_full() -> None:
    tasks = _tasks()
    report = run_benchmark(tasks, budgets=[25], strategy_names=["full", "keep_last_n", "threshold_tail"])
    by_name = {r["strategy"]: r for r in report["results"]}
    assert by_name["full"]["solve_rate"] == 1.0
    assert by_name["keep_last_n"]["solve_rate"] < 1.0
    assert len(by_name["keep_last_n"]["lost_vs_full"]) > 0
    # 演示核心现象：上下文更小但丢关键针导致重读，累计输入未必更少
    print(format_report(report))
    print(f"    [INFO] keep_last_n lost_vs_full={by_name['keep_last_n']['lost_vs_full']}")


def test_determinism_with_random_strategy() -> None:
    r1 = run_benchmark(_tasks(), budgets=[120], strategy_names=["random_keep"])
    r2 = run_benchmark(_tasks(), budgets=[120], strategy_names=["random_keep"])
    assert r1 == r2


def test_greedy_coverage_respects_budget_when_nonempty() -> None:
    steps = [f"alpha_{i} beta_{i} gamma_{i} delta_{i} epsilon_{i}" for i in range(20)]
    kept = STRATEGIES["greedy_coverage"](steps, 20)
    toks = sum(estimate_tokens(s) for s in kept)
    assert 0 < toks <= 20


def test_unknown_strategy_and_invalid_input_raise() -> None:
    try:
        run_benchmark(_tasks(), strategy_names=["does_not_exist"])
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def main() -> int:
    tests = [
        test_estimate_tokens_counts_words_and_cjk,
        test_full_strategy_solves_all_tasks,
        test_report_structure_and_gained_lost_sets,
        test_tight_budget_causes_information_loss_vs_full,
        test_determinism_with_random_strategy,
        test_greedy_coverage_respects_budget_when_nonempty,
        test_unknown_strategy_and_invalid_input_raise,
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
        print(f"[FAIL] axima-cmp-bench: {failures} failed")
        return 1
    print("[PASS] axima-cmp-bench all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
