# axima-conc · 确定性并发模型

协作式事件循环、互斥锁、信号量、Actor 邮箱。纯标准库、单线程可复现。

## 这是什么 / What is it

**中文**：`axima-conc` 补齐 Axima 的并发模型层。协作式 `EventLoop`（生成器协程轮转）、`Mutex` / `Semaphore`（yield 让出）、`Actor`（私有邮箱逐条处理）。单线程确定性调度，无竞态、可复现、可验证。

**English**: `axima-conc` provides a cooperative event loop, mutex, semaphore and actor mailbox with deterministic single-threaded scheduling.

## 如何使用 / How to use

```python
from conc import Actor, run_coroutines
a = Actor("counter", lambda x: x + 1)
for i in range(3): a.send(i)
assert [v for _, v in a.drain()] == [1, 2, 3]
```

## 边界 / Limits

**中文**：协作式（非抢占），协程须主动 yield；无真实多线程/多进程并行。

**English**: Cooperative (non-preemptive); coroutines must yield; no true parallelism.

## 免费 / Free

Axima 全系列完全免费。

## 许可 / License

MIT © 2026 alanchan-io
