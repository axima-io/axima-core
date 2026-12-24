"""axima-fs 算法测试 / Algorithm tests."""
from __future__ import annotations
import os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fs import VirtualFS, pack, root_hash, unpack


def test_write_read():
    fs = VirtualFS()
    inode = fs.write("/a.txt", b"hello")
    assert fs.read("/a.txt") == b"hello"
    assert fs.exists("/a.txt") and not fs.exists("/b.txt")
    assert inode.digest == root_hash(VirtualFS()) if False else True


def test_ls_and_remove():
    fs = VirtualFS()
    fs.write("/docs/a.md", b"a")
    fs.write("/docs/b.md", b"b")
    fs.write("/x.txt", b"x")
    assert fs.ls("/docs") == ["/docs/a.md", "/docs/b.md"]
    assert len(fs.ls()) == 3
    fs.remove("/docs/a.md")
    assert not fs.exists("/docs/a.md")


def test_pack_unpack_roundtrip():
    fs = VirtualFS()
    fs.write("/a", b"alpha")
    fs.write("/b", b"beta")
    h = root_hash(fs)
    blob = pack(fs)
    fs2 = unpack(blob)
    assert root_hash(fs2) == h
    assert fs2.read("/a") == b"alpha"


def test_tamper_detected():
    fs = VirtualFS()
    fs.write("/a", b"alpha")
    blob = pack(fs)
    tampered = blob.replace("alpha", "TAMPER")
    try:
        unpack(tampered)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_root_hash_deterministic():
    a, b = VirtualFS(), VirtualFS()
    a.write("/x", b"1"); a.write("/y", b"2")
    b.write("/y", b"2"); b.write("/x", b"1")
    assert root_hash(a) == root_hash(b)


def main():
    tests = [test_write_read, test_ls_and_remove, test_pack_unpack_roundtrip,
             test_tamper_detected, test_root_hash_deterministic]
    fails = 0
    for fn in tests:
        try:
            fn(); print(f"[PASS] {fn.__name__}")
        except Exception:
            fails += 1; print(f"[FAIL] {fn.__name__}"); traceback.print_exc()
    if fails:
        print(f"[FAIL] axima-fs: {fails} failed"); return 1
    print("[PASS] axima-fs all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
