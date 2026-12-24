"""统一测试入口 / Unified test entry point.

运行 axima-compress-data 全部测试，全部通过则打印
``[PASS] axima-compress-data all tests passed``。

语料为真实配置结构（含 list/bool/int/str）。纯标准库。
"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from data import DataResult, compress_data, flatten, rebuild, verify_structure

REAL_CONFIG = {
    "id": 1,
    "name": "Axima",
    "version": "0.1.0",
    "note": "long text that should be dropped first",
    "meta": {
        "tags": ["a", "b", "c"],
        "enabled": True,
        "count": 5,
        "ratio": 0.75,
    },
}


def test_real_config_all_fields() -> None:
    """真实配置：所有字段展平 / Real config: all fields flattened."""
    fields = flatten(REAL_CONFIG)
    assert len(fields) == 10
    assert any(f.path == "meta.tags.0" for f in fields)
    print(f"    [INFO] 10 fields flattened, typed paths like {fields[4].typed_path}")


def test_type_fidelity_full() -> None:
    """预算充足时类型完全保真 / Full budget preserves all types."""
    result = compress_data(REAL_CONFIG, budget=10)
    out = rebuild(result)
    assert out["id"] == 1 and isinstance(out["id"], int)
    assert out["meta"]["enabled"] is True
    assert isinstance(out["meta"]["tags"], list)
    assert out["meta"]["tags"] == ["a", "b", "c"]
    assert isinstance(out["meta"]["ratio"], float)
    assert verify_structure(result, REAL_CONFIG)


def test_list_not_dict_key() -> None:
    """list 索引不会变成 dict 键 / List indices not turned into dict keys."""
    result = compress_data(REAL_CONFIG, budget=10)
    out = rebuild(result)
    tags = out["meta"]["tags"]
    assert isinstance(tags, list)
    assert "0" not in tags and "1" not in tags
    assert list(tags) == ["a", "b", "c"]


def test_key_fields_boosted() -> None:
    """关键字段优先保留 / Key fields boosted."""
    result = compress_data(REAL_CONFIG, budget=3)
    paths = [f.path for f in result.kept]
    assert "id" in paths and "name" in paths
    assert "note" not in paths
    assert result.coverage == 3 / 10


def test_budget_invalid() -> None:
    try:
        compress_data(REAL_CONFIG, -1)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_verify_rejects_tampered_value() -> None:
    """反向验证：篡改保留值应验不过 / Tampered kept value must fail verify."""
    result = compress_data(REAL_CONFIG, budget=10)
    # 篡改一个保留字段的值（类型也对不上）→ verify 失败
    result.kept[0].value = "tampered" * 20
    assert not verify_structure(result, REAL_CONFIG)


def test_deterministic() -> None:
    assert compress_data(REAL_CONFIG, 5).to_dict() == compress_data(REAL_CONFIG, 5).to_dict()


def main() -> int:
    tests = [
        test_real_config_all_fields,
        test_type_fidelity_full,
        test_list_not_dict_key,
        test_key_fields_boosted,
        test_budget_invalid,
        test_verify_rejects_tampered_value,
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
        print(f"[FAIL] axima-compress-data: {failures} failed")
        return 1
    print("[PASS] axima-compress-data all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
