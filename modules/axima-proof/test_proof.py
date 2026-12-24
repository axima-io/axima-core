"""统一测试入口 / Unified test entry point.

运行 axima-proof 全部测试，全部通过则打印
``[PASS] axima-proof all tests passed``。

数字由本模块的 measure_fn 真实计算，不接受自报；语料为固定真实语料。
纯标准库 / Standard library only.
"""

from __future__ import annotations

import inspect
import os
import sys
import traceback
from dataclasses import replace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from proof import (
    ProofChain,
    commit_metrics,
    fingerprint_algorithm,
    fingerprint_corpus,
    measure_and_commit,
    verify_evidence,
)

HERE = os.path.dirname(os.path.abspath(__file__))
REAL_CORPUS = os.path.join(HERE, "corpus.txt")


def _load_corpus() -> list:
    with open(REAL_CORPUS, "r", encoding="utf-8") as handle:
        return [line.strip() for line in handle if line.strip()]


def _measure(texts: list) -> dict:
    """真实测量函数：按信息单元覆盖算 fidelity（与 benchmark 同定义）。"""
    units = lambda text: {w for w in __import__("re").findall(r"[a-z0-9]+|[一-鿿]", text.lower())}
    kept = texts[:4]
    kept_units: set = set()
    for text in kept:
        kept_units |= units(text)
    scores = []
    for text in texts:
        u = units(text)
        scores.append(len(u & kept_units) / len(u) if u else 1.0)
    return {"fidelity": round(sum(scores) / len(scores), 6) if scores else 0.0}


def test_corpus_fingerprint_deterministic() -> None:
    texts = _load_corpus()
    first = fingerprint_corpus(texts)
    assert first == fingerprint_corpus(texts)
    assert first == fingerprint_corpus(list(reversed(texts))), "语料指纹应与顺序无关"
    assert len(first) == 64


def test_algorithm_fingerprint() -> None:
    a = fingerprint_algorithm("top-k", "1.0")
    b = fingerprint_algorithm("top-k", "1.1")
    assert a != b
    assert len(a) == 64


def test_no_self_reported_parameter() -> None:
    """measure_and_commit 不接受外部注入指标数字 / No injected metrics."""
    params = set(inspect.signature(measure_and_commit).parameters)
    assert "metrics" not in params


def test_measure_and_verify_ok() -> None:
    texts = _load_corpus()
    evidence = measure_and_commit(texts, "top-k", "1.0", _measure)
    assert verify_evidence(evidence, texts, _measure)
    print(f"    [INFO] corpus_fp={evidence.corpus_fp[:12]}... fidelity={evidence.metrics['fidelity']}")


def test_fake_measure_fn_detected() -> None:
    """反向验证：作弊者用假 measure_fn 生成的证据必须验不过。

    A forged evidence produced by a fake measure_fn (returning 0.99) must fail
    verification even if it claims the same algorithm name/version.
    """
    texts = _load_corpus()

    def honest(ts):
        return {"fidelity": 0.64}

    def cheating(ts):
        return {"fidelity": 0.99}

    forged = measure_and_commit(texts, "top-k", "1.0", cheating)
    # 验证时用的是诚实函数 → 源码指纹不符 → 必须失败
    assert not verify_evidence(forged, texts, honest)
    # 用作弊函数自己验证能通过（说明它只绑定了自身实现，不是全局可信）
    assert verify_evidence(forged, texts, cheating)


def test_tampered_metric_detected() -> None:
    """反向验证：篡改指标值必须验不过 / Tampered metric must fail."""
    texts = _load_corpus()
    evidence = measure_and_commit(texts, "top-k", "1.0", _measure)
    forged = replace(evidence, metrics={"fidelity": 0.99})
    assert not verify_evidence(forged, texts, _measure)


def test_tampered_corpus_detected() -> None:
    """反向验证：换语料必须验不过 / Different corpus must fail."""
    texts = _load_corpus()
    evidence = measure_and_commit(texts, "top-k", "1.0", _measure)
    assert not verify_evidence(evidence, texts + ["额外一行"], _measure)


def test_tampered_chain_hash_detected() -> None:
    """反向验证：改链哈希必须验不过 / Tampered chain hash must fail."""
    texts = _load_corpus()
    evidence = measure_and_commit(texts, "top-k", "1.0", _measure)
    forged = replace(evidence, chain_hash="0" * 64)
    assert not verify_evidence(forged, texts, _measure)


def test_chain_links_and_verify() -> None:
    texts = _load_corpus()
    chain = ProofChain()
    first = chain.append(texts, "top-k", "1.0", _measure)
    second = chain.append(texts, "bm25", "1.0", _measure)
    assert second.previous == first.chain_hash
    assert chain.verify(texts, _measure)


def test_chain_tamper_detected() -> None:
    """反向验证：改链中任一条必须整链验不过 / Any edit breaks the chain."""
    texts = _load_corpus()
    chain = ProofChain()
    chain.append(texts, "top-k", "1.0", _measure)
    chain.append(texts, "bm25", "1.0", _measure)
    chain.items[0] = replace(chain.items[0], metrics={"fidelity": 0.99})
    assert not chain.verify(texts, _measure)


def test_empty_chain_fails() -> None:
    assert ProofChain().verify(_load_corpus(), _measure) is False


def test_commitment_binding() -> None:
    """同一语料同算法不同指标 → 不同承诺 / Same corpus+algo, diff metrics → diff commitment."""
    fp_c = fingerprint_corpus(_load_corpus())
    fp_a = fingerprint_algorithm("top-k", "1.0")
    a = commit_metrics(fp_c, fp_a, {"fidelity": 0.6})
    b = commit_metrics(fp_c, fp_a, {"fidelity": 0.61})
    assert a != b


def main() -> int:
    tests = [
        test_corpus_fingerprint_deterministic,
        test_algorithm_fingerprint,
        test_no_self_reported_parameter,
        test_measure_and_verify_ok,
        test_fake_measure_fn_detected,
        test_tampered_metric_detected,
        test_tampered_corpus_detected,
        test_tampered_chain_hash_detected,
        test_chain_links_and_verify,
        test_chain_tamper_detected,
        test_empty_chain_fails,
        test_commitment_binding,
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
        print(f"[FAIL] axima-proof: {failures} test(s) failed")
        return 1
    print("[PASS] axima-proof all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
