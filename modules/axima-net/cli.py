"""axima-net 的 axima-cli 插件."""
from __future__ import annotations
import json
from net import Frame, FrameCodec, SlidingWindow

def _cmd_frame(args) -> int:
    f = Frame(1, b"Axima")
    raw = f.to_bytes()
    got = FrameCodec().feed(raw)
    print(json.dumps({"frame": f.to_dict(), "bytes": len(raw), "decoded": got[0].to_dict()}, ensure_ascii=False, indent=2))
    return 0


def register(cli):
    cli.register(__import__("cli").Command("net-frame", "Encode/decode a verified frame", _cmd_frame, "axima-net"))
