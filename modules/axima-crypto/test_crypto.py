"""axima-crypto 算法测试 / Algorithm tests (pure stdlib, unittest-style)."""
from __future__ import annotations
import os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crypto import (sha256, hmac, Commitment, MerkleTree, MerkleProof,
                    split_secret, combine_secret, sign, verify_sig)


def test_sha256_deterministic():
    assert sha256("hello") == sha256(b"hello")
    assert sha256({"b": 2, "a": 1}) == sha256({"a": 1, "b": 2})
    assert len(sha256("x")) == 64


def test_hmac_and_sign():
    assert hmac("k", "msg") == hmac("k", "msg")
    assert hmac("k", "msg") != hmac("k2", "msg")
    sig = sign("secret", "payload")
    assert verify_sig("secret", "payload", sig)
    assert not verify_sig("wrong", "payload", sig)
    assert not verify_sig("secret", "tampered", sig)


def test_commitment():
    c = Commitment.create("original value")
    assert c.verify("original value")
    assert not c.verify("other value")
    assert c.digest != sha256("original value")  # 隐藏原值
    c2 = Commitment.create("original value", nonce="fixed")
    assert c2.digest == Commitment.create("original value", nonce="fixed").digest


def test_merkle_proof():
    items = ["a", "b", "c", "d"]
    tree = MerkleTree(items)
    for i in range(len(items)):
        proof = tree.proof(i)
        assert proof.verify(tree.root), f"proof {i} failed"
        bad = MerkleProof(proof.leaf, list(reversed(proof.siblings)))
        assert not bad.verify(tree.root)


def test_merkle_tamper_detected():
    tree = MerkleTree(["x", "y", "z"])
    root = tree.root
    tree2 = MerkleTree(["x", "TAMPER", "z"])
    assert tree2.root != root


def test_shamir_secret_sharing():
    secret = 1234567
    shares = split_secret(secret, threshold=3, shares=5)
    assert len(shares) == 5
    assert combine_secret(shares[:3]) == secret
    assert combine_secret(shares[1:4]) == secret
    assert combine_secret(shares[2:5]) == secret
    assert combine_secret(shares[:2]) != secret  # 少于 threshold 无法恢复


def test_shamir_invalid():
    try:
        split_secret(10, threshold=1, shares=3)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def main():
    tests = [test_sha256_deterministic, test_hmac_and_sign, test_commitment,
             test_merkle_proof, test_merkle_tamper_detected,
             test_shamir_secret_sharing, test_shamir_invalid]
    fails = 0
    for fn in tests:
        try:
            fn(); print(f"[PASS] {fn.__name__}")
        except Exception:
            fails += 1; print(f"[FAIL] {fn.__name__}"); traceback.print_exc()
    if fails:
        print(f"[FAIL] axima-crypto: {fails} failed"); return 1
    print("[PASS] axima-crypto all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
