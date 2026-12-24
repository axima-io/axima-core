"""axima-bpe 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
from typing import Any

from bpe import BPETokenizer

CORPUS = ["Axima 可验证上下文压缩引擎", "Axima 可验证上下文压缩引擎",
          "评分竞争双通道去重撤销检测", "零模型零成本多轮不漂移",
          "CJK 分词与中文压缩优化"]


def _tok() -> BPETokenizer:
    return BPETokenizer().learn(CORPUS, 30)


def _cmd_learn(args) -> int:
    print(json.dumps(_tok().to_dict(), ensure_ascii=False, indent=2))
    return 0


def _cmd_encode(args) -> int:
    extra = list(args.extra)
    text = " ".join(extra) if extra else "Axima 可验证上下文压缩引擎"
    tok = _tok()
    tokens = tok.encode(text)
    print(json.dumps({"text": text, "tokens": tokens, "count": len(tokens),
                      "roundtrip_ok": tok.decode(tokens) == text}, ensure_ascii=False, indent=2))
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
    cli.register(_Command("bpe-learn", "从语料学 BPE 合并规则", _cmd_learn, "axima-bpe"))
    cli.register(_Command("bpe-encode", "用 BPE 编码文本并计数", _cmd_encode, "axima-bpe"))
