"""统一测试入口 / Unified test entry point.

运行全部测试，全部通过则打印 ``[PASS] axima-ds all tests passed``。

真实数据 + 反向验证，纯标准库。
"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from ds import BloomFilter, ConsistentHash, HyperLogLog, MerkleProof, MerkleTree


def test_merkle_inclusion() -> None:
    leaves = [b"Axima", b"CJK", b"RAG", b"Flux", b"Proof"]
    tree = MerkleTree(leaves)
    for i in range(len(leaves)):
        assert MerkleTree.verify(tree.proof(i))
    print(f"    [INFO] merkle root={tree.root.hex()[:12]} 5/5 proofs OK")


def test_merkle_detects_tamper() -> None:
    """反向验证：篡改叶子证明应失败。"""
    tree = MerkleTree([b"a", b"b", b"c"])
    proof = tree.proof(0)
    forged = MerkleProof(proof.leaf_index, b"tampered", proof.siblings, proof.root)
    assert not MerkleTree.verify(forged)


def test_merkle_detects_wrong_root() -> None:
    proof = MerkleTree([b"a", b"b"]).proof(0)
    forged = MerkleProof(proof.leaf_index, proof.leaf_hash, proof.siblings, b"\x00" * 32)
    assert not MerkleTree.verify(forged)


def test_bloom_no_false_negative() -> None:
    bf = BloomFilter(100)
    items = ["axima", "cjk", "rag", "flux", "proof"]
    for item in items:
        bf.add(item)
    assert all(item in bf for item in items)
    print(f"    [INFO] bloom {bf.to_dict()}")


def test_bloom_false_positive_rate() -> None:
    bf = BloomFilter(100, fp_rate=0.01)
    for i in range(100):
        bf.add(f"real-{i}")
    false_pos = sum(1 for i in range(1000) if f"ghost-{i}" in bf)
    assert false_pos < 20, f"假阳性过多：{false_pos}"
    print(f"    [INFO] bloom false positives {false_pos}/1000")


def test_consistent_hash_minimal_migration() -> None:
    ch = ConsistentHash(["n1", "n2", "n3"], replicas=5)
    keys = [f"key{i}" for i in range(1000)]
    before = {k: ch.get_node(k) for k in keys}
    assert len(set(before.values())) == 3
    ch.add_node("n4")
    moved = sum(1 for k in keys if ch.get_node(k) != before[k])
    assert moved < 400, f"迁移过多：{moved}"
    print(f"    [INFO] consistent hash moved {moved}/1000 ({moved // 10}%)")


def test_consistent_hash_remove() -> None:
    ch = ConsistentHash(["n1", "n2", "n3"])
    assert ch.get_node("key") in {"n1", "n2", "n3"}
    ch.remove_node("n1")
    assert ch.get_node("key") in {"n2", "n3"}


def test_hll_estimate() -> None:
    h = HyperLogLog(precision=12)
    for i in range(1000):
        h.add(f"user-{i}")
    estimate = h.count()
    assert abs(estimate - 1000) / 1000 < 0.05
    print(f"    [INFO] HLL estimate={estimate} actual=1000 error={abs(estimate-1000)/10:.1f}%")


def test_hll_deterministic() -> None:
    h1 = HyperLogLog(precision=10)
    h2 = HyperLogLog(precision=10)
    for i in range(500):
        h1.add(f"x{i}")
        h2.add(f"x{i}")
    assert h1.count() == h2.count()


def test_invalid_config() -> None:
    for fn in [lambda: MerkleTree([]), lambda: BloomFilter(0), lambda: HyperLogLog(2)]:
        try:
            fn()
            raise AssertionError("expected ValueError")
        except ValueError:
            pass


def main() -> int:
    tests = [
        test_merkle_inclusion,
        test_merkle_detects_tamper,
        test_merkle_detects_wrong_root,
        test_bloom_no_false_negative,
        test_bloom_false_positive_rate,
        test_consistent_hash_minimal_migration,
        test_consistent_hash_remove,
        test_hll_estimate,
        test_hll_deterministic,
        test_invalid_config,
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
        print(f"[FAIL] axima-ds: {failures} failed")
        return 1
    print("[PASS] axima-ds all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
