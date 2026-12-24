"""axima-suite 算法测试：真实跑全模块 + 反向验证承诺不可篡改。"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import suite

PARENT = os.path.dirname(HERE)


def _run():
    return suite.run_suite(PARENT, suite.DEFAULT_CORPUS, [2, 3, 4])


def test_fidelity_definition() -> None:
    # 与 benchmark/corpus 同口径：全保留 = 1.0，全丢 = 0.0
    assert abs(suite.fidelity(DEFAULT, DEFAULT) - 1.0) < 1e-9
    assert abs(suite.fidelity(DEFAULT, []) - 0.0) < 1e-9
    kept = [DEFAULT[0]]
    f = suite.fidelity(DEFAULT, kept)
    assert 0.0 < f < 1.0
    print(f"    [INFO] fidelity single-kept = {f:.6f}")


DEFAULT = suite.DEFAULT_CORPUS


def test_corpus_fingerprint_order_independent() -> None:
    a = suite.corpus_fingerprint(DEFAULT)
    b = suite.corpus_fingerprint(list(reversed(DEFAULT)))
    assert a == b
    c = suite.corpus_fingerprint(DEFAULT + ["多一句"])
    assert c != a
    print(f"    [INFO] corpus_fp = {a[:16]}")


def test_runs_all_modules_deterministic() -> None:
    r = _run()
    mods = set(x.module for x in r.results)
    assert mods == {"compress", "quality", "hierarchical", "code", "doc", "data", "reversible"}
    assert len(r.results) == 21  # 7 模块 × 3 budget
    assert all(x.deterministic for x in r.results)
    assert suite.verify(r)
    print(f"    [INFO] {len(mods)} modules / {len(r.results)} results, commitment={r.commitment[:16]}")


def test_structure_tracks_verified() -> None:
    r = _run()
    structs = [x for x in r.results if x.module in ("code", "doc", "data", "reversible")]
    assert all(x.metrics.get("verified") is True for x in structs)
    # 无损轨逐字还原
    assert all(x.score == 1.0 for x in r.results if x.track == "lossless")
    # 结构轨分数=1 代表符号/标题/类型全保真
    assert all(x.score == 1.0 for x in structs)
    print("    [INFO] code/doc/data/reversible all verified (score=1.0)")


def test_tamper_score_detected() -> None:
    """反向验证：篡改任一结果分数，承诺验不过。"""
    r = _run()
    bad = suite.tamper(r, "quality", 3, 0.99)
    assert bad.verify() is False
    assert suite.verify(bad) is False
    assert r.verify() is True
    print("    [INFO] tampered score -> verify=False (original still True)")


def test_tamper_corpus_fp_detected() -> None:
    """反向验证：改语料指纹，承诺验不过。"""
    r = _run()
    import copy
    bad = copy.deepcopy(r)
    bad.corpus_fp = "0" * 64
    assert bad.verify() is False
    print("    [INFO] tampered corpus_fp -> verify=False")


def test_reproducible() -> None:
    """同一语料/预算重跑，承诺一致。"""
    r = _run()
    again = suite.reproduce(r, PARENT)
    assert again.commitment == r.commitment
    assert suite.verify(again)
    print(f"    [INFO] reproduced commitment = {again.commitment[:16]}")


def test_changed_corpus_changes_commitment() -> None:
    """换语料 → 承诺不同（基准绑定语料）。"""
    r = _run()
    other = suite.run_suite(PARENT, DEFAULT + ["额外一句真实句子"], [2, 3, 4])
    assert other.commitment != r.commitment
    print("    [INFO] changed corpus -> different commitment")


def test_score_kinds_explicit() -> None:
    """每条结果标注口径，跨口径不混排。"""
    r = _run()
    kinds = {}
    for x in r.results:
        kinds.setdefault(x.track, set()).add(x.score_kind)
    assert kinds == {
        "text": {"unit-fidelity"},
        "structure": {"symbol-retention", "heading-retention", "type-fidelity"},
        "lossless": {"exact-roundtrip"},
    }
    table = suite.compare_table(r)
    assert "| 口径 |" in table and "symbol-retention" in table and "unit-fidelity" in table
    print("    [INFO] score kinds explicit per track")


def main() -> int:
    tests = [
        test_fidelity_definition,
        test_corpus_fingerprint_order_independent,
        test_runs_all_modules_deterministic,
        test_structure_tracks_verified,
        test_tamper_score_detected,
        test_tamper_corpus_fp_detected,
        test_reproducible,
        test_changed_corpus_changes_commitment,
        test_score_kinds_explicit,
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
        print(f"[FAIL] axima-suite: {failures} failed")
        return 1
    print("[PASS] axima-suite all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
