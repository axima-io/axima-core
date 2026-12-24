"""axima-fs 的 axima-cli 插件."""
from __future__ import annotations
import json
from fs import VirtualFS, pack, root_hash

def _cmd_pack(args) -> int:
    fs = VirtualFS()
    fs.write("/README.md", b"Axima FS")
    fs.write("/src/main.py", b"print('hi')")
    blob = pack(fs)
    print(json.dumps({"root": root_hash(fs), "blob": blob}, ensure_ascii=False, indent=2))
    return 0


def register(cli):
    cli.register(__import__("cli").Command("fs-pack", "Pack verifiable virtual FS", _cmd_pack, "axima-fs"))
