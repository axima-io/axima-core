"""axima-proof 的 axima-cli 插件 / CLI plugin for axima-cli.

axima-cli 的 ``discover()`` 扫描 axima-* 目录，调用本文件的 ``register(cli)``
把命令注册进统一 CLI，让 Agent 能通过命令行生成/验证证据链。

参数通过 ``args.extra``（位置参数）传入——axima-cli 的解析约定是
``extra, nargs="*"``，不支持 --key value，故用位置顺序：
  proof-issue [algorithm] [version]
  proof-verify <evidence 文件路径>
"""

from __future__ import annotations

import os
from typing import Any

from proof import Evidence, fingerprint_corpus, measure_and_commit, verify_evidence

def _corpus_path() -> str:
    """定位语料：discover() 用 exec 加载插件时没有 __file__，需 fallback。"""
    try:
        here = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        here = os.path.join(os.path.dirname(os.getcwd()), "axima-proof")
    return os.path.join(here, "corpus.txt")


def _measure(texts):
    """默认测量函数：信息单元保真度 / Default fidelity measure."""
    import re
    units = lambda text: set(re.findall(r"[a-z0-9]+|[一-鿿]", text.lower()))
    kept = texts[: max(1, len(texts) // 2)]
    kept_units: set = set()
    for text in kept:
        kept_units |= units(text)
    scores = []
    for text in texts:
        u = units(text)
        scores.append(len(u & kept_units) / len(u) if u else 1.0)
    return {"fidelity": round(sum(scores) / len(scores), 6) if scores else 0.0}


def _load(path: str):
    with open(path, "r", encoding="utf-8") as handle:
        return [line.strip() for line in handle if line.strip()]


def _cmd_fp(args) -> int:
    print(fingerprint_corpus(_load(_corpus_path())))
    return 0


def _cmd_issue(args) -> int:
    import json
    extra = list(args.extra)
    algorithm = extra[0] if len(extra) > 0 else "top-k"
    version = extra[1] if len(extra) > 1 else "1.0"
    evidence = measure_and_commit(_load(_corpus_path()), algorithm, version, _measure)
    print(json.dumps(evidence.to_dict(), ensure_ascii=False, indent=2))
    return 0


def _cmd_verify(args) -> int:
    import json
    extra = list(args.extra)
    if not extra:
        print("FAIL: 需要证据文件路径作为参数")
        return 1
    with open(extra[0], "r", encoding="utf-8") as handle:
        evidence = Evidence(**json.load(handle))
    ok = verify_evidence(evidence, _load(_corpus_path()), _measure)
    print("PASS" if ok else "FAIL: 证据验证失败")
    return 0 if ok else 1


class _Command:
    """轻量命令对象（duck typing）——不依赖 from cli import Command，
    避免 discover 用 exec 加载时与同名 cli.py 冲突。"""

    def __init__(self, name, description, handler, module):
        self.name = name
        self.description = description
        self.handler = handler
        self.module = module

    def to_dict(self):
        return {"name": self.name, "description": self.description, "module": self.module}


def register(cli: Any) -> None:
    """注册命令到 axima-cli / Register commands into axima-cli."""
    cli.register(_Command("proof-fp", "打印语料指纹", _cmd_fp, "axima-proof"))
    cli.register(_Command("proof-issue", "生成证据", _cmd_issue, "axima-proof"))
    cli.register(_Command("proof-verify", "验证证据", _cmd_verify, "axima-proof"))
