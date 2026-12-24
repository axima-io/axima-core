# axima-fs · 虚拟文件系统与可验证归档

内容寻址 inode、目录树、打包解包、Merkle 根哈希。纯标准库。

## 这是什么 / What is it

**中文**：`axima-fs` 补齐 Axima 的文件/归档层。内容寻址 inode、路径目录树，`pack`/`unpack` 打包为可验证 JSON，Merkle 根哈希检测任何篡改；与 `axima-crypto` 的 Merkle、`axima-db` 的存储形成分层。

**English**: `axima-fs` provides content-addressed inodes, a path tree, verifiable pack/unpack and a Merkle root detecting tampering.

## 如何使用 / How to use

```python
from fs import VirtualFS, pack, unpack, root_hash
fs = VirtualFS(); fs.write("/a.txt", b"hello")
assert unpack(pack(fs)).read("/a.txt") == b"hello"
```

## 边界 / Limits

**中文**：内存虚拟 FS / 归档格式，非真实磁盘文件系统；无权限、符号链接、并发或日志重放。

**English**: In-memory virtual FS / archive format, not a real on-disk filesystem; no permissions, symlinks, concurrency or journaling.

## 免费 / Free

Axima 全系列完全免费。

## 许可 / License

MIT © 2026 alanchan-io
