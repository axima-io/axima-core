"""axima-workflow 算法测试：凭证链 + 原子回滚 + 反向篡改验证。"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import workflow as wf


def test_success_chain() -> None:
    r = wf.demo_workflow().run({})
    assert r.success is True
    assert len(r.receipts) == 3
    assert all(x.status == "done" for x in r.receipts)
    assert [x.step_id for x in r.receipts] == ["build", "verify", "publish"]
    assert r.final_context == {"built": True, "verified": True, "published": True}
    assert wf.verify(r) is True
    print(f"    [INFO] success chain commitment={r.commitment()[:16]}")


def test_fail_rollback_atomic() -> None:
    r = wf.demo_workflow().run({}, fail_at="publish")
    assert r.success is False
    assert [x.status for x in r.receipts] == [
        "done", "done", "failed", "rolled_back", "rolled_back",
    ]
    assert [x.step_id for x in r.receipts] == [
        "build", "verify", "publish", "rollback:verify", "rollback:build",
    ]
    # 原子性：倒序回滚后上下文回到初始
    assert r.final_context == {}
    assert wf.verify(r) is True
    print("    [INFO] fail@publish -> 2 rollbacks, context restored to {}")


def test_tamper_status_detected() -> None:
    r = wf.demo_workflow().run({})
    bad = wf.tamper(r, 0, "failed")
    assert wf.verify(bad) is False
    assert wf.verify(r) is True
    print("    [INFO] tampered status -> verify=False")


def test_tamper_payload_detected() -> None:
    import copy
    r = wf.demo_workflow().run({})
    bad = copy.deepcopy(r)
    bad.receipts[1].payload = {"result": "fake"}
    assert wf.verify(bad) is False
    print("    [INFO] tampered payload -> verify=False")


def test_tamper_prev_hash_detected() -> None:
    import copy
    r = wf.demo_workflow().run({})
    bad = copy.deepcopy(r)
    bad.receipts[2].prev_hash = "f" * 64
    assert wf.verify(bad) is False
    print("    [INFO] tampered prev_hash -> verify=False")


def test_delete_receipt_detected() -> None:
    import copy
    r = wf.demo_workflow().run({})
    bad = copy.deepcopy(r)
    bad.receipts = bad.receipts[:-1]
    assert wf.verify(bad) is False
    print("    [INFO] deleted receipt -> verify=False")


def test_duplicate_id_and_unknown_fail() -> None:
    try:
        wf.Workflow("x").add("a", lambda c: None).add("a", lambda c: None)
        raise AssertionError("duplicate id not rejected")
    except wf.WorkflowError:
        pass
    try:
        wf.demo_workflow().run({}, fail_at="nope")
        raise AssertionError("unknown fail_at not rejected")
    except wf.WorkflowError:
        pass
    print("    [INFO] duplicate id + unknown fail_at rejected")


def test_no_compensation_and_failed_compensation() -> None:
    w = wf.Workflow("partial").add("a", lambda c: c.update({"x": 1}))
    r = w.run({}, fail_at="a")  # fail at first step: no done steps to roll back
    assert r.success is False and wf.verify(r) is True

    def bad_comp(c):
        raise RuntimeError("compensation failed")

    w2 = wf.Workflow("badcomp")
    w2.add("a", lambda c: c.update({"x": 1}), bad_comp)
    r2 = w2.run({}, fail_at="b") if False else None  # b not a step; use action failure instead
    # 用真实动作抛错触发失败，再验证回滚失败凭证
    def bad_action(c):
        raise RuntimeError("action failed")
    w3 = wf.Workflow("badaction")
    w3.add("a", lambda c: c.update({"x": 1}), bad_comp)
    w3.add("b", bad_action)
    r3 = w3.run({})
    assert r3.success is False
    assert "rollback_failed" in [x.status for x in r3.receipts]
    assert wf.verify(r3) is True
    print("    [INFO] rollback_failed status recorded & chain valid")


def test_replay_and_serialization() -> None:
    w = wf.demo_workflow()
    r = w.run({})
    assert wf.replay(w, r) is True
    again = wf.WorkflowResult.from_dict(r.to_dict())
    assert again.commitment() == r.commitment()
    assert wf.verify(again) is True
    print("    [INFO] replay + json roundtrip consistent")


def test_commitment_binds_context() -> None:
    r1 = wf.demo_workflow().run({})
    r2 = wf.demo_workflow().run({"pre": "x"})
    assert r1.commitment() != r2.commitment()
    print("    [INFO] different initial context -> different commitment")


def main() -> int:
    tests = [
        test_success_chain,
        test_fail_rollback_atomic,
        test_tamper_status_detected,
        test_tamper_payload_detected,
        test_tamper_prev_hash_detected,
        test_delete_receipt_detected,
        test_duplicate_id_and_unknown_fail,
        test_no_compensation_and_failed_compensation,
        test_replay_and_serialization,
        test_commitment_binds_context,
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
        print(f"[FAIL] axima-workflow: {failures} failed")
        return 1
    print("[PASS] axima-workflow all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
