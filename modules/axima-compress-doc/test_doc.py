"""统一测试入口 / Unified test entry point.

运行 axima-compress-doc 全部测试，全部通过则打印
``[PASS] axima-compress-doc all tests passed``。

语料为真实 Markdown 样本（sample.md）。纯标准库。
"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from doc import Outline, compress_doc, verify_outline

SAMPLE = os.path.join(HERE, "sample.md")


def _load() -> str:
    with open(SAMPLE, "r", encoding="utf-8") as handle:
        return handle.read()


def test_real_sample_headings_preserved() -> None:
    """真实文档：所有标题保留 / Real doc: all headings preserved."""
    text = _load()
    outline = compress_doc(text)
    expected = [
        line.lstrip("# ").strip()
        for line in text.splitlines()
        if line.startswith("#")
    ]
    assert isinstance(outline, Outline)
    assert verify_outline(outline, expected), f"标题丢失：{set(expected) - set(outline.headings)}"
    print(f"    [INFO] {outline.original_lines} -> {len(outline.lines)} lines, {len(outline.headings)} headings")


def test_bullets_preserved() -> None:
    """列表项保留 / List items preserved."""
    outline = compress_doc(_load())
    assert outline.bullets == 3
    assert "- 保留标题层级" in outline.text


def test_prose_dropped() -> None:
    """正文段落丢弃 / Prose dropped."""
    outline = compress_doc(_load())
    assert "压缩时应当被丢弃" not in outline.text
    assert "这是一段正文描述" not in outline.text


def test_code_fence_language_kept() -> None:
    """代码围栏语言标记保留 / Code fence language kept."""
    outline = compress_doc(_load())
    assert "```python" in outline.text


def test_reduction_real() -> None:
    """压缩比例真实 / Reduction is real."""
    outline = compress_doc(_load())
    assert 0 < outline.reduction < 1
    assert outline.to_dict()["reduction"] == outline.reduction


def test_verify_rejects_missing_heading() -> None:
    """反向验证：缺标题应验不过 / Missing heading must fail."""
    outline = compress_doc(_load())
    assert not verify_outline(outline, outline.headings + ["GHOST"])


def test_deterministic() -> None:
    """确定性 / Deterministic."""
    assert compress_doc(_load()).text == compress_doc(_load()).text


def main() -> int:
    tests = [
        test_real_sample_headings_preserved,
        test_bullets_preserved,
        test_prose_dropped,
        test_code_fence_language_kept,
        test_reduction_real,
        test_verify_rejects_missing_heading,
        test_deterministic,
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
        print(f"[FAIL] axima-compress-doc: {failures} test(s) failed")
        return 1
    print("[PASS] axima-compress-doc all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
