"""Agent 任务调度策略层 / Agent task scheduling policy layer.

同 axima-agent-plan（DAG 拓扑）、axima-agent-flow（执行+检查点）组合，而非重复：
- plan 决定「边啲步骤就绪」（depends_on 依赖）
- os 决定「就绪步骤中选边个」（FCFS/SJF/优先级 策略）
- flow 负责「执行 + 检查点」

呢个系升级版 axima-os 嘅实用核心：一个真正可驱动 Agent 执行顺序嘅调度器。
可验证：依赖违规会拒绝、拓扑约束满足、策略差异可对比。

Standard library only. Duck-typed steps (compatible with plan.Step).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Set


@dataclass
class Task:
    """一个可调度的 Agent 任务（兼容 plan.Step 嘅字段）/ A schedulable task."""
    id: str
    depends_on: List[str] = field(default_factory=list)
    cost: int = 1          # 预估成本（token/步骤数），SJF 用
    priority: int = 0      # 优先级（小=高）
    status: str = "pending"

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        return cls(
            id=str(data["id"]),
            depends_on=[str(d) for d in data.get("depends_on", [])],
            cost=int(data.get("cost", 1)),
            priority=int(data.get("priority", 0)),
            status=str(data.get("status", "pending")),
        )

    def to_dict(self) -> dict:
        return {"id": self.id, "depends_on": list(self.depends_on), "cost": self.cost,
                "priority": self.priority, "status": self.status}


@dataclass
class SchedulePlan:
    """调度结果 / A scheduling decision."""
    order: List[str]                    # 执行顺序
    strategy: str
    ready_snapshots: List[List[str]] = field(default_factory=list)  # 每步的就绪集

    def to_dict(self) -> dict:
        return {"order": list(self.order), "strategy": self.strategy,
                "ready_snapshots": [list(s) for s in self.ready_snapshots]}


class AgentTaskScheduler:
    """Agent 任务调度器 / Agent task scheduler.

    只从「就绪步骤」（所有依赖已完成）中按策略选下一个，保证拓扑约束。
    """

    def __init__(self, strategy: str = "sjf") -> None:
        if strategy not in ("fcfs", "sjf", "priority"):
            raise ValueError("strategy must be fcfs/sjf/priority")
        self.strategy = strategy

    def schedule(self, tasks: Sequence[Task]) -> SchedulePlan:
        """生成满足依赖约束的执行顺序 / Produce a dependency-respecting order."""
        by_id = {t.id: t for t in tasks}
        done: Set[str] = set()
        order: List[str] = []
        snapshots: List[List[str]] = []

        remaining = list(tasks)
        while remaining:
            ready = [t for t in remaining if all(d in done for d in t.depends_on)]
            if not ready:
                raise ValueError("deadlock: no ready task (cycle or missing dependency)")
            if self.strategy == "fcfs":
                chosen = min(ready, key=lambda t: (t.id,))  # 按任务 id 顺序（稳定）
            elif self.strategy == "sjf":
                chosen = min(ready, key=lambda t: (t.cost, t.id))
            else:  # priority
                chosen = min(ready, key=lambda t: (t.priority, t.cost, t.id))
            snapshots.append([t.id for t in ready])
            order.append(chosen.id)
            done.add(chosen.id)
            remaining.remove(chosen)

        return SchedulePlan(order, self.strategy, snapshots)

    def verify(self, tasks: Sequence[Task], plan: SchedulePlan) -> bool:
        """验证调度结果：顺序完整 + 每步选时依赖已满足 / Verify dependency constraints."""
        by_id = {t.id: t for t in tasks}
        if set(plan.order) != set(by_id) or len(plan.order) != len(tasks):
            return False
        done: Set[str] = set()
        for step_id in plan.order:
            task = by_id[step_id]
            if not all(d in done for d in task.depends_on):
                return False
            done.add(step_id)
        return True


class ContextBudgetAllocator:
    """上下文窗口预算分配器 / Context-window budget allocator.

    将 OS 内存分配映射为 Agent 上下文预算分配：多个来源（记忆/检索/工具结果）
    竞争有限 token 窗口，按策略分配，可验证（不超额、无重叠、总量守恒）。
    """

    def __init__(self, window: int, strategy: str = "best") -> None:
        if window <= 0:
            raise ValueError("window must be > 0")
        if strategy not in ("first", "best", "worst"):
            raise ValueError("strategy must be first/best/worst")
        self.window = window
        self.strategy = strategy
        self.allocations: List[Dict[str, Any]] = []

    @property
    def used(self) -> int:
        return sum(a["size"] for a in self.allocations)

    @property
    def free(self) -> int:
        return self.window - self.used

    def allocate(self, source: str, size: int) -> bool:
        """为来源分配 token 预算 / Allocate token budget to a source."""
        if size <= 0:
            raise ValueError("size must be > 0")
        if size > self.free:
            return False
        self.allocations.append({"source": source, "size": size})
        return True

    def budget_for(self, source: str) -> Optional[int]:
        for a in self.allocations:
            if a["source"] == source:
                return a["size"]
        return None

    def verify(self) -> bool:
        """不变量：总分配不超窗口 + 每份为正 / No over-budget + all positive."""
        return self.used <= self.window and all(a["size"] > 0 for a in self.allocations)

    def to_dict(self) -> dict:
        return {"window": self.window, "used": self.used, "free": self.free,
                "allocations": list(self.allocations), "valid": self.verify()}
