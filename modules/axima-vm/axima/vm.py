"""字节码虚拟机 / Bytecode virtual machine.

轻量栈式 VM：指令集、程序计数器、步数（gas）限制、执行轨迹哈希。
纯标准库，用于教学与可验证执行，非生产 VM。
Lightweight stack VM: instruction set, PC, step (gas) limit, execution trace
hash. Standard library only; educational / verifiable execution.

标准库实现，零重依赖 / Standard library only, no heavy deps.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class Instruction:
    """一条指令 / One instruction: (op, arg)."""

    op: str
    arg: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {"op": self.op, "arg": self.arg}


def assemble(source: str) -> List[Instruction]:
    """把简单汇编文本转成指令列表 / Assemble simple assembly text.

    每条 "<OP> [int]"，用换行或 ";" 分隔，支持 PUSH/POP/ADD/SUB/MUL/DIV/
    DUP/SWAP/LOAD/STORE/JMP/JZ/JNZ/CMP/HALT，# 开头为注释。
    """
    ops: List[Instruction] = []
    for raw in source.replace(";", "\n").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        parts = line.split()
        op = parts[0].upper()
        arg = int(parts[1]) if len(parts) > 1 else 0
        ops.append(Instruction(op, arg))
    return ops


class VMError(RuntimeError):
    """VM 运行时错误（栈空、除零、越界、gas 耗尽等）。"""


class VM:
    """栈式字节码虚拟机 / Stack bytecode VM."""

    def __init__(self, max_steps: int = 10000) -> None:
        self.max_steps = max_steps

    def run(self, program: List[Instruction], trace: bool = False) -> Dict[str, Any]:
        """执行程序，返回栈、内存、步数与轨迹指纹。"""
        stack: List[int] = []
        mem: Dict[int, int] = {}
        pc = 0
        steps = 0
        log: List[str] = []

        def pop() -> int:
            if not stack:
                raise VMError("stack underflow")
            return stack.pop()

        while pc < len(program):
            if steps >= self.max_steps:
                raise VMError("gas exhausted")
            ins = program[pc]
            op = ins.op
            next_pc = pc + 1
            if op == "PUSH":
                stack.append(ins.arg)
            elif op == "POP":
                pop()
            elif op in ("ADD", "SUB", "MUL", "DIV"):
                b, a = pop(), pop()
                if op == "ADD": stack.append(a + b)
                elif op == "SUB": stack.append(a - b)
                elif op == "MUL": stack.append(a * b)
                else:
                    if b == 0: raise VMError("division by zero")
                    stack.append(int(a / b))
            elif op == "DUP":
                if not stack: raise VMError("stack underflow")
                stack.append(stack[-1])
            elif op == "SWAP":
                b, a = pop(), pop()
                stack.extend([b, a])
            elif op == "LOAD":
                stack.append(mem.get(ins.arg, 0))
            elif op == "STORE":
                mem[ins.arg] = pop()
            elif op == "CMP":
                b, a = pop(), pop()
                stack.append(1 if a < b else (0 if a == b else -1))
            elif op == "JMP":
                next_pc = ins.arg
            elif op in ("JZ", "JNZ"):
                if (op == "JZ" and pop() == 0) or (op == "JNZ" and pop() != 0):
                    next_pc = ins.arg
            elif op == "HALT":
                if trace: log.append(f"{steps}:HALT")
                break
            else:
                raise VMError(f"unknown opcode: {op}")
            if trace:
                log.append(f"{steps}:{op}:{list(stack)}")
            steps += 1
            pc = next_pc
            if pc < 0 or pc > len(program):
                raise VMError("pc out of range")

        return {
            "stack": stack,
            "memory": dict(sorted(mem.items())),
            "steps": steps,
            "trace_hash": trace_hash(log),
        }


def execute(program: List[Instruction], max_steps: int = 10000) -> Dict[str, Any]:
    """执行程序 / Execute program."""
    return VM(max_steps).run(program)


def trace_hash(log: List[str]) -> str:
    """执行轨迹 SHA-256 指纹 / SHA-256 fingerprint of execution trace."""
    return hashlib.sha256("\n".join(log).encode("utf-8")).hexdigest()
