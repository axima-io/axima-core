# axima-vm · 字节码虚拟机

轻量栈式 VM：指令集、汇编器、gas 限制、执行轨迹哈希。纯标准库。

## 这是什么 / What is it

**中文**：`axima-vm` 补齐 Axima 的运行时执行层（与 `axima-compiler` 前端互补）。栈式指令集（PUSH/POP/ADD/SUB/MUL/DIV/LOAD/STORE/CMP/JMP/JZ/JNZ/HALT），`assemble` 汇编器，`max_steps` 防死循环，`trace_hash` 给执行轨迹做 SHA-256 承诺。

**English**: `axima-vm` is a stack bytecode VM complementing `axima-compiler`: instruction set, assembler, gas limit and SHA-256 execution trace hash.

## 如何使用 / How to use

```python
from vm import assemble, execute
prog = assemble("PUSH 3 PUSH 4 ADD HALT")
assert execute(prog)["stack"] == [7]
```

## 边界 / Limits

**中文**：整数栈式教学 VM，无浮点/堆/函数调用/外设；轨迹哈希保证可复现，非安全沙箱。

**English**: Integer stack-based educational VM; no floats, heap, calls or I/O; trace hash ensures reproducibility, not a security sandbox.

## 免费 / Free

Axima 全系列完全免费。

## 许可 / License

MIT © 2026 alanchan-io
