# -*- coding: utf-8 -*-
"""axima-receipt 单元测试 / unit tests (pure stdlib)."""
from __future__ import annotations

import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from receipt import (  # noqa: E402
    SCHEMA,
    audit_event_hash,
    build_certificate,
    build_compression,
    build_receipt,
    canonical,
    compute_coverage,
    evidence_chain_hash,
    evidence_commitment,
    fingerprint_text,
    grade_for,
    receipt_commitment,
    verify_receipt,
)

_PASS = 0
_FAIL = 0


def check(name, cond, detail=""):
    global _PASS, _FAIL
    if cond:
        _PASS += 1
        print("[PASS] %s" % name)
    else:
        _FAIL += 1
        print("[FAIL] %s %s" % (name, detail))


def make_evidence(corpus_fp, algorithm_fp, metrics, previous=""):
    item = {"corpus_fp": corpus_fp, "algorithm": "top-k", "algorithm_version": "1.0",
            "algorithm_fp": algorithm_fp, "metrics": metrics, "previous": previous}
    commitment = evidence_commitment(item)
    item["commitment"] = commitment
    item["chain_hash"] = evidence_chain_hash(commitment, previous)
    item["source_fp"] = ""
    return item


def make_event(seq, actor, action, detail, ts, result="ok", previous=""):
    ev = {"seq": seq, "actor": actor, "action": action, "detail": detail,
          "timestamp": ts, "result": result, "previous": previous}
    ev["event_hash"] = audit_event_hash(ev)
    return ev


def sample_receipt(source="A" * 120, output="A" * 60, kept=6, dropped=6, fidelity=0.6401):
    comp = build_compression("axima-compress/FluxCompressor", source, output, kept, dropped, fidelity=fidelity)
    ev1 = make_evidence("corpus-fp", "algo-fp", {"fidelity": 0.6401})
    ev2 = make_evidence("corpus-fp", "algo-fp", {"fidelity": 0.7}, previous=ev1["chain_hash"])
    au1 = make_event(1, "agent", "compress", "session-1", "2026-12-25T07:00:00Z")
    au2 = make_event(2, "guard", "check", "policy", "2026-12-25T07:00:01Z", "allowed", au1["event_hash"])
    return build_receipt(comp, evidence=[ev1, ev2], audit=[au1, au2],
                         created_at="2026-12-25T07:00:02Z")


def failed_names(report):
    return {c.name for c in report.failed}


def test_canonical_and_grades():
    check("canonical sorts keys", canonical({"b": 1, "a": 2}) == '{"a":2,"b":1}')
    check("canonical keeps unicode", canonical({"k": "中文"}) == '{"k":"中文"}')
    check("grade A at 0.9", grade_for(0.9) == "A")
    check("grade B at 0.89", grade_for(0.89) == "B")
    check("grade B at 0.7", grade_for(0.7) == "B")
    check("grade C at 0.69", grade_for(0.69) == "C")
    check("grade C at 0.5", grade_for(0.5) == "C")
    check("grade D at 0.49", grade_for(0.49) == "D")
    check("coverage 6/12", compute_coverage(6, 6) == 0.5)
    check("coverage empty", compute_coverage(0, 0) == 0.0)


def test_build_compression():
    comp = build_compression("engine-x", "hello", "hel", 2, 3, fidelity=0.5)
    check("compression source sha", comp["source_sha256"] == fingerprint_text("hello"))
    check("compression output sha", comp["output_sha256"] == fingerprint_text("hel"))
    check("compression chars", comp["source_chars"] == 5 and comp["output_chars"] == 3)
    check("compression coverage", comp["coverage"] == 0.4)
    cert = build_certificate(0.4, min_coverage=0.5)
    check("certificate grade D", cert["grade"] == "D")
    check("certificate not passed", cert["passed"] is False)


def test_build_and_verify():
    r = sample_receipt()
    check("schema set", r["schema"] == SCHEMA)
    check("commitment self-consistent", r["commitment"] == receipt_commitment(r))
    check("evidence head", r["evidence"]["chain_head"] == r["evidence"]["items"][-1]["chain_hash"])
    check("audit head", r["audit"]["head"] == r["audit"]["events"][-1]["event_hash"])
    report = verify_receipt(r)
    check("fresh receipt verifies", report.ok, str(failed_names(report)))
    check("verify with right source/output", verify_receipt(r, source_text="A" * 120, output_text="A" * 60).ok)
    bad = verify_receipt(r, source_text="B" * 120, output_text="A" * 60)
    check("verify with wrong source fails", not bad.ok and "source_fingerprint" in failed_names(bad))


def test_tamper_detection():
    base = sample_receipt()

    t1 = copy.deepcopy(base)
    t1["compression"]["fidelity"] = 0.99
    f1 = failed_names(verify_receipt(t1))
    check("tamper fidelity caught by commitment", "commitment" in f1)

    t2 = copy.deepcopy(base)
    t2["certificate"]["grade"] = "A"
    f2 = failed_names(verify_receipt(t2))
    check("tamper grade caught", "commitment" in f2 and "certificate_grade" in f2)

    t3 = copy.deepcopy(base)
    t3["evidence"]["items"][1]["metrics"]["fidelity"] = 0.99
    f3 = failed_names(verify_receipt(t3))
    check("tamper evidence metrics caught", "commitment" in f3 and "evidence_chain" in f3)

    t4 = copy.deepcopy(base)
    t4["evidence"]["items"][1]["previous"] = "0" * 64
    f4 = failed_names(verify_receipt(t4))
    check("tamper evidence previous caught", "evidence_chain" in f4)

    t5 = copy.deepcopy(base)
    t5["evidence"]["chain_head"] = "0" * 64
    f5 = failed_names(verify_receipt(t5))
    check("tamper evidence head caught", "evidence_head" in f5)

    t6 = copy.deepcopy(base)
    t6["audit"]["events"][1]["detail"] = "tampered"
    f6 = failed_names(verify_receipt(t6))
    check("tamper audit detail caught", "commitment" in f6 and "audit_chain" in f6)

    t7 = copy.deepcopy(base)
    t7["audit"]["events"][1]["seq"] = 5
    f7 = failed_names(verify_receipt(t7))
    check("tamper audit seq caught", "audit_chain" in f7)

    t8 = copy.deepcopy(base)
    t8["audit"]["head"] = "0" * 64
    f8 = failed_names(verify_receipt(t8))
    check("tamper audit head caught", "audit_head" in f8)

    t9 = copy.deepcopy(base)
    t9["schema"] = "axima.receipt/9.9"
    check("wrong schema caught", "schema" in failed_names(verify_receipt(t9)))


def test_inconsistent_numbers():
    # 数字本身与公式不符（即便重新签了 commitment）
    comp = {"engine": "x", "kept": 6, "dropped": 6, "coverage": 0.9,
            "source_chars": 1, "output_chars": 1, "source_sha256": "a", "output_sha256": "b"}
    r = build_receipt(comp, certificate=build_certificate(0.5))
    f = failed_names(verify_receipt(r))
    check("coverage formula mismatch caught", "coverage_formula" in f, str(f))
    check("certificate vs compression mismatch caught", "certificate_matches_compression" in f, str(f))


def test_missing_sections():
    f = failed_names(verify_receipt({"schema": SCHEMA}))
    check("missing compression caught", "compression" in f)
    check("missing certificate caught", "certificate" in f)
    check("missing evidence caught", "evidence_chain" in f)
    check("missing audit caught", "audit_chain" in f)
    check("non-dict receipt rejected", not verify_receipt("nope").ok)


def test_rounding():
    item = {"corpus_fp": "c", "algorithm_fp": "a", "source_fp": "", "metrics": {"f": 0.6401234}}
    item2 = {"corpus_fp": "c", "algorithm_fp": "a", "source_fp": "", "metrics": {"f": 0.6401231}}
    check("metrics rounded to 6 decimals", evidence_commitment(item) == evidence_commitment(item2))


def main():
    test_canonical_and_grades()
    test_build_compression()
    test_build_and_verify()
    test_tamper_detection()
    test_inconsistent_numbers()
    test_missing_sections()
    test_rounding()
    print("[PASS] axima-receipt unit: %d passed, %d failed" % (_PASS, _FAIL))
    if _FAIL:
        sys.exit(1)


if __name__ == "__main__":
    main()
