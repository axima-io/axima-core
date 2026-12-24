"""axima-verify 算法测试：通用差分引擎 + Flux 真实分歧 + 反向篡改验证。"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import verify as vf


def test_generic_equal() -> None:
    a = {"x": [1, 2], "n": 3}
    r = vf.verify_equivalence("same", {"in": 1}, a, dict(a))
    assert r.equivalent is True and r.agreement == 1.0 and vf.verify(r)
    print("    [INFO] identical outputs -> equivalent=True, agreement=1.0")


def test_generic_distinguishes_punctuation() -> None:
    a = {"s": "最终定案"}
    b = {"s": "最终定案。"}
    r = vf.verify_equivalence("punct", {"in": 1}, a, b, ["s"])
    assert r.exact_equal == 0 and r.punctuation_only == 1 and r.mismatch == 0
    assert r.equivalent is False  # 严格一致不成立，但非实质分歧
    print("    [INFO] punctuation_only=1, mismatch=0")


def test_generic_mismatch() -> None:
    a = {"s": "保留A"}
    b = {"s": "保留B"}
    r = vf.verify_equivalence("mismatch", {"in": 1}, a, b, ["s"])
    assert r.mismatch == 1 and r.equivalent is False and vf.verify(r)
    print("    [INFO] real mismatch detected")


def test_flux_real_divergence() -> None:
    """真实用例：Rust 核心 vs Python fallback 声称『核心算法一致』，实测存在实质分歧。"""
    r = vf.flux_snapshot_report()
    assert vf.verify(r) is True
    assert r.mismatch >= 3  # todos / facts / dropped_count 等实质分歧
    assert r.equivalent is False
    fields = {x.field: x.status for x in r.items}
    assert fields["todos"] == "mismatch"
    assert fields["facts"] == "mismatch"
    assert fields["dropped_count"] == "mismatch"
    print(f"    [INFO] Flux real: agreement={r.agreement}, punctuation_only={r.punctuation_only}, "
          f"mismatch={r.mismatch}, commitment={r.commitment[:16]}")


def test_tamper_detected() -> None:
    r = vf.flux_snapshot_report()
    bad = vf.tamper(r, 0, "FABRICATED")
    assert vf.verify(bad) is False
    assert vf.verify(r) is True
    print("    [INFO] tampered diff value -> verify=False")


def test_tamper_output_detected() -> None:
    r = vf.flux_snapshot_report()
    fake_b = dict(r.items and {x.field: x.b for x in r.items})
    fake_b["dropped_count"] = 999
    bad = vf.tamper_output(r, fake_b)
    assert vf.verify(bad) is False
    print("    [INFO] replaced implementation output -> verify=False")


def test_live_double_implementation() -> None:
    """若提供真实双实现路径则实时跑；否则用快照自检（独立可用，不跳过）。"""
    env_py = os.environ.get("AXIMA_FLUX_PY")
    env_rs = os.environ.get("AXIMA_FLUX_RUST_CLI")
    if env_py and env_rs:
        r = vf.run_live(env_rs, env_py, vf.load_snapshot()["corpus"])
        print(f"    [INFO] LIVE double implementation: agreement={r.agreement}, mismatch={r.mismatch}")
    else:
        r = vf.flux_snapshot_report()
        print(f"    [INFO] snapshot mode (set AXIMA_FLUX_PY/RUST_CLI for live): commitment={r.commitment[:16]}")
    assert vf.verify(r) is True
    assert vf.report_table(r).startswith("| 字段 |")


def main() -> int:
    tests = [
        test_generic_equal,
        test_generic_distinguishes_punctuation,
        test_generic_mismatch,
        test_flux_real_divergence,
        test_tamper_detected,
        test_tamper_output_detected,
        test_live_double_implementation,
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
        print(f"[FAIL] axima-verify: {failures} failed")
        return 1
    print("[PASS] axima-verify all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
