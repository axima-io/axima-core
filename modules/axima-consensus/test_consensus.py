"""axima-consensus 算法测试."""
from __future__ import annotations
import os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from consensus import Cluster, LogEntry, Node


def test_majority_election():
    c = Cluster(["a", "b", "c"])
    camp = c.elect("a")
    assert camp.won and camp.leader == "a" and camp.term == 1
    assert all(n.leader == "a" for n in c.nodes.values())


def test_majority_five_nodes():
    c = Cluster(["a", "b", "c", "d", "e"])
    assert c.majority == 3
    camp = c.elect("a")
    assert camp.won and camp.leader == "a" and len(camp.votes) == 5
    assert c.replicate("ok") is True


def test_replicate_commit():
    c = Cluster(["a", "b", "c"])
    c.elect("a")
    assert c.replicate("set x=1") is True
    assert c.committed_commands() == ["set x=1"]
    assert all(n.commit_index == 1 for n in c.nodes.values())


def test_replicate_without_leader():
    c = Cluster(["a", "b", "c"])
    assert c.replicate("x") is False


def test_term_advances():
    c = Cluster(["a", "b", "c"])
    c.elect("a"); c.elect("b")
    assert c.nodes["b"].term == 2


def main():
    tests = [test_majority_election, test_majority_five_nodes,
             test_replicate_commit, test_replicate_without_leader, test_term_advances]
    fails = 0
    for fn in tests:
        try: fn(); print(f"[PASS] {fn.__name__}")
        except Exception: fails += 1; print(f"[FAIL] {fn.__name__}"); traceback.print_exc()
    if fails: print(f"[FAIL] axima-consensus: {fails} failed"); return 1
    print("[PASS] axima-consensus all tests passed")
    return 0


if __name__ == "__main__": raise SystemExit(main())
