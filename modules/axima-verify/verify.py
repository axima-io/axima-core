"""跨实现等价性差分验证 / Cross-implementation equivalence differential testing.

很多技术系列会声明「A 实现与 B 实现核心算法一致 / 对齐」（如 Rust 核心 +
Python fallback）。本模块把这类声明变成**可证伪、可复算、防篡改**的差分实验：
固定真实输入 → 跑两个实现 → 逐字段差分 → 诚实报告一致率与真实分歧 →
整轮 hash 承诺 + 反向验证（篡改任一输出即检出）。

通用引擎，不绑定任何特定算法：只要两个实现接受同一输入、吐出同结构 dict，
即可用 diff_outputs / verify_equivalence 验证其「一致」声明是否成立。
内置 Flux（axima-agent-flux Rust 核心 vs py_compress.py）真实差分用例。

纯标准库 / Standard library only.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import re
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Sequence

VERSION = "1.0"
_PUNCT = re.compile(r"[。.!！?？,，;；\s]+")


def _sha(obj: Any) -> str:
    canonical = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def normalize(s: str) -> str:
    """去句末标点与空白，用于把「纯标点差异」与「实质分歧」分开。"""
    return _PUNCT.sub("", s)


@dataclass
class DiffItem:
    """单字段差分结果 / One field-level diff."""

    field: str
    a: Any
    b: Any
    status: str  # equal | punctuation_only | mismatch

    def to_dict(self) -> dict:
        return {"field": self.field, "a": self.a, "b": self.b, "status": self.status}


def _norm_value(v: Any) -> Any:
    if isinstance(v, str):
        return normalize(v)
    if isinstance(v, list):
        return [_norm_value(x) for x in v]
    return v


def diff_outputs(a: Dict[str, Any], b: Dict[str, Any], fields: Sequence[str]) -> List[DiffItem]:
    """逐字段对比两个实现输出，区分「相等 / 仅标点差异 / 实质分歧」。"""
    items: List[DiffItem] = []
    for key in fields:
        va, vb = a.get(key), b.get(key)
        if va == vb:
            status = "equal"
        elif _norm_value(va) == _norm_value(vb):
            status = "punctuation_only"
        else:
            status = "mismatch"
        items.append(DiffItem(key, va, vb, status))
    return items


@dataclass
class EquivalenceReport:
    """一次等价性验证的完整报告（带承诺）/ Full report with commitment."""

    name: str
    corpus_fp: str
    input_fp: str
    a_fp: str
    b_fp: str
    fields: List[str]
    items: List[DiffItem]
    commitment: str

    @property
    def exact_equal(self) -> int:
        return sum(1 for x in self.items if x.status == "equal")

    @property
    def punctuation_only(self) -> int:
        return sum(1 for x in self.items if x.status == "punctuation_only")

    @property
    def mismatch(self) -> int:
        return sum(1 for x in self.items if x.status == "mismatch")

    @property
    def agreement(self) -> float:
        """严格一致率（仅 equal 计数）/ Strict agreement (equal only)."""
        return self.exact_equal / len(self.items) if self.items else 0.0

    @property
    def equivalent(self) -> bool:
        """「核心算法一致」声明是否严格成立。"""
        return self.mismatch == 0 and self.punctuation_only == 0

    def to_dict(self) -> dict:
        return {
            "name": self.name, "corpus_fp": self.corpus_fp, "input_fp": self.input_fp,
            "a_fp": self.a_fp, "b_fp": self.b_fp, "fields": list(self.fields),
            "items": [x.to_dict() for x in self.items],
            "exact_equal": self.exact_equal, "punctuation_only": self.punctuation_only,
            "mismatch": self.mismatch, "agreement": round(self.agreement, 6),
            "equivalent": self.equivalent, "commitment": self.commitment,
        }

    def verify(self) -> bool:
        return self.commitment == compute_commitment(self)


def compute_commitment(report: EquivalenceReport) -> str:
    """绑定输入 + 双实现输出 + 差分结果的规范化 hash。"""
    return _sha({
        "name": report.name, "corpus_fp": report.corpus_fp,
        "input_fp": report.input_fp, "a_fp": report.a_fp, "b_fp": report.b_fp,
        "fields": list(report.fields),
        "items": [x.to_dict() for x in report.items],
    })


def verify(report: EquivalenceReport) -> bool:
    return report.verify()


def verify_equivalence(
    name: str,
    input_data: Any,
    out_a: Dict[str, Any],
    out_b: Dict[str, Any],
    fields: Optional[Sequence[str]] = None,
) -> EquivalenceReport:
    """通用入口：给定同一输入的两个实现输出，产出带承诺的等价性报告。"""
    fields = list(fields) if fields is not None else sorted(set(out_a) & set(out_b))
    items = diff_outputs(out_a, out_b, fields)
    r = EquivalenceReport(
        name=name,
        corpus_fp=_sha(input_data),
        input_fp=_sha(input_data),
        a_fp=_sha(out_a),
        b_fp=_sha(out_b),
        fields=fields,
        items=items,
        commitment="",
    )
    r.commitment = compute_commitment(r)
    return r


def tamper(report: EquivalenceReport, index: int, new_value: Any) -> EquivalenceReport:
    """反向验证用：改某条差分值但保留原承诺，verify 必失败。"""
    bad = copy.deepcopy(report)
    bad.items[index].b = new_value
    return bad


def tamper_output(report: EquivalenceReport, new_out_b: Dict[str, Any]) -> EquivalenceReport:
    """反向验证用：替换 B 实现输出重算差分，但保留原承诺。"""
    bad = verify_equivalence(report.name, {"fp": report.input_fp}, _reconstruct(report, "a"), new_out_b, report.fields)
    bad.commitment = report.commitment
    return bad


def _reconstruct(report: EquivalenceReport, side: str) -> dict:
    return {x.field: (x.a if side == "a" else x.b) for x in report.items}


# ---------------------------------------------------------------------------
# Flux 真实用例：axima-agent-flux 的 Rust 核心 vs Python fallback
# ---------------------------------------------------------------------------
FLUX_FIELDS = ["decisions", "todos", "facts", "dropped_count", "compression_ratio"]


def load_snapshot(path: Optional[str] = None) -> dict:
    """加载真实采集的 Flux 双实现输出快照。"""
    path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "flux_snapshot.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def flux_snapshot_report(snapshot_path: Optional[str] = None) -> EquivalenceReport:
    """基于真实采集快照产出差分报告（独立 clone 可复算，不依赖 Rust 编译环境）。"""
    snap = load_snapshot(snapshot_path)
    return verify_equivalence(
        "axima-flux: Rust core vs Python fallback",
        {"corpus": snap["corpus"], "max_sentences": snap["max_sentences"]},
        snap["python"], snap["rust"], FLUX_FIELDS,
    )


def run_live(
    rust_cli: str,
    python_module: str,
    corpus: Sequence[dict],
    max_sentences: int = 12,
) -> EquivalenceReport:
    """真实调用 Rust CLI 与 Python 模块跑差分（需要用户提供两实现路径）。"""
    import importlib.util
    import subprocess

    spec = importlib.util.spec_from_file_location("_axima_verify_py_impl", python_module)
    py = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(py)
    out_a = py.compress(list(corpus), max_sentences)

    payload = json.dumps({"messages": list(corpus), "max_sentences": max_sentences}, ensure_ascii=False)
    proc = subprocess.run([rust_cli], input=payload.encode("utf-8"), capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError(f"rust cli failed: {proc.stderr.decode('utf-8', 'replace')}")
    out_b = json.loads(proc.stdout.decode("utf-8"))
    return verify_equivalence(
        "axima-flux live: Python fallback vs Rust core",
        {"corpus": list(corpus), "max_sentences": max_sentences},
        out_a, out_b, FLUX_FIELDS,
    )


def report_table(report: EquivalenceReport) -> str:
    lines = ["| 字段 | 状态 | Python(fallback) | Rust(核心) |",
             "| --- | --- | --- | --- |"]
    for x in report.items:
        a = json.dumps(x.a, ensure_ascii=False) if isinstance(x.a, (list, dict)) else str(x.a)
        b = json.dumps(x.b, ensure_ascii=False) if isinstance(x.b, (list, dict)) else str(x.b)
        a, b = a.replace("|", "\\|"), b.replace("|", "\\|")
        lines.append(f"| {x.field} | {x.status} | {a[:120]} | {b[:120]} |")
    return "\n".join(lines)
