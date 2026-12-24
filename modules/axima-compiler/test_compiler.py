"""统一测试入口 / Unified test entry point.

运行全部测试，全部通过则打印 ``[PASS] axima-compiler all tests passed``。

三重可验证（AST 解释器 == 字节码 VM == Python eval），纯标准库。
"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from compiler import (
    compile_and_run, compile_to_bytecode, eval_ast,
    parse, tokenize, verify,
)

ENV = {"x": 10, "y": 3}
EXPRESSIONS = [
    "1+2", "2*3+4", "(1+2)*3", "2^10", "x*2+1", "1<2", "1==1",
    "1!=2", "1+2*3==7", "!0", "!(1==2)", "5%2", "1&&0", "1||0",
    "x>5&&x<20", "(x+y)*2-1",
]


def test_lexer() -> None:
    tokens = tokenize("x*2+1")
    assert [t.value for t in tokens[:-1]] == ["x", "*", "2", "+", "1"]
    print(f"    [INFO] lexer: {len(tokens)} tokens")


def test_ast_structure() -> None:
    ast = parse("1+2*3")
    assert ast.kind == "binary" and ast.value == "+"
    assert ast.right.kind == "binary" and ast.right.value == "*"  # 乘法优先级更高


def test_triple_verification() -> None:
    """核心：AST == VM == Python eval（真实可复算）。"""
    for expr in EXPRESSIONS:
        assert verify(expr, ENV), f"三重验证失败: {expr}"
    print(f"    [INFO] {len(EXPRESSIONS)} expressions: AST == VM == Python eval")


def test_ast_interpreter() -> None:
    assert eval_ast(parse("2^10")) == 1024
    assert eval_ast(parse("x*2+1"), ENV) == 21
    assert eval_ast(parse("!(1==2)")) is True


def test_bytecode_vm() -> None:
    code = compile_to_bytecode(parse("1+2*3"))
    assert ("PUSH", 1) in code and ("ADD", None) in code and ("MUL", None) in code
    assert compile_and_run("1+2*3") == 7
    print(f"    [INFO] bytecode {code}")


def test_precedence() -> None:
    assert compile_and_run("1+2*3") == 7  # 不是 9
    assert compile_and_run("(1+2)*3") == 9
    assert compile_and_run("2^3*2") == 16  # ^ 优先级最高


def test_unknown_name() -> None:
    try:
        eval_ast(parse("unknown+1"), ENV)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_syntax_error() -> None:
    try:
        parse("1+")
        raise AssertionError("expected error")
    except (ValueError, IndexError):
        pass


def test_deterministic() -> None:
    assert parse("1+2").to_dict() == parse("1+2").to_dict()
    assert compile_to_bytecode(parse("1+2")) == compile_to_bytecode(parse("1+2"))


def main() -> int:
    tests = [
        test_lexer,
        test_ast_structure,
        test_triple_verification,
        test_ast_interpreter,
        test_bytecode_vm,
        test_precedence,
        test_unknown_name,
        test_syntax_error,
        test_deterministic,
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
        print(f"[FAIL] axima-compiler: {failures} failed")
        return 1
    print("[PASS] axima-compiler all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
