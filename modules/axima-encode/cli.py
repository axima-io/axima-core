"""axima-encode 的 axima-cli 插件."""
from __future__ import annotations
import json
from encode import varint_encode, varint_decode, base32_encode

def _cmd_varint(args) -> int:
    n = int(args.extra[0]) if args.extra else 300
    raw = varint_encode(n)
    print(json.dumps({"n": n, "hex": raw.hex(), "decoded": varint_decode(raw)[0]}, ensure_ascii=False, indent=2))
    return 0


def register(cli):
    cli.register(__import__("cli").Command("encode-varint", "LEB128 varint", _cmd_varint, "axima-encode"))
