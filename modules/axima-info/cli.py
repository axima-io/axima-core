"""axima-info 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
from typing import Any

from info import entropy, kl_divergence, mutual_information, to_dict


def _cmd_entropy(args) -> int:
    extra = list(args.extra) or ["Axima", "压缩", "CJK", "分词", "检索", "BM25"]
    print(json.dumps({"items": extra, "entropy_bits": round(entropy(extra), 6)}, ensure_ascii=False, indent=2))
    return 0


def _cmd_mi(args) -> int:
    pairs = [('Axima', 'tech'), ('压缩', 'tech'), ('CJK', 'tech'),
             ('分词', 'nlp'), ('词频', 'nlp'), ('检索', 'nlp'), ('BM25', 'nlp'), ('压缩', 'nlp')]
    print(json.dumps({
        "pairs": len(pairs),
        "H_X": round(entropy([p[0] for p in pairs]), 6),
        "H_Y": round(entropy([p[1] for p in pairs]), 6),
        "I_XY": round(mutual_information(pairs), 6),
    }, ensure_ascii=False, indent=2))
    return 0


class _Command:
    def __init__(self, name, description, handler, module):
        self.name = name
        self.description = description
        self.handler = handler
        self.module = module

    def to_dict(self):
        return {"name": self.name, "description": self.description, "module": self.module}


def register(cli: Any) -> None:
    cli.register(_Command("info-entropy", "计算真实词表熵", _cmd_entropy, "axima-info"))
    cli.register(_Command("info-mi", "计算词-标签互信息", _cmd_mi, "axima-info"))
