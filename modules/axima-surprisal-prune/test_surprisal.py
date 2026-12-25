"""统一测试入口 / Unified test entry point for axima-surprisal-prune。纯标准库。"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from surprisal import SurprisalPruner, is_protected_token, tokenize

CORPUS = [
    "The system status is normal and everything runs smoothly.",
    "Everything runs normally with normal operations.",
    "System status normal and completely smooth.",
    "The cache is warm and latency is low.",
]


def test_tokenize_handles_paths_numbers_cjk() -> None:
    toks = tokenize("open src/app.py with timeout=30 and 中文测试")
    assert "src/app.py" in toks
    assert "timeout" in toks or any("timeout" in t for t in toks)
    assert "中" in toks and "文" in toks
    assert tokenize("") == []


def test_protected_token_rules() -> None:
    assert is_protected_token("config/prod.yaml")
    assert is_protected_token("timeout_ms")
    assert is_protected_token("4500")
    assert is_protected_token("9f8e7d6c5b4a")
    assert not is_protected_token("normal")


def test_protection_keeps_critical_tokens_at_low_ratio() -> None:
    pruner = SurprisalPruner().fit(CORPUS)
    text = (
        "The system is normal and status is fine and smooth. "
        "Read src/engine/compress.py and set timeout_ms 4000."
    )
    res = pruner.prune(text, keep_ratio=0.2)
    assert "src/engine/compress.py" in res["text"]
    assert "4000" in res["text"]
    assert res["kept_tokens"] < res["original_tokens"]
    assert res["kept_tokens"] >= res["protected_tokens"]
    print(f"    [INFO] keep_ratio=0.2: tokens {res['original_tokens']} -> {res['kept_tokens']}, text={res['text']!r}")


def test_budget_exceeded_reported_when_protection_exceeds_budget() -> None:
    pruner = SurprisalPruner().fit(CORPUS)
    text = "123 456 789 /a/b.py 100_200"
    res = pruner.prune(text, keep_ratio=0.1)
    assert res["budget_exceeded"] is True
    assert res["kept_tokens"] == res["original_tokens"]
    assert "123" in res["text"] and "/a/b.py" in res["text"]


def test_query_awareness_retains_query_terms() -> None:
    pruner = SurprisalPruner().fit(CORPUS)
    text = "alpha beta gamma delta timeout epsilon zeta eta theta"
    res_plain = pruner.prune(text, keep_ratio=0.3, query="timeout")
    assert "timeout" in res_plain["text"]
    res_q = pruner.prune(text, keep_ratio=0.2, query="timeout")
    assert "timeout" in res_q["text"]


def test_deterministic_and_order_preserved() -> None:
    pruner = SurprisalPruner().fit(CORPUS)
    text = "alpha beta gamma delta epsilon zeta eta theta iota kappa"
    r1 = pruner.prune(text, keep_ratio=0.5)
    r2 = pruner.prune(text, keep_ratio=0.5)
    assert r1 == r2
    positions = [text.index(tok) for tok in r1["text"].split() if tok in text]
    assert positions == sorted(positions)


def test_keep_ratio_validation_and_empty() -> None:
    pruner = SurprisalPruner().fit(CORPUS)
    for bad in (-0.1, 1.5):
        try:
            pruner.prune("hello world", keep_ratio=bad)
        except ValueError:
            continue
        raise AssertionError("expected ValueError")
    res = pruner.prune("", keep_ratio=0.5)
    assert res["original_tokens"] == 0 and res["text"] == ""


def test_keep_all_equals_near_original() -> None:
    pruner = SurprisalPruner().fit(CORPUS)
    text = "alpha beta gamma delta"
    res = pruner.prune(text, keep_ratio=1.0)
    assert res["kept_tokens"] == res["original_tokens"]
    assert res["compression_ratio"] == 1.0


def main() -> int:
    tests = [
        test_tokenize_handles_paths_numbers_cjk,
        test_protected_token_rules,
        test_protection_keeps_critical_tokens_at_low_ratio,
        test_budget_exceeded_reported_when_protection_exceeds_budget,
        test_query_awareness_retains_query_terms,
        test_deterministic_and_order_preserved,
        test_keep_ratio_validation_and_empty,
        test_keep_all_equals_near_original,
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
        print(f"[FAIL] axima-surprisal-prune: {failures} failed")
        return 1
    print("[PASS] axima-surprisal-prune all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
