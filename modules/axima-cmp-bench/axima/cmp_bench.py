"""多策略上下文压缩执行基准 / Multi-strategy context compaction benchmark.

参照 Beyond Token Savings（arXiv:2609.32961）：
压缩策略拆成「删什么、何时删、删多少」，不仅看 token 数，还看任务成功率、
累计输入 token、工具重读次数、压缩触发次数与「不同策略解出的任务集合差异」。
纯标准库、固定种子、确定性可复现；不调用 LLM，不伪造模型延迟。
"""

from __future__ import annotations

import json
import math
import random
import re
import time
from typing import Callable, Dict, List, Optional, Sequence

_WORD_RE = re.compile(r"[A-Za-z0-9_]+|[\u4e00-\u9fff]")


def estimate_tokens(text: str) -> int:
    """确定性近似 token 估算：每个英文词/数字或每个汉字计 1（非真实模型 tokenizer）。"""
    return len(_WORD_RE.findall(text or ""))


def _ctx_tokens(ctx: Sequence[str]) -> int:
    return sum(estimate_tokens(s) for s in ctx)


def _coverage_select(ctx: Sequence[str], budget_tokens: int) -> List[str]:
    """贪心最大覆盖：优先保留带来新词集合最多的步骤，受预算限制。"""
    if not ctx:
        return []
    if budget_tokens <= 0:
        return []
    words_list = [set(_WORD_RE.findall(step)) for step in ctx]
    costs = [estimate_tokens(step) for step in ctx]
    selected_set = set()
    covered: set = set()
    used = 0
    remaining = list(range(len(ctx)))
    while remaining:
        best_idx = None
        best_ratio = -1.0
        for i in remaining:
            cost = costs[i]
            if cost == 0 or used + cost > budget_tokens:
                continue
            gain = len(words_list[i] - covered)
            ratio = gain / cost
            if ratio > best_ratio:
                best_ratio = ratio
                best_idx = i
        if best_idx is None:
            break
        selected_set.add(best_idx)
        used += costs[best_idx]
        covered |= words_list[best_idx]
        remaining.remove(best_idx)
    return [ctx[i] for i in sorted(selected_set)]


def _keep_last_n(ctx: Sequence[str], budget_tokens: int) -> List[str]:
    kept: List[str] = []
    used = 0
    for step in reversed(ctx):
        c = estimate_tokens(step)
        if kept and used + c > budget_tokens:
            break
        kept.append(step)
        used += c
    return list(reversed(kept))


def _threshold_tail(ctx: Sequence[str], budget_tokens: int) -> List[str]:
    """仅超阈值时激进截断到约一半预算（复刻生产 harness 触发压缩的行为）。"""
    total = _ctx_tokens(ctx)
    if total <= budget_tokens:
        return list(ctx)
    return _keep_last_n(ctx, max(budget_tokens // 2, 1))


def _random_keep(ctx: Sequence[str], budget_tokens: int) -> List[str]:
    rng = random.Random(42)
    order = list(range(len(ctx)))
    rng.shuffle(order)
    picked = []
    used = 0
    for idx in order:
        c = estimate_tokens(ctx[idx])
        if used + c > budget_tokens and picked:
            continue
        picked.append(idx)
        used += c
    return [ctx[i] for i in sorted(picked)]


STRATEGIES: Dict[str, Callable[[List[str], int], List[str]]] = {
    "full": lambda ctx, budget: list(ctx),
    "keep_last_n": _keep_last_n,
    "threshold_tail": _threshold_tail,
    "greedy_coverage": _coverage_select,
    "random_keep": _random_keep,
}


def _run_one_task(task: Dict, strategy: Callable[[List[str], int], List[str]], budget: int) -> Dict:
    steps: List[str] = list(task.get("steps", []))
    needles: List[str] = list(task.get("needles", []))
    ctx: List[str] = []
    compactions = 0
    total_input_tokens = 0
    for step in steps:
        ctx = ctx + [step]
        after = strategy(ctx, budget)
        if len(after) < len(ctx):
            compactions += 1
        ctx = after
        total_input_tokens += _ctx_tokens(ctx)
    final_text = "\n".join(ctx)
    missing = [n for n in needles if n not in final_text]
    solved = not missing
    # 若任务失败，模拟一次「重新读取原始步骤」的补救成本（不假设补救一定成功）
    recheck_calls = 0
    recheck_tokens = 0
    if missing:
        for step in steps:
            if any(n in step for n in missing):
                recheck_calls += 1
                recheck_tokens += estimate_tokens(step)
    return {
        "solved": solved,
        "final_tokens": _ctx_tokens(ctx),
        "total_input_tokens": total_input_tokens + recheck_tokens,
        "compactions": compactions,
        "recheck_calls": recheck_calls,
        "missing_needles": len(missing),
    }


def run_benchmark(
    tasks: Sequence[Dict],
    budgets: Sequence[int] = (200, 500),
    strategy_names: Optional[Sequence[str]] = None,
) -> Dict:
    """运行多策略 × 多预算基准，返回真实模拟结果与相对 full 策略的任务得失集合。"""
    names = list(strategy_names) if strategy_names else list(STRATEGIES.keys())
    for name in names:
        if name not in STRATEGIES:
            raise ValueError(f"unknown strategy: {name}")
    tasks = list(tasks)
    baseline_solved = {
        (budget, t.get("name", f"task-{i}"))
        for budget in budgets
        for i, t in enumerate(tasks)
        if _run_one_task(t, STRATEGIES["full"], budget)["solved"]
    }

    rows: List[Dict] = []
    for budget in budgets:
        for name in names:
            strategy = STRATEGIES[name]
            per_task = []
            solved_names = set()
            total_final = 0
            total_input = 0
            total_comp = 0
            total_recheck = 0
            for i, t in enumerate(tasks):
                label = t.get("name", f"task-{i}")
                r = _run_one_task(t, strategy, int(budget))
                per_task.append(r)
                if r["solved"]:
                    solved_names.add((budget, label))
                total_final += r["final_tokens"]
                total_input += r["total_input_tokens"]
                total_comp += r["compactions"]
                total_recheck += r["recheck_calls"]
            n_tasks = max(len(tasks), 1)
            base_keys = {(budget, k[1]) for k in baseline_solved if k[0] == budget}
            gained = sorted(k[1] for k in solved_names - base_keys)
            lost = sorted(k[1] for k in base_keys - solved_names)
            rows.append({
                "budget": int(budget),
                "strategy": name,
                "solve_rate": round(len(solved_names) / n_tasks, 4),
                "solved_count": len(solved_names),
                "task_count": len(tasks),
                "mean_final_tokens": round(total_final / n_tasks, 2),
                "mean_total_input_tokens": round(total_input / n_tasks, 2),
                "mean_compactions": round(total_comp / n_tasks, 2),
                "mean_recheck_calls": round(total_recheck / n_tasks, 2),
                "gained_vs_full": gained,
                "lost_vs_full": lost,
            })
    return {
        "task_count": len(tasks),
        "budgets": [int(b) for b in budgets],
        "strategies": names,
        "results": rows,
        "note": "tokens 为 estimate_tokens 代理估算（英文词/汉字计 1）；不含 LLM 调用延迟。",
    }


def format_report(report: Dict) -> str:
    lines = ["budget  strategy          solve_rate  final_tok  total_tok  comp  recheck  lost_vs_full"]
    for r in report["results"]:
        lines.append(
            f"{r['budget']:<7} {r['strategy']:<17} {r['solve_rate']:<11} "
            f"{r['mean_final_tokens']:<10} {r['mean_total_input_tokens']:<10} "
            f"{r['mean_compactions']:<5} {r['mean_recheck_calls']:<8} {len(r['lost_vs_full'])}"
        )
    return "\n".join(lines)
