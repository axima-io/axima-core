"""axima-parse 算法测试."""
from __future__ import annotations
import os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse import Parser, literal, digits, seq, alt, many, between


def test_literal():
    assert literal("ab").parse("abcd") == ("ab", "cd")
    assert literal("ab").parse("xyz") is None


def test_digits():
    assert digits().parse("123abc") == (123, "abc")
    assert digits().parse("abc") is None


def test_seq_and_alt():
    p = seq(literal("a"), digits())
    assert p.parse("a42!") == (["a", 42], "!")
    q = alt(literal("foo"), literal("bar"))
    assert q.parse("barz") == ("bar", "z")


def test_many():
    assert many(digits()).parse("123,456") == ([123], ",456")


def test_between():
    p = between(literal("("), digits(), literal(")"))
    assert p.parse("(99)rest") == (99, "rest")


def test_operators():
    p = literal("x") + digits()
    assert p.parse("x7") == (["x", 7], "")


def main():
    tests = [test_literal, test_digits, test_seq_and_alt, test_many, test_between, test_operators]
    fails = 0
    for fn in tests:
        try: fn(); print(f"[PASS] {fn.__name__}")
        except Exception: fails += 1; print(f"[FAIL] {fn.__name__}"); traceback.print_exc()
    if fails: print(f"[FAIL] axima-parse: {fails} failed"); return 1
    print("[PASS] axima-parse all tests passed")
    return 0


if __name__ == "__main__": raise SystemExit(main())
