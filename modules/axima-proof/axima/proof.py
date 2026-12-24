"""可验证证据链 / Verifiable evidence chain.

把「保真率」这类数字变成可独立复算、防篡改的证据：证据由基准自己调用测量
函数生成（不接受外部自报数字），并用 hash 承诺把语料指纹、算法指纹、指标
绑定；多条证据串成 Merkle 链，改任何一条都会被检出。

Turns a number like "fidelity" into independently recomputable, tamper-evident
evidence: metrics are computed by calling the measure function here (no
self-reported numbers), bound to corpus/algorithm fingerprints via hash
commitment, and chained so any edit is detected.

纯标准库 / Standard library only.
"""

from __future__ import annotations

import hashlib
import inspect
import json
from dataclasses import asdict, dataclass, replace
from typing import Any, Callable, Dict, List, Sequence

MeasureFn = Callable[[Sequence[str]], Dict[str, float]]


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _canonical(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def fingerprint_corpus(texts: Sequence[str]) -> str:
    """语料指纹：排序后拼接再 hash，保证顺序无关 / Order-independent corpus hash."""
    return _sha256(_canonical(sorted(texts)))


def fingerprint_algorithm(name: str, version: str, measure_fn: MeasureFn | None = None) -> str:
    """算法指纹：绑定实现源码，杜绝「换个假 measure_fn 也算通过」。

    Algorithm fingerprint binds the measure function's source hash, so a
    cheating measure_fn with a different implementation cannot pass.
    """
    payload = {"name": name, "version": version}
    if measure_fn is not None:
        try:
            payload["source"] = inspect.getsource(measure_fn)
        except (OSError, TypeError):
            payload["source"] = repr(measure_fn)
    return _sha256(_canonical(payload))


def _measure_source_hash(measure_fn: MeasureFn) -> str:
    """测量函数源码 hash / Source hash of the measure function."""
    try:
        source = inspect.getsource(measure_fn)
    except (OSError, TypeError):
        source = repr(measure_fn)
    return _sha256(source)


def commit_metrics(
    corpus_fp: str,
    algorithm_fp: str,
    metrics: Dict[str, float],
    source_fp: str = "",
) -> str:
    """指标承诺：把语料/算法指纹、测量源码指纹与指标值绑定。"""
    rounded = {key: round(float(value), 6) for key, value in metrics.items()}
    return _sha256(_canonical({
        "corpus": corpus_fp,
        "algorithm": algorithm_fp,
        "source": source_fp,
        "metrics": rounded,
    }))


@dataclass
class Evidence:
    """一条证据 / One piece of evidence."""

    corpus_fp: str
    algorithm: str
    algorithm_version: str
    algorithm_fp: str
    metrics: Dict[str, float]
    commitment: str
    previous: str
    chain_hash: str
    source_fp: str = ""  # 测量函数源码指纹（防假 measure_fn）

    def to_dict(self) -> Dict[str, Any]:
        """转为字典 / Convert to a dict."""
        return asdict(self)


def _chain_hash(commitment: str, previous: str) -> str:
    return _sha256(previous + "|" + commitment)


def measure_and_commit(
    corpus_texts: Sequence[str],
    algorithm: str,
    version: str,
    measure_fn: MeasureFn,
    previous: str = "",
) -> Evidence:
    """测量并生成证据：数字由本模块的 measure_fn 算出，杜绝自报。

    Measure and commit: numbers are computed here via ``measure_fn`` — callers
    cannot inject their own figures.
    """
    metrics = measure_fn(list(corpus_texts))
    corpus_fp = fingerprint_corpus(corpus_texts)
    algorithm_fp = fingerprint_algorithm(algorithm, version, measure_fn)
    source_fp = _measure_source_hash(measure_fn)
    commitment = commit_metrics(corpus_fp, algorithm_fp, metrics, source_fp)
    return Evidence(
        corpus_fp=corpus_fp,
        algorithm=algorithm,
        algorithm_version=version,
        algorithm_fp=algorithm_fp,
        metrics=metrics,
        commitment=commitment,
        previous=previous,
        chain_hash=_chain_hash(commitment, previous),
        source_fp=source_fp,
    )


def verify_evidence(
    evidence: Evidence,
    corpus_texts: Sequence[str],
    measure_fn: MeasureFn,
) -> bool:
    """独立复算验证：重算语料指纹、指标、承诺、链哈希，任一不符即失败。

    Independently recompute corpus fingerprint, metrics, commitment and chain
    hash; any mismatch fails verification.
    """
    if fingerprint_corpus(corpus_texts) != evidence.corpus_fp:
        return False
    if fingerprint_algorithm(evidence.algorithm, evidence.algorithm_version, measure_fn) != evidence.algorithm_fp:
        return False
    if _measure_source_hash(measure_fn) != evidence.source_fp:
        return False
    recomputed = measure_fn(list(corpus_texts))
    if {k: round(float(v), 6) for k, v in recomputed.items()} != {
        k: round(float(v), 6) for k, v in evidence.metrics.items()
    }:
        return False
    if commit_metrics(evidence.corpus_fp, evidence.algorithm_fp, evidence.metrics, evidence.source_fp) != evidence.commitment:
        return False
    if _chain_hash(evidence.commitment, evidence.previous) != evidence.chain_hash:
        return False
    return True


class ProofChain:
    """证据链 / A chain of evidence.

    每条新证据的 previous 指向上一条的 chain_hash，改任意一条都会断链。
    """

    def __init__(self) -> None:
        self.items: List[Evidence] = []

    @property
    def head(self) -> str:
        """链头哈希 / Head hash."""
        return self.items[-1].chain_hash if self.items else ""

    def append(
        self,
        corpus_texts: Sequence[str],
        algorithm: str,
        version: str,
        measure_fn: MeasureFn,
    ) -> Evidence:
        """追加一条证据 / Append evidence."""
        evidence = measure_and_commit(corpus_texts, algorithm, version, measure_fn, self.head)
        self.items.append(evidence)
        return evidence

    def verify(self, corpus_texts: Sequence[str], measure_fn: MeasureFn) -> bool:
        """验证整链 / Verify the whole chain."""
        if not self.items:
            return False
        previous = ""
        for evidence in self.items:
            if evidence.previous != previous:
                return False
            if not verify_evidence(evidence, corpus_texts, measure_fn):
                return False
            previous = evidence.chain_hash
        return True
