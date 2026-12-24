"""并发模型 / Concurrency primitives (deterministic, cooperative).

协作式事件循环（生成器协程）、互斥锁、信号量、Actor 邮箱。全部确定性、
单线程协作调度，可验证、可复现，无真实线程竞态。
Cooperative event loop (generator coroutines), mutex, semaphore, actor
mailbox. Deterministic single-threaded cooperative scheduling, reproducible.

标准库实现，零重依赖 / Standard library only, no heavy deps.
"""

from __future__ import annotations

from collections import deque
from typing import Any, Callable, Deque, Dict, Generator, List, Optional


class EventLoop:
    """协作式事件循环：生成器 yield 让出控制权 / Cooperative generator loop."""

    def __init__(self) -> None:
        self._queue: Deque[Generator[Any, Any, Any]] = deque()
        self.results: List[Any] = []

    def spawn(self, coro: Generator[Any, Any, Any]) -> None:
        self._queue.append(coro)

    def run(self) -> List[Any]:
        while self._queue:
            coro = self._queue.popleft()
            try:
                value = next(coro)
            except StopIteration as stop:
                self.results.append(stop.value)
                continue
            # yield 了个可调用或生成器，重新入队（协作轮转）
            if isinstance(value, Generator):
                self._queue.append(value)
            else:
                self._queue.append(coro)
        return self.results


class Mutex:
    """协作式互斥锁（acquire 为生成器）/ Cooperative mutex."""

    def __init__(self) -> None:
        self._locked = False
        self._waiters: Deque[Generator[Any, Any, Any]] = deque()

    @property
    def locked(self) -> bool:
        return self._locked

    def acquire(self) -> Generator[Any, Any, None]:
        while self._locked:
            yield "wait"
        self._locked = True

    def release(self) -> None:
        if not self._locked:
            raise RuntimeError("release unlocked mutex")
        self._locked = False


class Semaphore:
    """计数信号量 / Counting semaphore."""

    def __init__(self, value: int = 1) -> None:
        if value < 0:
            raise ValueError("value >= 0")
        self.value = value

    def acquire(self) -> Generator[Any, Any, None]:
        while self.value <= 0:
            yield "wait"
        self.value -= 1

    def release(self) -> None:
        self.value += 1


class Actor:
    """Actor 模型：私有邮箱 + 逐条处理消息 / Actor with mailbox."""

    def __init__(self, name: str, handler: Callable[[Any], Any]) -> None:
        self.name = name
        self._handler = handler
        self._mailbox: Deque[Any] = deque()
        self.log: List[Any] = []

    def send(self, msg: Any) -> None:
        self._mailbox.append(msg)

    def step(self) -> bool:
        """处理一条消息，返回是否还有剩余 / Process one message."""
        if not self._mailbox:
            return False
        msg = self._mailbox.popleft()
        self.log.append((msg, self._handler(msg)))
        return bool(self._mailbox)

    def drain(self) -> List[Any]:
        while self._mailbox:
            self.step()
        return self.log


def run_coroutines(*coros: Generator[Any, Any, Any]) -> List[Any]:
    """运行多个协作协程，返回结果列表 / Run generators cooperatively."""
    loop = EventLoop()
    for c in coros:
        loop.spawn(c)
    return loop.run()
