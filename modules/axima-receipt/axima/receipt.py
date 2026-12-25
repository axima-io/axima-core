# -*- coding: utf-8 -*-
"""axima-receipt · 统一可验证收据 / Unified verifiable receipt.

把 Axima 系列散落各处的「可验证」结果收成一张可携带、可独立复核的收据：
  - compression : 压缩输入/输出指纹与覆盖率数字（对齐 axima-compress）
  - certificate : 合规证书（对齐 axima-standard 的评分规范）
  - evidence    : 证据链（对齐 axima-proof 的 commitment / chain_hash 规则）
  - audit       : 审计事件链（对齐 axima-audit 的 event_hash 规则）
  - commitment  : 整张收据的 sha256 承诺，改任何字段都会被检出

纯标准库、零兄弟依赖：任何一方只需本文件即可复核收据。
Standard library only, zero sibling imports: anyone can verify with this file alone.
"""
from __future__ import annotations

import hashlib
import json
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence, Tuple

SCHEMA = "axima.receipt/1.0"
PRODUCER = {"name": "axima-receipt", "version": "0.1.0"}

# 与 axima-standard 的 ScoreSpec 默认阈值一致 / same thresholds as axima-standard
GRADES: Tuple[Tuple[float, str], ...] = ((0.9, "A"), (0.7, "B"), (0.5, "C"), (0.0, "D"))
DEFAULT_MIN_COVERAGE = 0.0


def canonical(obj: Any) -> str:
    """规范化 JSON：键排序、无多余空白、保留非 ASCII。"""
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def fingerprint_text(text: str) -> str:
    """文本指纹，与 axima-proof 的 _sha256 口径一致（utf-8 原文 sha256）。"""
    return sha256_hex(text)


def _round6(value: Any) -> float:
    return round(float(value), 6)


def grade_for(coverage: float) -> str:
    """按覆盖率给等级（A/B/C/D）。"""
    for threshold, label in GRADES:
        if coverage >= threshold:
            return label
    return "D"


def compute_coverage(kept: int, dropped: int) -> float:
    total = kept + dropped
    if total <= 0:
        return 0.0
    return round(kept / total, 6)


# ---------------------------------------------------------------------------
# 链规则（与 axima-proof / axima-audit 完全一致）
# ---------------------------------------------------------------------------

def evidence_commitment(item: Dict[str, Any]) -> str:
    metrics = {k: _round6(v) for k, v in (item.get("metrics") or {}).items()}
    return sha256_hex(canonical({
        "corpus": item.get("corpus_fp", ""),
        "algorithm": item.get("algorithm_fp", ""),
        "source": item.get("source_fp", ""),
        "metrics": metrics,
    }))


def evidence_chain_hash(commitment: str, previous: str) -> str:
    return sha256_hex(previous + "|" + commitment)


def audit_event_hash(ev: Dict[str, Any]) -> str:
    return sha256_hex(canonical({
        "seq": ev.get("seq"),
        "actor": ev.get("actor", ""),
        "action": ev.get("action", ""),
        "detail": ev.get("detail", ""),
        "timestamp": ev.get("timestamp", ""),
        "result": ev.get("result", "ok"),
        "previous": ev.get("previous", ""),
    }))


# ---------------------------------------------------------------------------
# 构建 / Build
# ---------------------------------------------------------------------------

def build_compression(engine: str, source_text: str, output_text: str,
                      kept: int, dropped: int, fidelity: Optional[float] = None) -> Dict[str, Any]:
    """由真实输入/输出文本生成 compression 段。"""
    comp: Dict[str, Any] = {
        "engine": engine,
        "source_sha256": fingerprint_text(source_text),
        "output_sha256": fingerprint_text(output_text),
        "source_chars": len(source_text),
        "output_chars": len(output_text),
        "kept": int(kept),
        "dropped": int(dropped),
        "coverage": compute_coverage(int(kept), int(dropped)),
    }
    if fidelity is not None:
        comp["fidelity"] = _round6(fidelity)
    return comp


def build_certificate(coverage: float, min_coverage: float = DEFAULT_MIN_COVERAGE) -> Dict[str, Any]:
    return {
        "grade": grade_for(coverage),
        "coverage": _round6(coverage),
        "min_coverage": _round6(min_coverage),
        "passed": coverage >= min_coverage,
    }


def build_receipt(compression: Dict[str, Any],
                  certificate: Optional[Dict[str, Any]] = None,
                  evidence: Optional[Sequence[Dict[str, Any]]] = None,
                  audit: Optional[Sequence[Dict[str, Any]]] = None,
                  created_at: Optional[str] = None,
                  producer: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """组装并签署一张收据（commitment 为整张收据的 sha256 承诺）。"""
    comp = dict(compression)
    if "coverage" not in comp and "kept" in comp and "dropped" in comp:
        comp["coverage"] = compute_coverage(int(comp["kept"]), int(comp["dropped"]))
    if certificate is None:
        certificate = build_certificate(float(comp.get("coverage", 0.0)))
    ev_items = [dict(x) for x in (evidence or [])]
    au_items = [dict(x) for x in (audit or [])]
    receipt: Dict[str, Any] = {
        "schema": SCHEMA,
        "created_at": created_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "producer": dict(producer or PRODUCER),
        "compression": comp,
        "certificate": certificate,
        "evidence": {"items": ev_items, "chain_head": ev_items[-1].get("chain_hash", "") if ev_items else ""},
        "audit": {"events": au_items, "head": au_items[-1].get("event_hash", "") if au_items else ""},
    }
    receipt["commitment"] = receipt_commitment(receipt)
    return receipt


def receipt_commitment(receipt: Dict[str, Any]) -> str:
    """整张收据的承诺：除 commitment 字段外全部内容的规范化 sha256。"""
    payload = {k: v for k, v in receipt.items() if k != "commitment"}
    return sha256_hex(canonical(payload))


# ---------------------------------------------------------------------------
# 验证 / Verify
# ---------------------------------------------------------------------------

@dataclass
class CheckItem:
    name: str
    ok: bool
    detail: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {"name": self.name, "ok": self.ok, "detail": self.detail}


@dataclass
class VerifyReport:
    checks: List[CheckItem] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return bool(self.checks) and all(c.ok for c in self.checks)

    @property
    def failed(self) -> List[CheckItem]:
        return [c for c in self.checks if not c.ok]

    def add(self, name: str, ok: bool, detail: str = "") -> None:
        self.checks.append(CheckItem(name, bool(ok), detail))

    def to_dict(self) -> Dict[str, Any]:
        return {"ok": self.ok, "checks": [c.to_dict() for c in self.checks],
                "failed": [c.name for c in self.failed]}


def _verify_evidence(items: Sequence[Dict[str, Any]], report: VerifyReport) -> None:
    previous = ""
    ok = True
    detail = "empty" if not items else "chain ok"
    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            ok, detail = False, "item %d is not an object" % idx
            break
        expected_commitment = evidence_commitment(item)
        if item.get("commitment") != expected_commitment:
            ok, detail = False, "item %d commitment mismatch" % idx
            break
        if item.get("previous", "") != previous:
            ok, detail = False, "item %d previous mismatch" % idx
            break
        if item.get("chain_hash") != evidence_chain_hash(expected_commitment, previous):
            ok, detail = False, "item %d chain_hash mismatch" % idx
            break
        previous = item["chain_hash"]
    report.add("evidence_chain", ok, detail)


def _verify_audit(events: Sequence[Dict[str, Any]], report: VerifyReport) -> None:
    previous = ""
    ok = True
    detail = "empty" if not events else "chain ok"
    for idx, ev in enumerate(events):
        if not isinstance(ev, dict):
            ok, detail = False, "event %d is not an object" % idx
            break
        if ev.get("seq") != idx + 1:
            ok, detail = False, "event %d seq mismatch" % idx
            break
        if ev.get("previous", "") != previous:
            ok, detail = False, "event %d previous mismatch" % idx
            break
        expected = audit_event_hash(ev)
        if ev.get("event_hash") != expected:
            ok, detail = False, "event %d event_hash mismatch" % idx
            break
        previous = expected
    report.add("audit_chain", ok, detail)


def verify_receipt(receipt: Dict[str, Any],
                   source_text: Optional[str] = None,
                   output_text: Optional[str] = None) -> VerifyReport:
    """独立复核一张收据；可选传入原始输入/输出文本以重算指纹与长度。"""
    report = VerifyReport()
    if not isinstance(receipt, dict):
        report.add("schema", False, "receipt must be a JSON object")
        return report

    report.add("schema", receipt.get("schema") == SCHEMA,
               "schema=%r" % (receipt.get("schema"),))

    expected = receipt_commitment(receipt)
    report.add("commitment", receipt.get("commitment") == expected,
               "ok" if receipt.get("commitment") == expected else "expected %s" % expected)

    comp = receipt.get("compression")
    if not isinstance(comp, dict):
        report.add("compression", False, "missing compression section")
        comp = {}
    else:
        try:
            kept, dropped = int(comp["kept"]), int(comp["dropped"])
            cov = compute_coverage(kept, dropped)
            report.add("coverage_formula", abs(float(comp.get("coverage", -1)) - cov) <= 1e-6,
                       "kept=%d dropped=%d -> %.6f" % (kept, dropped, cov))
        except (KeyError, TypeError, ValueError) as exc:
            report.add("coverage_formula", False, "bad compression numbers: %s" % exc)

        if source_text is not None:
            report.add("source_fingerprint",
                       comp.get("source_sha256") == fingerprint_text(source_text),
                       "sha256 mismatch" if comp.get("source_sha256") != fingerprint_text(source_text) else "ok")
            report.add("source_chars", comp.get("source_chars") == len(source_text),
                       "declared=%r actual=%d" % (comp.get("source_chars"), len(source_text)))
        if output_text is not None:
            report.add("output_fingerprint",
                       comp.get("output_sha256") == fingerprint_text(output_text),
                       "sha256 mismatch" if comp.get("output_sha256") != fingerprint_text(output_text) else "ok")
            report.add("output_chars", comp.get("output_chars") == len(output_text),
                       "declared=%r actual=%d" % (comp.get("output_chars"), len(output_text)))

    cert = receipt.get("certificate")
    if not isinstance(cert, dict):
        report.add("certificate", False, "missing certificate section")
    else:
        cov = float(cert.get("coverage", -1))
        report.add("certificate_grade", cert.get("grade") == grade_for(cov),
                   "coverage=%.6f -> %s" % (cov, grade_for(cov)))
        min_cov = float(cert.get("min_coverage", DEFAULT_MIN_COVERAGE))
        report.add("certificate_passed", bool(cert.get("passed")) == (cov >= min_cov),
                   "coverage=%.6f min=%.6f" % (cov, min_cov))
        if comp:
            report.add("certificate_matches_compression",
                       abs(cov - float(comp.get("coverage", -2))) <= 1e-6,
                       "cert=%.6f comp=%.6f" % (cov, float(comp.get("coverage", -2))))

    ev = receipt.get("evidence") or {}
    ev_items = ev.get("items") if isinstance(ev, dict) else None
    if not isinstance(ev_items, list):
        report.add("evidence_chain", False, "missing evidence.items")
    else:
        _verify_evidence(ev_items, report)
        head = ev.get("chain_head", "")
        actual_head = ev_items[-1].get("chain_hash", "") if ev_items else ""
        report.add("evidence_head", head == actual_head,
                   "head mismatch" if head != actual_head else "ok")

    au = receipt.get("audit") or {}
    au_items = au.get("events") if isinstance(au, dict) else None
    if not isinstance(au_items, list):
        report.add("audit_chain", False, "missing audit.events")
    else:
        _verify_audit(au_items, report)
        head = au.get("head", "")
        actual_head = au_items[-1].get("event_hash", "") if au_items else ""
        report.add("audit_head", head == actual_head,
                   "head mismatch" if head != actual_head else "ok")

    return report


# ---------------------------------------------------------------------------
# 独立命令行 / Standalone CLI (python axima/receipt.py ...)
# ---------------------------------------------------------------------------

def _read(path: str) -> str:
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def main(argv: Optional[Sequence[str]] = None) -> int:
    import argparse
    p = argparse.ArgumentParser(prog="receipt", description="Verify an Axima receipt (standalone).")
    sub = p.add_subparsers(dest="cmd")

    v = sub.add_parser("verify", help="verify a receipt.json")
    v.add_argument("file")
    v.add_argument("--source", help="original source text file")
    v.add_argument("--output", help="compressed output text file")
    v.add_argument("--json", action="store_true")

    i = sub.add_parser("inspect", help="print a short summary of a receipt")
    i.add_argument("file")

    args = p.parse_args(argv)
    if not args.cmd:
        p.print_help()
        return 0
    try:
        receipt = json.loads(_read(args.file))
    except Exception as exc:
        print("cannot read receipt: %s" % exc, file=sys.stderr)
        return 2

    if args.cmd == "inspect":
        comp = receipt.get("compression", {})
        cert = receipt.get("certificate", {})
        print(json.dumps({
            "schema": receipt.get("schema"),
            "created_at": receipt.get("created_at"),
            "engine": comp.get("engine"),
            "coverage": comp.get("coverage"),
            "fidelity": comp.get("fidelity"),
            "grade": cert.get("grade"),
            "evidence_items": len((receipt.get("evidence") or {}).get("items") or []),
            "audit_events": len((receipt.get("audit") or {}).get("events") or []),
            "commitment": receipt.get("commitment"),
        }, ensure_ascii=False, indent=2))
        return 0

    src = _read(args.source) if args.source else None
    out = _read(args.output) if args.output else None
    report = verify_receipt(receipt, source_text=src, output_text=out)
    if args.json:
        print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    else:
        for c in report.checks:
            print("[%s] %s %s" % ("PASS" if c.ok else "FAIL", c.name, c.detail))
        print("[%s] receipt verification" % ("PASS" if report.ok else "FAIL"))
    return 0 if report.ok else 1


if __name__ == "__main__":
    sys.exit(main())
