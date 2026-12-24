"""axima-crdt 算法测试 / Algorithm tests (pure stdlib, unittest-style)."""
from __future__ import annotations
import os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crdt import GCounter, PNCounter, LWWRegister, ORSet, RGA, sync_replicas


def test_gcounter_convergence():
    a, b = GCounter("A"), GCounter("B")
    a.increment(3); a.increment(2)
    b.increment(4)
    ab, ba = a.merge(b), b.merge(a)
    assert ab.value == ba.value == 9
    assert ab.fingerprint == ba.fingerprint
    assert a.merge(b).merge(a).fingerprint == ab.fingerprint  # 幂等


def test_pncounter():
    a, b = PNCounter("A"), PNCounter("B")
    a.increment(10); a.decrement(3)
    b.increment(5); b.decrement(2)
    m = a.merge(b)
    assert m.value == 10  # (10+5)-(3+2)
    assert a.merge(b).fingerprint == b.merge(a).fingerprint


def test_lww_register_tiebreak():
    a, b = LWWRegister("A"), LWWRegister("B")
    a.set("x", 5); b.set("y", 5)
    assert a.merge(b).fingerprint == b.merge(a).fingerprint
    b.set("z", 6)
    assert a.merge(b).value == "z"


def test_orset_concurrent_add():
    a, b = ORSet("A"), ORSet("B")
    a.add("apple"); a.add("banana")
    b.add("cherry")
    m = a.merge(b)
    assert set(m.value) == {"apple", "banana", "cherry"}
    assert a.merge(b).fingerprint == b.merge(a).fingerprint


def test_orset_remove_wins():
    a, b = ORSet("A"), ORSet("B")
    a.add("x")
    b = b.merge(a)
    b.remove("x")
    m = a.merge(b)
    assert "x" not in m


def test_rga_convergence():
    a, b = RGA("A"), RGA("B")
    n1 = a.insert_after(None, "H")
    n2 = a.insert_after(n1, "i")
    m1 = a.insert_after(n2, "!")
    m2 = b.insert_after(n1, "?")
    # 合并不含 n1/n2 的 b 到 a（模拟部分状态）仅验证确定性遍历
    merged = a.merge(b)
    assert merged.fingerprint == b.merge(a).fingerprint
    assert len(merged.value()) == len(set(merged._nodes))


def test_sync_replicas_order_independent():
    states = [
        {"counts": {"A": 3, "B": 1}},
        {"counts": {"A": 1, "B": 4}},
        {"counts": {"A": 2, "C": 5}},
    ]
    r1 = sync_replicas(states, order=[0, 1, 2])
    r2 = sync_replicas(states, order=[2, 0, 1])
    assert r1 == r2 == {"counts": {"A": 3, "B": 4, "C": 5}}


def test_serialization_roundtrip():
    c = GCounter("A"); c.increment(7)
    assert GCounter.from_dict(c.to_dict()).fingerprint == c.fingerprint
    p = PNCounter("A"); p.increment(5); p.decrement(2)
    assert PNCounter.from_dict(p.to_dict()).fingerprint == p.fingerprint
    s = ORSet("A"); s.add("k")
    assert ORSet.from_dict(s.to_dict()).fingerprint == s.fingerprint


def main():
    tests = [test_gcounter_convergence, test_pncounter, test_lww_register_tiebreak,
             test_orset_concurrent_add, test_orset_remove_wins, test_rga_convergence,
             test_sync_replicas_order_independent, test_serialization_roundtrip]
    fails = 0
    for fn in tests:
        try:
            fn(); print(f"[PASS] {fn.__name__}")
        except Exception:
            fails += 1; print(f"[FAIL] {fn.__name__}"); traceback.print_exc()
    if fails:
        print(f"[FAIL] axima-crdt: {fails} failed"); return 1
    print("[PASS] axima-crdt all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
