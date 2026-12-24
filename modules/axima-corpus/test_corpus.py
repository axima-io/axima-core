"""统一测试入口 / Unified test entry point.

运行全部测试，全部通过则打印 ``[PASS] axima-corpus all tests passed``。

语料为真实文本（corpus.json），纯标准库。
"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from corpus import Case, Corpus, Score, compare, evaluate, fidelity

CORPUS = os.path.join(HERE, "corpus.json")


def _load() -> Corpus:
    return Corpus.load(CORPUS)


def _topk(texts, budget):
    return sorted(texts, key=lambda t: -len(t))[:budget]


def _first(texts, budget):
    return list(texts[:budget])


def test_real_corpus_load() -> None:
    c = _load()
    assert set(c.cases) == {"tech_doc", "dialogue", "code", "chinese"}
    assert c.fingerprint == _load().fingerprint
    print(f"    [INFO] 4 cases, fingerprint {c.fingerprint[:12]}")


def test_case_fingerprint_order_independent() -> None:
    a = Case("x", ["a b", "c d"])
    b = Case("x", ["c d", "a b"])
    assert a.fingerprint == b.fingerprint


def test_unknown_case() -> None:
    try:
        _load().get("missing")
        raise AssertionError("expected KeyError")
    except KeyError:
        pass


def test_fidelity_same_definition() -> None:
    original = ["alpha beta", "gamma delta"]
    assert abs(fidelity(original, original) - 1.0) < 1e-9
    assert fidelity(original, []) == 0.0


def test_cross_module_evaluation() -> None:
    scores = evaluate(_load(), {"topk": _topk, "first": _first}, budget=3)
    assert len(scores) == 8  # 4 cases × 2 modules
    assert all(isinstance(s, Score) for s in scores)
    assert all(0.0 <= s.fidelity <= 1.0 for s in scores)
    assert all(0.0 <= s.reduction <= 1.0 for s in scores)


def test_compare_sorted_by_fidelity() -> None:
    scores = evaluate(_load(), {"topk": _topk, "first": _first}, budget=3)
    rows = compare(scores, "tech_doc")
    assert len(rows) == 2
    assert rows[0]["fidelity"] >= rows[1]["fidelity"]


def test_budget_respected() -> None:
    scores = evaluate(_load(), {"topk": _topk}, budget=2)
    assert all(s.kept == 2 for s in scores)


def test_deterministic() -> None:
    c = _load()
    assert evaluate(c, {"topk": _topk}, 3)[0].to_dict() == evaluate(c, {"topk": _topk}, 3)[0].to_dict()


def test_reverse_changed_corpus_changes_fingerprint() -> None:
    """反向验证：改语料内容 → 指纹变 / Changed corpus changes fingerprint."""
    c = _load()
    original_fp = c.fingerprint
    c.cases["tech_doc"].texts.append("额外一句")
    assert c.fingerprint != original_fp


def main() -> int:
    tests = [
        test_real_corpus_load,
        test_case_fingerprint_order_independent,
        test_unknown_case,
        test_fidelity_same_definition,
        test_cross_module_evaluation,
        test_compare_sorted_by_fidelity,
        test_budget_respected,
        test_deterministic,
        test_reverse_changed_corpus_changes_fingerprint,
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
        print(f"[FAIL] axima-corpus: {failures} failed")
        return 1
    print("[PASS] axima-corpus all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
