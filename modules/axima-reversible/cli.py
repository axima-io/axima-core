"""axima-reversible 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
import os
from typing import Any

from reversible import encode, decode, verify_roundtrip


def _sample_path() -> str:
    try:
        here = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        here = os.path.join(os.path.dirname(os.getcwd()), "axima-reversible")
    return os.path.join(here, "sample.txt")


def _cmd_encode(args) -> int:
    with open(_sample_path(), "r", encoding="utf-8") as handle:
        text = handle.read()
    packed = encode(text)
    restored = decode(packed)
    print(json.dumps({
        **packed.to_dict(),
        "roundtrip_ok": restored == text,
    }, ensure_ascii=False, indent=2))
    return 0


def _cmd_roundtrip(args) -> int:
    with open(_sample_path(), "r", encoding="utf-8") as handle:
        text = handle.read()
    ok = verify_roundtrip(text)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


class _Command:
    def __init__(self, name, description, handler, module):
        self.name = name
        self.description = description
        self.handler = handler
        self.module = module

    def to_dict(self):
        return {"name": self.name, "description": self.description, "module": self.module}


def register(cli: Any) -> None:
    cli.register(_Command("rev-encode", "无损编码真实语料并报告压缩率", _cmd_encode, "axima-reversible"))
    cli.register(_Command("rev-roundtrip", "验证真实语料 100% 无损还原", _cmd_roundtrip, "axima-reversible"))
