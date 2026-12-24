"""axima-verify · 跨实现等价性差分验证 / cross-implementation differential testing."""

from verify import (
    VERSION,
    DiffItem,
    EquivalenceReport,
    compute_commitment,
    diff_outputs,
    flux_snapshot_report,
    load_snapshot,
    normalize,
    report_table,
    run_live,
    tamper,
    tamper_output,
    verify,
    verify_equivalence,
)

__all__ = [
    "VERSION", "DiffItem", "EquivalenceReport", "compute_commitment",
    "diff_outputs", "flux_snapshot_report", "load_snapshot", "normalize",
    "report_table", "run_live", "tamper", "tamper_output", "verify",
    "verify_equivalence",
]
