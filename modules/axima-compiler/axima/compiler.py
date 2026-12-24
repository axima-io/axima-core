"""表达式编译器 / Expression compiler.

纯标准库实现完整编译管线：词法分析 → Pratt 解析 → AST → 字节码 → 栈式 VM。
三重可验证：AST 解释器、字节码 VM、Python eval 三种方式求值同一表达式，
结果必须一致。跳出 AI 嘅计算机核心方向（编译原理）。

Full compiler pipeline: lexer → Pratt parser → AST → bytecode → stack VM.
Triple-verifiable: AST interpreter, bytecode VM and Python eval must agree.
Standard library only.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

# ---------------- 词法分析 / Lexer ----------------

@dataclass
class Token:
    kind: str      # number / name / op / paren / eof
    value: str
    pos: int

    def to_dict(self) -> dict:
        return {"kind": self.kind, "value": self.value, "pos": self.pos}


_TOKEN_RE = re.compile(r"\s*(?:(\d+\.?\d*)|([A-Za-z_]\w*)|(==|!=|<=|>=|&&|\|\||[+\-*/%^()<>!]))")


def tokenize(source: str) -> List[Token]:
    """词法分析 / Lexical analysis."""
    tokens: List[Token] = []
    pos = 0
    while pos < len(source):
        match = _TOKEN_RE.match(source, pos)
        if not match:
            if source[pos:].strip() == "":
                break
            raise ValueError(f"unexpected char at {pos}: {source[pos]!r}")
        number, name, op = match.groups()
        end = match.end()
        if number is not None:
            tokens.append(Token("number", number, pos))
        elif name is not None:
            tokens.append(Token("name", name, pos))
        elif op is not None:
            tokens.append(Token("op", op, pos))
        pos = end
    tokens.append(Token("eof", "", pos))
    return tokens


# ---------------- AST ----------------

@dataclass
class Node:
    kind: str
    value: Any = None
    left: Optional["Node"] = None
    right: Optional["Node"] = None

    def to_dict(self) -> dict:
        return {
            "kind": self.kind,
            "value": self.value,
            "left": self.left.to_dict() if self.left else None,
            "right": self.right.to_dict() if self.right else None,
        }


# 优先级 / precedence
_PREC = {"||": 1, "&&": 2, "==": 3, "!=": 3, "<": 4, ">": 4, "<=": 4, ">=": 4,
         "+": 5, "-": 5, "*": 6, "/": 6, "%": 6, "^": 7}


class Parser:
    """Pratt 解析器 / Pratt parser."""

    def __init__(self, tokens: Sequence[Token]) -> None:
        self.tokens = tokens
        self.i = 0

    def peek(self) -> Token:
        return self.tokens[self.i]

    def advance(self) -> Token:
        tok = self.tokens[self.i]
        self.i += 1
        return tok

    def parse(self) -> Node:
        node = self.expr(0)
        if self.peek().kind != "eof":
            raise ValueError(f"unexpected token: {self.peek().value}")
        return node

    def expr(self, min_prec: int) -> Node:
        tok = self.advance()
        if tok.kind == "number":
            left = Node("number", float(tok.value) if "." in tok.value else int(tok.value))
        elif tok.kind == "name":
            left = Node("name", tok.value)
        elif tok.value == "(":
            left = self.expr(0)
            if self.advance().value != ")":
                raise ValueError("missing )")
        elif tok.value in ("-", "!"):
            op = "neg" if tok.value == "-" else "not"
            left = Node("unary", op, self.expr(7))
        else:
            raise ValueError(f"unexpected token: {tok.value!r}")

        while self.peek().kind != "eof":
            op = self.peek().value
            if op == ")":
                break
            prec = _PREC.get(op)
            if prec is None or prec < min_prec:
                break
            self.advance()
            right = self.expr(prec + 1)  # 左结合
            left = Node("binary", op, left, right)
        return left


def parse(source: str) -> Node:
    """解析表达式为 AST / Parse an expression into an AST."""
    return Parser(tokenize(source)).parse()


# ---------------- AST 解释器 / Interpreter ----------------

def eval_ast(node: Node, env: Optional[Dict[str, Any]] = None) -> Any:
    """直接解释 AST / Interpret an AST directly."""
    env = env or {}
    if node.kind == "number":
        return node.value
    if node.kind == "name":
        if node.value not in env:
            raise ValueError(f"unknown name: {node.value}")
        return env[node.value]
    if node.kind == "unary":
        v = eval_ast(node.left, env)
        if node.value == "neg":
            return -v
        if node.value == "not":
            return not v
    if node.kind == "binary":
        a = eval_ast(node.left, env)
        b = eval_ast(node.right, env)
        op = node.value
        if op == "+": return a + b
        if op == "-": return a - b
        if op == "*": return a * b
        if op == "/": return a / b
        if op == "%": return a % b
        if op == "^": return a ** b
        if op == "==": return a == b
        if op == "!=": return a != b
        if op == "<": return a < b
        if op == ">": return a > b
        if op == "<=": return a <= b
        if op == ">=": return a >= b
        if op == "&&": return bool(a) and bool(b)
        if op == "||": return bool(a) or bool(b)
    raise ValueError(f"unknown operation: {node.kind}/{node.value}")


# ---------------- 字节码生成 / Codegen ----------------

opcode_MAP = {
    "+": "ADD", "-": "SUB", "*": "MUL", "/": "DIV", "%": "MOD", "^": "POW",
    "==": "EQ", "!=": "NE", "<": "LT", ">": "GT", "<=": "LE", ">=": "GE",
    "&&": "AND", "||": "OR",
}


def compile_to_bytecode(node: Node) -> List[Tuple[str, Any]]:
    """AST → 字节码指令序列 / Compile AST to bytecode."""
    code: List[Tuple[str, Any]] = []
    if node.kind == "number":
        code.append(("PUSH", node.value))
    elif node.kind == "name":
        code.append(("LOAD", node.value))
    elif node.kind == "unary":
        code.extend(compile_to_bytecode(node.left))
        code.append(("NEG" if node.value == "neg" else "NOT", None))
    elif node.kind == "binary":
        code.extend(compile_to_bytecode(node.left))
        code.extend(compile_to_bytecode(node.right))
        code.append((opcode_MAP[node.value], None))
    return code


# ---------------- 栈式 VM ----------------

def run_vm(code: Sequence[Tuple[str, Any]], env: Optional[Dict[str, Any]] = None) -> Any:
    """执行字节码 / Execute bytecode on a stack VM."""
    env = env or {}
    stack: List[Any] = []

    def pop2():
        if len(stack) < 2:
            raise ValueError("stack underflow")
        return stack.pop(), stack.pop()

    for op, arg in code:
        if op == "PUSH":
            stack.append(arg)
        elif op == "LOAD":
            if arg not in env:
                raise ValueError(f"unknown name: {arg}")
            stack.append(env[arg])
        elif op == "NEG":
            stack.append(-stack.pop())
        elif op == "NOT":
            stack.append(not stack.pop())
        elif op == "ADD":
            b, a = pop2(); stack.append(a + b)
        elif op == "SUB":
            b, a = pop2(); stack.append(a - b)
        elif op == "MUL":
            b, a = pop2(); stack.append(a * b)
        elif op == "DIV":
            b, a = pop2(); stack.append(a / b)
        elif op == "MOD":
            b, a = pop2(); stack.append(a % b)
        elif op == "POW":
            b, a = pop2(); stack.append(a ** b)
        elif op == "EQ":
            b, a = pop2(); stack.append(a == b)
        elif op == "NE":
            b, a = pop2(); stack.append(a != b)
        elif op == "LT":
            b, a = pop2(); stack.append(a < b)
        elif op == "GT":
            b, a = pop2(); stack.append(a > b)
        elif op == "LE":
            b, a = pop2(); stack.append(a <= b)
        elif op == "GE":
            b, a = pop2(); stack.append(a >= b)
        elif op == "AND":
            b, a = pop2(); stack.append(bool(a) and bool(b))
        elif op == "OR":
            b, a = pop2(); stack.append(bool(a) or bool(b))
        else:
            raise ValueError(f"unknown opcode: {op}")
    if len(stack) != 1:
        raise ValueError(f"invalid stack size: {len(stack)}")
    return stack[0]


def compile_and_run(source: str, env: Optional[Dict[str, Any]] = None) -> Any:
    """编译并执行 / Compile and execute."""
    return run_vm(compile_to_bytecode(parse(source)), env)


def verify(source: str, env: Optional[Dict[str, Any]] = None) -> bool:
    """三重验证：AST 解释器 == 字节码 VM == Python eval。"""
    env = env or {}
    ast_val = eval_ast(parse(source), env)
    vm_val = compile_and_run(source, env)
    # Python eval 需要把 ^ 换成 **、&&/||/! 换成 and/or/not
    # 先保护 !=（避免被单独的 ! 替换破坏）
    py_expr = (source.replace("!=", "@NE@")
                     .replace("^", "**")
                     .replace("&&", " and ").replace("||", " or ")
                     .replace("!", " not ")
                     .replace("@NE@", "!="))
    py_val = eval(py_expr, {"__builtins__": {}}, env)  # noqa: S307 - controlled expression
    return ast_val == vm_val == py_val
