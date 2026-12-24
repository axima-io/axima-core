"""统一测试入口 / Unified test entry point.

运行 axima-compress 全部测试，全部通过则打印
``[PASS] axima-compress all tests passed``。

测试数据来自真实使用场景（真实代码片段、真实文档段落、真实配置），
并对本模块的真实 README.md 做端到端压缩验证——不是合成占位符。
Test data comes from real scenarios plus an end-to-end run on the real README.

纯标准库 / Standard library only.
"""

from __future__ import annotations

import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from compress import (
    CompressResult,
    FluxCompressor,
    Item,
    ScoreCompressor,
    _code_weight,
    _flatten,
    _struct_weight,
    code_items,
    compress_code,
    compress_document,
    compress_structured,
    document_items,
    fidelity,
    rebuild_structured,
    structured_items,
    verify,
)

# ---- 真实数据 / Real-world data ----------------------------------------

REAL_CODE = '''"""可验证压缩核心。"""

import hashlib
import json
from dataclasses import dataclass

# 以下常量用于评分
DEFAULT_BUDGET = 100

@dataclass
class Record:
    id: str
    text: str

def fingerprint(text: str) -> str:
    """返回文本的归一化指纹。"""
    return hashlib.sha256(text.encode()).hexdigest()

def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)

class Index:
    def __init__(self):
        self.records = []

    def add(self, record: Record) -> None:
        self.records.append(record)
'''

REAL_DOC = (
    "Axima 是一个开源技术系列，核心是可验证的确定性上下文压缩。"
    "它零模型、零成本、多轮不漂移，围绕它构建了完整的 Agent 工具链。"
    "短句。"
    "压缩结果附带凭证，包含保留项 id、权重与覆盖率。"
    "调用方可以独立核对凭证，确认关键信息没有被丢弃。"
)

REAL_CONFIG = {
    "name": "axima-compress",
    "version": "0.1.0",
    "description": "unified verifiable compression",
    "license": "MIT",
    "author": "alanchan-io",
    "library": {
        "language": "python",
        "min_version": "3.8",
        "dependencies": [],
    },
    "notes": "这是一段很长的说明文字，压缩时会被优先丢弃。",
}

REAL_BILINGUAL = (
    "Axima 全系列完全免费，不收取任何费用。"
    "The entire Axima series is free of charge."
    "Axima 全系列完全免费，不收取任何费用。"
    "The entire Axima series is free of charge."
)

REAL_REVOCATION = (
    "服务端口配置为 8080。"
    "但是，实际上生产环境端口改为 9090。"
)


def test_real_code_weights() -> None:
    """真实代码行的评分符合预期 / Real code lines scored as expected."""
    assert _code_weight("def fingerprint(text: str) -> str:") == 3.0
    assert _code_weight("class Index:") == 3.0
    assert _code_weight("# 以下常量用于评分") == 0.1
    assert _code_weight("import hashlib") == 1.0


def test_real_code_compression() -> None:
    """真实代码压缩：保留所有函数/类定义，丢弃注释 / Real code compression."""
    items = code_items(REAL_CODE)
    result = compress_code(REAL_CODE, budget=8)
    kept_ids = set(result.kept_ids())
    definitions = {item.id for item in items if item.weight >= 3.0}
    comments = {item.id for item in items if item.text.strip().startswith("#")}
    assert definitions <= kept_ids, "所有函数/类定义必须保留"
    assert not (comments & kept_ids), "注释必须被丢弃"
    assert result.kept_ids() == sorted(kept_ids, key=lambda value: int(value[1:]))
    assert abs(result.coverage - len(result.kept) / len(items)) < 1e-9


def test_real_document_compression() -> None:
    """真实文档压缩：保留集是原文子集且保真度为正 / Real doc compression."""
    items = document_items(REAL_DOC)
    result = compress_document(REAL_DOC, budget=3)
    source_ids = {item.id for item in items}
    assert len(result.kept) == 3
    assert all(item.id in source_ids for item in result.kept)
    score = fidelity(result, items)
    assert 0.0 < score <= 1.0, f"保真度应在 (0,1]，实际 {score}"


def test_real_config_compression() -> None:
    """真实配置压缩：关键字段与类型保真 / Real config compression."""
    result = compress_structured(REAL_CONFIG, budget=6)
    rebuilt = rebuild_structured(result)
    assert rebuilt["name"] == "axima-compress"
    assert rebuilt["version"] == "0.1.0"
    assert rebuilt["library"]["language"] == "python"
    assert isinstance(rebuilt["name"], str)
    assert set(rebuilt) <= set(REAL_CONFIG)


def test_real_bilingual_dedup() -> None:
    """真实中英双语 README 的重复内容被去重 / Real bilingual dedup."""
    result = compress_document(REAL_BILINGUAL, budget=10)
    assert result.trace is not None
    assert result.trace.dedup_count == 2, f"实际去重 {result.trace.dedup_count}"
    assert len(result.kept) == 2


def test_real_revocation_detection() -> None:
    """真实更正场景：旧端口被新端口撤销 / Real revocation detection."""
    items = document_items(REAL_REVOCATION)
    result = compress_document(REAL_REVOCATION, budget=2)
    assert result.trace is not None
    assert any("8080" in item.text for item in items)
    assert "S1" in result.trace.revoked_ids, "旧配置应被撤销"
    assert result.trace.dropped_reasons.get("S1") == "revoked"
    assert result.kept_ids() == ["S2"], "最新配置应保留"


def test_dual_channel_keeps_critical() -> None:
    """双通道：关键项不被评分竞争挤掉 / Dual-channel keeps critical units."""
    items = code_items(REAL_CODE)
    result = FluxCompressor().compress(items, 6)
    assert all(reason == "critical" for reason in result.trace.kept_reasons.values())
    assert {item.id for item in items if item.weight >= 3.0} <= set(result.kept_ids())


def test_fidelity_and_verify() -> None:
    """保真度与可验证性 / Fidelity and verification."""
    items = document_items(REAL_DOC)
    result = compress_document(REAL_DOC, budget=3)
    score = fidelity(result, items)
    report = verify(
        result,
        [item.id for item in items],
        source_items=items,
        min_fidelity=0.0,
    )
    assert report.fidelity is not None
    assert abs(report.fidelity - score) < 1e-9
    assert report.passed


def test_verify_rejects_tampering() -> None:
    """验证拒绝篡改 / Verify rejects tampering."""
    items = document_items(REAL_DOC)
    result = compress_document(REAL_DOC, budget=3)
    result.kept[0].id = "FORGED"
    report = verify(result, [item.id for item in items])
    assert not report.subset_ok
    assert not report.passed


def test_end_to_end_on_real_readme() -> None:
    """端到端：对本模块真实 README.md 压缩 / E2E on the real README file."""
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "README.md")
    with open(path, "r", encoding="utf-8") as handle:
        text = handle.read()
    items = document_items(text)
    result = compress_document(text, budget=8)
    source_ids = {item.id for item in items}
    assert len(items) > 8, "README 应有足够多的句子"
    assert len(result.kept) == 8
    assert all(item.id in source_ids for item in result.kept)
    score = fidelity(result, items)
    assert score > 0.0
    report = verify(result, [item.id for item in items], source_items=items)
    assert report.passed
    print(f"    [INFO] real README: {len(items)} -> {len(result.kept)} units, fidelity={score:.3f}")


def test_deterministic_and_budget() -> None:
    """真实数据上的确定性与预算约束 / Determinism and budget on real data."""
    items = code_items(REAL_CODE)
    compressor = FluxCompressor()
    assert compressor.compress(items, 5).kept_ids() == compressor.compress(items, 5).kept_ids()
    assert len(compressor.compress(items, 0).kept) == 0
    # 预算充足时保留所有「去重 + 撤销」后的候选，而非原始行数（空行会被去重）
    full = compressor.compress(items, 999)
    expected = len(items) - full.trace.dedup_count - len(full.trace.revoked_ids)
    assert len(full.kept) == expected
    try:
        compressor.compress(items, -1)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_serialization_with_trace() -> None:
    """凭证序列化 / Manifest serialization."""
    result = compress_code(REAL_CODE, budget=8)
    data = result.to_dict()
    assert data["trace"]["kept_reasons"]
    assert data["coverage"] == result.coverage


def main() -> int:
    tests = [
        test_real_code_weights,
        test_real_code_compression,
        test_real_document_compression,
        test_real_config_compression,
        test_real_bilingual_dedup,
        test_real_revocation_detection,
        test_dual_channel_keeps_critical,
        test_fidelity_and_verify,
        test_verify_rejects_tampering,
        test_end_to_end_on_real_readme,
        test_deterministic_and_budget,
        test_serialization_with_trace,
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
        print(f"[FAIL] axima-compress: {failures} test(s) failed")
        return 1
    print("[PASS] axima-compress all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
