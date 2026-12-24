"""axima-vm 算法测试 / Algorithm tests."""
from __future__ import annotations
import os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vm import VM, VMError, assemble, execute, trace_hash


def test_assemble_and_arithmetic():
    prog = assemble("PUSH 3\nPUSH 4\nADD\nHALT")
    r = execute(prog)
    assert r["stack"] == [7]


def test_store_load():
    prog = assemble("PUSH 10\nSTORE 0\nPUSH 5\nLOAD 0\nADD\nHALT")
    assert execute(prog)["stack"] == [15]


def test_loop_sum():
    # 计算 1..4 之和：mem0=累加 mem1=i
    prog = assemble(
        "PUSH 0\nSTORE 0\nPUSH 1\nSTORE 1\n"
        "LOAD 1\nPUSH 5\nCMP\nJZ 18\n"
        "LOAD 0\nLOAD 1\nADD\nSTORE 0\n"
        "LOAD 1\nPUSH 1\nADD\nSTORE 1\nJMP 4\nHALT"
    )
    assert execute(prog)["memory"][0] == 10


def test_division_by_zero():
    try:
        execute(assemble("PUSH 1\nPUSH 0\nDIV\nHALT"))
        raise AssertionError("expected VMError")
    except VMError:
        pass


def test_gas_limit():
    try:
        execute(assemble("PUSH 1\nPOP\nJMP 0"), max_steps=10)
        raise AssertionError("expected VMError")
    except VMError as e:
        assert "gas" in str(e)


def test_trace_hash_deterministic():
    prog = assemble("PUSH 2\nPUSH 3\nMUL\nHALT")
    a = VM(max_steps=100).run(prog, trace=True)
    b = VM(max_steps=100).run(prog, trace=True)
    assert a["trace_hash"] == b["trace_hash"]
    assert a["stack"] == [6]


def test_semicolon_separated():
    prog = assemble("PUSH 2; PUSH 3; MUL; HALT")
    assert execute(prog)["stack"] == [6]


def main():
    tests = [test_assemble_and_arithmetic, test_store_load, test_loop_sum,
             test_division_by_zero, test_gas_limit, test_trace_hash_deterministic,
             test_semicolon_separated]
    fails = 0
    for fn in tests:
        try:
            fn(); print(f"[PASS] {fn.__name__}")
        except Exception:
            fails += 1; print(f"[FAIL] {fn.__name__}"); traceback.print_exc()
    if fails:
        print(f"[FAIL] axima-vm: {fails} failed"); return 1
    print("[PASS] axima-vm all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
