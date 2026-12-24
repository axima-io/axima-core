"""统一测试入口 / Unified test entry point.

运行全部测试，全部通过则打印 ``[PASS] axima-automata all tests passed``。

NFA→DFA 等价、最小化语言不变、对照精确匹配，纯标准库。
"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from automata import DFA, NFA, dfa_for_exact, minimize, nfa_for_literal

TEST_STRINGS = ["", "a", "ab", "aba", "abac", "abaca", "x", "abacabac", "ba"]


def test_nfa_exact_match() -> None:
    nfa = nfa_for_literal("abac")
    for text in TEST_STRINGS:
        assert nfa.accepts(text) == (text == "abac"), f"NFA 错判: {text}"
    print("    [INFO] NFA exact match OK")


def test_nfa_to_dfa_equivalence() -> None:
    nfa = nfa_for_literal("abac")
    dfa = nfa.to_dfa()
    for text in TEST_STRINGS:
        assert nfa.accepts(text) == dfa.accepts(text)
    print(f"    [INFO] NFA==DFA on {len(TEST_STRINGS)} strings, DFA states={len(dfa.states)}")


def test_minimization_preserves_language() -> None:
    dfa = dfa_for_exact("abac")
    mini = minimize(dfa)
    for text in TEST_STRINGS:
        assert dfa.accepts(text) == mini.accepts(text)
    print(f"    [INFO] minimized states={len(mini.states)} (original {len(dfa.states)})")


def test_epsilon_nfa() -> None:
    # a?b：可选 a 然后 b。ε 从 q0 到 q3（直接 b），或 q0-a->q1-b->q2
    enfa = NFA(
        states={"q0", "q1", "q2", "q3"},
        alphabet={"a", "b"},
        transitions={("q0", "a"): {"q1"}, ("q1", "b"): {"q2"}, ("q0", "b"): {"q3"}},
        epsilon={"q0": {"q3"}},
        start="q0",
        accept={"q2", "q3"},
    )
    assert enfa.accepts("b")
    assert enfa.accepts("ab")
    assert not enfa.accepts("aab")
    assert not enfa.accepts("a")
    # NFA→DFA 等价
    dfa = enfa.to_dfa()
    for text in ["", "a", "b", "ab", "aab", "x"]:
        assert enfa.accepts(text) == dfa.accepts(text)
    print("    [INFO] epsilon-NFA and subset construction OK")


def test_epsilon_closure_transitive() -> None:
    # q0 -ε-> q1 -ε-> q2，闭包应含 q0/q1/q2
    nfa = NFA({"q0", "q1", "q2"}, set(), {}, {"q0": {"q1"}, "q1": {"q2"}}, "q0", {"q2"})
    assert nfa.epsilon_closure({"q0"}) == {"q0", "q1", "q2"}


def test_symbol_not_in_alphabet() -> None:
    nfa = nfa_for_literal("ab")
    assert not nfa.accepts("abc")  # c 不在字母表
    assert not nfa.accepts("a")


def test_reverse_wrong_word() -> None:
    """反向验证：接受错误字符串应失败。"""
    nfa = nfa_for_literal("hello")
    assert not nfa.accepts("hell")
    assert not nfa.accepts("helloo")
    assert nfa.accepts("hello")


def test_dfa_direct_construction() -> None:
    # 直接构造只接受 "ab" 的 DFA
    dfa = DFA(
        states={"q0", "q1", "q2"},
        alphabet={"a", "b"},
        transitions={("q0", "a"): "q1", ("q1", "b"): "q2"},
        start="q0",
        accept={"q2"},
    )
    assert dfa.accepts("ab")
    assert not dfa.accepts("a")
    assert not dfa.accepts("ba")


def test_serialization() -> None:
    data = dfa_for_exact("ab").to_dict()
    assert data["start"] == "D0" and data["accept"]
    assert isinstance(data["transitions"], dict)


def main() -> int:
    tests = [
        test_nfa_exact_match,
        test_nfa_to_dfa_equivalence,
        test_minimization_preserves_language,
        test_epsilon_nfa,
        test_epsilon_closure_transitive,
        test_symbol_not_in_alphabet,
        test_reverse_wrong_word,
        test_dfa_direct_construction,
        test_serialization,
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
        print(f"[FAIL] axima-automata: {failures} failed")
        return 1
    print("[PASS] axima-automata all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
