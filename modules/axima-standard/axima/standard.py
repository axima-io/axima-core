"""Axima 可验证压缩标准 / Axima verifiable-compression standard.

方向四（护城河）：把「可验证压缩」从实现提升为标准——定义可验证契约、
统一评分规范、提供兼容性检查与合规证书。让任何 Axima 压缩模块都能被
同一把尺子衡量，而不是各自宣称「可验证」。

Direction 4 (the moat): turn "verifiable compression" into a standard —
a verifiable contract, a unified scoring spec, compatibility checks and
compliance certificates, so every Axima compressor is measured by one ruler.

纯标准库、零依赖、不导入其他 Axima 模块（duck typing 契约）。
Standard library only; no other Axima imports (duck-typed contracts).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Sequence, Tuple

Grades = Tuple[Tuple[float, str], ...]


@dataclass(frozen=True)
class ScoreSpec:
    """评分规范 / Scoring specification.

    coverage = kept / (kept + dropped)，确定性公式；grades 为覆盖率分级阈值，
    按阈值降序匹配第一个满足者。
    ``coverage`` = kept / (kept + dropped), a deterministic formula; ``grades``
    maps coverage thresholds to labels (highest matching threshold wins).
    """

    version: str = "1.0"
    coverage_formula: str = "kept / (kept + dropped)"
    grades: Grades = ((0.9, "A"), (0.7, "B"), (0.5, "C"), (0.0, "D"))

    def grade(self, coverage: float) -> str:
        """把覆盖率映射为等级 / Map coverage to a grade label."""
        for threshold, label in self.grades:
            if coverage >= threshold:
                return label
        return self.grades[-1][1]


def compute_coverage(kept_count: int, dropped_count: int) -> float:
    """标准覆盖率公式 / Standard coverage formula."""
    total = kept_count + dropped_count
    return kept_count / total if total else 0.0


@dataclass(frozen=True)
class Contract:
    """可验证契约 / Verifiable contract.

    规定压缩结果（CompressResult）与验证报告（VerificationReport）必须暴露的
    字段、评分规范与最低覆盖率。
    Declares the fields a result/report must expose, the scoring spec and a
    minimum coverage threshold.
    """

    name: str
    version: str
    required_result_fields: Tuple[str, ...]
    required_report_fields: Tuple[str, ...]
    spec: ScoreSpec = field(default_factory=ScoreSpec)
    min_coverage: float = 0.0


AXIMA_COMPRESS_V1 = Contract(
    name="Axima Verifiable Compression",
    version="1.0",
    required_result_fields=("kept_ids", "coverage", "to_dict", "dropped_ids", "budget", "strategy"),
    required_report_fields=("subset_ok", "unique_ok", "passed", "to_dict"),
)


@dataclass
class CheckItem:
    """单项检查结果 / A single compatibility check."""

    name: str
    passed: bool
    detail: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """转为字典 / Convert to a dict."""
        return {"name": self.name, "passed": self.passed, "detail": self.detail}


@dataclass
class CompatibilityReport:
    """兼容性报告 / Compatibility report."""

    contract: str
    version: str
    checks: List[CheckItem]

    @property
    def passed(self) -> bool:
        """全部检查通过才合规 / Compliant only when every check passes."""
        return bool(self.checks) and all(check.passed for check in self.checks)

    def to_dict(self) -> Dict[str, Any]:
        """转为字典 / Convert to a dict."""
        return {
            "contract": self.contract,
            "version": self.version,
            "checks": [check.to_dict() for check in self.checks],
            "passed": self.passed,
        }


def check_result(
    result: Any,
    report: Any,
    contract: Contract = AXIMA_COMPRESS_V1,
) -> CompatibilityReport:
    """按契约检查结果与报告 / Check a result/report pair against a contract.

    检查必需字段、覆盖率范围、报告布尔值、manifest 可序列化，以及合规门槛
    与覆盖率的一致性。Checks required fields, coverage range, boolean flags,
    manifest serializability and threshold consistency.
    """
    checks: List[CheckItem] = []

    for name in contract.required_result_fields:
        present = hasattr(result, name)
        checks.append(CheckItem(f"result.{name}", present, "缺少字段" if not present else "ok"))

    for name in contract.required_report_fields:
        present = hasattr(report, name)
        checks.append(CheckItem(f"report.{name}", present, "缺少字段" if not present else "ok"))

    coverage = getattr(result, "coverage", None)
    coverage_ok = isinstance(coverage, float) and 0.0 <= coverage <= 1.0
    checks.append(CheckItem("result.coverage in [0,1]", coverage_ok, f"coverage={coverage!r}"))

    passed = getattr(report, "passed", None)
    checks.append(CheckItem("report.passed is bool", isinstance(passed, bool), f"passed={passed!r}"))

    manifest = None
    if hasattr(result, "to_dict"):
        try:
            manifest = result.to_dict()
        except Exception as exc:  # pragma: no cover - defensive for third-party impls
            manifest = None
            checks.append(CheckItem("result.manifest serializable", False, str(exc)))
    if manifest is not None:
        checks.append(
            CheckItem(
                "result.manifest has coverage",
                isinstance(manifest, dict) and "coverage" in manifest,
                "manifest 需含 coverage 凭证",
            )
        )

    if isinstance(coverage, float) and isinstance(passed, bool):
        checks.append(
            CheckItem(
                "threshold consistent with passed",
                (not passed) or coverage >= contract.min_coverage,
                f"min_coverage={contract.min_coverage}",
            )
        )

    return CompatibilityReport(contract.name, contract.version, checks)


def check_determinism(
    compress_fn: Callable[[Sequence[Any], int], Any],
    items: Sequence[Any],
    budget: int,
) -> CheckItem:
    """检查压缩器确定性 / Check that a compressor is deterministic."""
    first = compress_fn(items, budget)
    second = compress_fn(items, budget)
    a = getattr(first, "kept_ids", None)
    b = getattr(second, "kept_ids", None)
    stable = callable(a) and callable(b) and a() == b()
    return CheckItem("determinism", stable, "相同输入必须产生相同保留集")


@dataclass
class Certificate:
    """合规证书 / Compliance certificate."""

    contract: str
    version: str
    grade: str
    coverage: float
    passed: bool

    def to_dict(self) -> Dict[str, Any]:
        """转为字典 / Convert to a dict."""
        return {
            "contract": self.contract,
            "version": self.version,
            "grade": self.grade,
            "coverage": self.coverage,
            "passed": self.passed,
        }


def issue_certificate(
    result: Any,
    contract: Contract = AXIMA_COMPRESS_V1,
) -> Certificate:
    """按评分规范颁发合规证书 / Issue a certificate per the scoring spec."""
    coverage = float(getattr(result, "coverage", 0.0))
    grade = contract.spec.grade(coverage)
    return Certificate(
        contract=contract.name,
        version=contract.version,
        grade=grade,
        coverage=coverage,
        passed=coverage >= contract.min_coverage,
    )
