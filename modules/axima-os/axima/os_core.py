"""操作系统核心模拟 / OS core simulation.

纯标准库实现 OS 两大核心：进程调度（FCFS/SJF/优先级/RR）+ 内存分配
（首次/最佳/最坏适应 + 碎片整理）。可验证：调度对照 textbook 例子、
内存分配满足不变量（无重叠、总量守恒）。计算机三大基础系统最后一块。

Standard library only. Process scheduling and memory allocation with
verifiable invariants.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple


# ---------------- 进程调度 / Process Scheduling ----------------

@dataclass
class Process:
    """进程 / A process."""
    pid: str
    arrival: int
    burst: int
    priority: int = 0

    def to_dict(self) -> dict:
        return {"pid": self.pid, "arrival": self.arrival, "burst": self.burst, "priority": self.priority}


@dataclass
class ScheduleResult:
    """调度结果 / Scheduling result."""
    order: List[str]
    waiting: Dict[str, int]
    turnaround: Dict[str, int]
    avg_waiting: float
    avg_turnaround: float

    def to_dict(self) -> dict:
        return {
            "order": list(self.order),
            "waiting": dict(self.waiting),
            "turnaround": dict(self.turnaround),
            "avg_waiting": round(self.avg_waiting, 4),
            "avg_turnaround": round(self.avg_turnaround, 4),
        }


def _compute_times(order: Sequence[Process], start_times: Dict[str, int]) -> ScheduleResult:
    """由执行顺序和起始时间算等待/周转 / Derive waiting/turnaround from order."""
    waiting: Dict[str, int] = {}
    turnaround: Dict[str, int] = {}
    for p in order:
        start = start_times[p.pid]
        waiting[p.pid] = start - p.arrival
        turnaround[p.pid] = (start + p.burst) - p.arrival
    n = len(order)
    return ScheduleResult(
        [p.pid for p in order], waiting, turnaround,
        sum(waiting.values()) / n if n else 0.0,
        sum(turnaround.values()) / n if n else 0.0,
    )


def fcfs(processes: Sequence[Process]) -> ScheduleResult:
    """先来先服务 / First-Come First-Served."""
    procs = sorted(processes, key=lambda p: (p.arrival, p.pid))
    time = 0
    starts = {}
    for p in procs:
        starts[p.pid] = max(time, p.arrival)
        time = starts[p.pid] + p.burst
    return _compute_times(procs, starts)


def sjf(processes: Sequence[Process]) -> ScheduleResult:
    """非抢占最短作业优先 / Non-preemptive Shortest Job First."""
    remaining = list(processes)
    time = 0
    order: List[Process] = []
    starts = {}
    while remaining:
        available = [p for p in remaining if p.arrival <= time]
        if not available:
            time = min(p.arrival for p in remaining)
            continue
        chosen = min(available, key=lambda p: (p.burst, p.pid))
        starts[chosen.pid] = time
        time += chosen.burst
        order.append(chosen)
        remaining.remove(chosen)
    return _compute_times(order, starts)


def priority_scheduling(processes: Sequence[Process]) -> ScheduleResult:
    """非抢占优先级调度（优先级小=高）/ Non-preemptive priority (lower value = higher)."""
    remaining = list(processes)
    time = 0
    order: List[Process] = []
    starts = {}
    while remaining:
        available = [p for p in remaining if p.arrival <= time]
        if not available:
            time = min(p.arrival for p in remaining)
            continue
        chosen = min(available, key=lambda p: (p.priority, p.arrival, p.pid))
        starts[chosen.pid] = time
        time += chosen.burst
        order.append(chosen)
        remaining.remove(chosen)
    return _compute_times(order, starts)


def round_robin(processes: Sequence[Process], quantum: int) -> ScheduleResult:
    """轮转调度 / Round Robin with a time quantum."""
    if quantum <= 0:
        raise ValueError("quantum must be > 0")
    queue = sorted(processes, key=lambda p: (p.arrival, p.pid))
    remaining_burst = {p.pid: p.burst for p in processes}
    arrival = {p.pid: p.arrival for p in processes}
    starts: Dict[str, int] = {}
    completion: Dict[str, int] = {}
    time = 0
    i = 0
    queue_list = list(queue)
    while any(remaining_burst.values()):
        if i >= len(queue_list):
            i = 0
        p = queue_list[i]
        if remaining_burst[p.pid] <= 0:
            i += 1
            continue
        if arrival[p.pid] > time:
            time = arrival[p.pid]
        if p.pid not in starts:
            starts[p.pid] = time
        run = min(quantum, remaining_burst[p.pid])
        remaining_burst[p.pid] -= run
        time += run
        if remaining_burst[p.pid] == 0:
            completion[p.pid] = time
        i += 1
    # RR 的等待/周转用完成时间算
    waiting = {pid: completion[pid] - arrival[pid] - p.burst
               for pid, p in ((x.pid, x) for x in processes)}
    turnaround = {pid: completion[pid] - arrival[pid] for pid in arrival}
    n = len(processes)
    return ScheduleResult(
        [p.pid for p in processes], waiting, turnaround,
        sum(waiting.values()) / n if n else 0.0,
        sum(turnaround.values()) / n if n else 0.0,
    )


# ---------------- 内存分配 / Memory Allocation ----------------

@dataclass
class Block:
    """内存块 / A memory block."""
    start: int
    size: int
    owner: Optional[str] = None  # None = 空闲

    def to_dict(self) -> dict:
        return {"start": self.start, "size": self.size, "owner": self.owner}


class MemoryAllocator:
    """内存分配器 + 不变量检查 / Memory allocator with invariant checks."""

    def __init__(self, total: int, strategy: str = "first") -> None:
        if total <= 0:
            raise ValueError("total must be > 0")
        if strategy not in ("first", "best", "worst"):
            raise ValueError("unknown strategy")
        self.total = total
        self.strategy = strategy
        self.blocks: List[Block] = [Block(0, total)]

    def allocate(self, size: int, owner: str) -> Optional[int]:
        """分配 size 字节，返回起始地址；失败返回 None / Allocate, return start address."""
        if size <= 0:
            raise ValueError("size must be > 0")
        free = [(i, b) for i, b in enumerate(self.blocks) if b.owner is None and b.size >= size]
        if not free:
            return None
        if self.strategy == "first":
            idx, block = free[0]
        elif self.strategy == "best":
            idx, block = min(free, key=lambda x: x[1].size)
        else:  # worst
            idx, block = max(free, key=lambda x: x[1].size)
        start = block.start
        remaining = block.size - size
        if remaining == 0:
            block.owner = owner
        else:
            self.blocks[idx] = Block(start, size, owner)
            self.blocks.insert(idx + 1, Block(start + size, remaining))
        return start

    def free(self, owner: str) -> bool:
        """释放某进程的所有块 / Free all blocks owned by a process."""
        found = False
        for block in self.blocks:
            if block.owner == owner:
                block.owner = None
                found = True
        if found:
            self._coalesce()
        return found

    def _coalesce(self) -> None:
        """合并相邻空闲块 / Coalesce adjacent free blocks."""
        merged: List[Block] = []
        for block in self.blocks:
            if merged and merged[-1].owner is None and block.owner is None:
                merged[-1].size += block.size
            else:
                merged.append(Block(block.start, block.size, block.owner))
        self.blocks = merged

    def check_invariants(self) -> bool:
        """不变量：无重叠 + 总量守恒 + 起始地址连续 / No overlap + total conserved + contiguous."""
        cursor = 0
        total = 0
        for block in self.blocks:
            if block.start != cursor:
                return False  # 不连续
            if block.size <= 0:
                return False
            cursor += block.size
            total += block.size
        return total == self.total and cursor == self.total

    def fragmentation(self) -> int:
        """外部碎片数 / Number of external free fragments."""
        return sum(1 for b in self.blocks if b.owner is None)

    def to_dict(self) -> dict:
        return {
            "total": self.total, "strategy": self.strategy,
            "blocks": [b.to_dict() for b in self.blocks],
            "valid": self.check_invariants(), "fragments": self.fragmentation(),
        }
