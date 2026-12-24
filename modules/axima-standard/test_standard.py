"""统一测试入口 / Unified test entry point.

运行 axima-standard 全部测试，全部通过则打印
``[PASS] axima-standard all tests passed``。

纯标准库 / Standard library only.

运行方式 / Run::

    py test_standard.py
    python test_standard.py
"""

from __future__ import annotations

import os
import sys
import traceback
from dataclasses import dataclass, field
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from standard import (
    AXIMA_COMPRESS_V1,
    Certificate,
    Contract,
    ScoreSpec,
    check_determinism,
    check_result,
    compute_coverage,
    issue_certificate,
)


@dataclass
class FakeResult:
    coverage: float = 1.0
    dropped_ids: list = field(default_factory=list)
    budget: int = 1
    strategy: str = "fake"

    def kept_ids(self):
        return ["a"]

    def to_dict(self):
        return {"coverage": self.coverage, "kept": ["a"]}


@dataclass
class FakeReport:
    subset_ok: bool = True
    unique_ok: bool = True
    passed: bool = True

    def to_dict(self):
        return {"passed": self.passed}


def test_compute_coverage() -> None:
    assert compute_coverage(1, 1) == 0.5
    assert compute_coverage(3, 0) == 1.0
    assert compute_coverage(0, 0) == 0.0


def test_grade_boundaries() -> None:
    spec = ScoreSpec()
    assert spec.grade(0.9) == "A"
    assert spec.grade(0.89) == "B"
    assert spec.grade(0.7) == "B"
    assert spec.grade(0.69) == "C"
    assert spec.grade(0.5) == "C"
    assert spec.grade(0.49) == "D"
    assert spec.grade(0.0) == "D"


def test_custom_grades() -> None:
    spec = ScoreSpec(grades=((0.5, "PASS"), (0.0, "FAIL")))
    assert spec.grade(0.6) == "PASS"
    assert spec.grade(0.4) == "FAIL"


def test_contract_default() -> None:
    assert AXIMA_COMPRESS_V1.name == "Axima Verifiable Compression"
    assert "kept_ids" in AXIMA_COMPRESS_V1.required_result_fields
    assert "passed" in AXIMA_COMPRESS_V1.required_report_fields
    assert AXIMA_COMPRESS_V1.spec.version == "1.0"


def test_check_result_pass() -> None:
    report = check_result(FakeResult(), FakeReport())
    assert report.passed
    assert report.contract == AXIMA_COMPRESS_V1.name
    assert report.to_dict()["passed"] is True


def test_check_result_missing_field() -> None:
    result = SimpleNamespace(
        kept_ids=lambda: ["a"], coverage=1.0, dropped_ids=[], budget=1, strategy="fake"
    )
    report = check_result(result, FakeReport())
    assert not report.passed
    assert any(check.name == "result.to_dict" and not check.passed for check in report.checks)


def test_check_result_bad_coverage() -> None:
    report = check_result(FakeResult(coverage=1.5), FakeReport())
    assert not report.passed
    assert any(check.name == "result.coverage in [0,1]" and not check.passed for check in report.checks)


def test_check_result_bad_passed_flag() -> None:
    report = check_result(FakeResult(), FakeReport(passed="yes"))
    assert not report.passed
    assert any(check.name == "report.passed is bool" and not check.passed for check in report.checks)


def test_check_result_threshold_inconsistent() -> None:
    strict = Contract(
        name="Strict",
        version="1.0",
        required_result_fields=AXIMA_COMPRESS_V1.required_result_fields,
        required_report_fields=AXIMA_COMPRESS_V1.required_report_fields,
        min_coverage=0.9,
    )
    report = check_result(FakeResult(coverage=0.5), FakeReport(passed=True), strict)
    assert not report.passed
    assert any(check.name == "threshold consistent with passed" and not check.passed for check in report.checks)


def test_compatibility_report_empty_fails() -> None:
    from standard import CompatibilityReport

    assert CompatibilityReport("X", "1", []).passed is False


def test_check_determinism() -> None:
    def stable(items, budget):
        return FakeResult()

    calls = []

    def unstable(items, budget):
        n = len(calls) + 1
        calls.append(1)
        result = FakeResult()
        result.kept_ids = lambda n=n: ["a"] if n == 1 else ["b"]
        return result

    assert check_determinism(stable, [1], 1).passed
    assert not check_determinism(unstable, [1], 1).passed


def test_issue_certificate() -> None:
    cert = issue_certificate(FakeResult(coverage=0.95))
    assert isinstance(cert, Certificate)
    assert cert.grade == "A"
    assert cert.passed
    assert issue_certificate(FakeResult(coverage=0.2)).grade == "D"


def test_certificate_to_dict() -> None:
    cert = issue_certificate(FakeResult(coverage=0.8))
    data = cert.to_dict()
    assert data["grade"] == "B"
    assert data["contract"] == AXIMA_COMPRESS_V1.name


def main() -> int:
    tests = [
        test_compute_coverage,
        test_grade_boundaries,
        test_custom_grades,
        test_contract_default,
        test_check_result_pass,
        test_check_result_missing_field,
        test_check_result_bad_coverage,
        test_check_result_bad_passed_flag,
        test_check_result_threshold_inconsistent,
        test_compatibility_report_empty_fails,
        test_check_determinism,
        test_issue_certificate,
        test_certificate_to_dict,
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
        print(f"[FAIL] axima-standard: {failures} test(s) failed")
        return 1
    print("[PASS] axima-standard all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
