# -*- coding: utf-8 -*-
"""axima-receipt 集成测试 / integration tests.

用真实 E2E 数字（12 条 → 6 条、保真 0.6401）组装收据，验证：
  - JSON 往返后仍可复核
  - 独立 CLI（python axima/receipt.py verify）零依赖可跑
  - 篡改任一环节返回非零退出码
  - axima-cli 插件与 MCP handler 可直接调用
"""
from __future__ import annotations

import copy
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from receipt import (  # noqa: E402
    audit_event_hash,
    build_compression,
    build_receipt,
    evidence_chain_hash,
    evidence_commitment,
    verify_receipt,
)

_PASS = 0
_FAIL = 0


def check(name, cond, detail=""):
    global _PASS, _FAIL
    if cond:
        _PASS += 1
        print("[PASS] %s" % name)
    else:
        _FAIL += 1
        print("[FAIL] %s %s" % (name, detail))


SOURCE = "\n".join(
    ["[决定] 使用标准库实现压缩", "[事实] 原始 12 条消息共 206 token",
     "[错误] ModuleNotFoundError: registry", "[决定] 修复 CLI 路径",
     "[事实] 测试 42/42 通过", "[待办] 补 README"] * 2
)
OUTPUT = "\n".join(["[决定] 使用标准库实现压缩", "[事实] 原始 12 条消息共 206 token",
                    "[错误] ModuleNotFoundError: registry", "[决定] 修复 CLI 路径",
                    "[事实] 测试 42/42 通过", "[待办] 补 README"])


def build_e2e_receipt():
    comp = build_compression("axima-compress/FluxCompressor", SOURCE, OUTPUT,
                             kept=6, dropped=6, fidelity=0.6401)
    ev1 = {"corpus_fp": "corpus-e2e", "algorithm": "top-k", "algorithm_version": "1.0",
           "algorithm_fp": "algo-e2e", "source_fp": "", "metrics": {"fidelity": 0.6401}}
    ev1["commitment"] = evidence_commitment(ev1)
    ev1["previous"] = ""
    ev1["chain_hash"] = evidence_chain_hash(ev1["commitment"], "")
    ev2 = {"corpus_fp": "corpus-e2e", "algorithm": "bm25", "algorithm_version": "1.0",
           "algorithm_fp": "algo-e2e-2", "source_fp": "", "metrics": {"fidelity": 0.5}}
    ev2["commitment"] = evidence_commitment(ev2)
    ev2["previous"] = ev1["chain_hash"]
    ev2["chain_hash"] = evidence_chain_hash(ev2["commitment"], ev2["previous"])

    events = []
    prev = ""
    for i, (actor, action, detail, result) in enumerate([
        ("agent", "compress", "session-e2e", "ok"),
        ("guard", "check", "policy", "allowed"),
        ("cli", "verify", "receipt", "ok"),
    ], 1):
        ev = {"seq": i, "actor": actor, "action": action, "detail": detail,
              "timestamp": "2026-12-25T07:00:0%dZ" % i, "result": result, "previous": prev}
        ev["event_hash"] = audit_event_hash(ev)
        prev = ev["event_hash"]
        events.append(ev)

    return build_receipt(comp, evidence=[ev1, ev2], audit=events,
                         created_at="2026-12-25T07:00:03Z")


def run_standalone(args, cwd):
    return subprocess.run([sys.executable, os.path.join(HERE, "axima", "receipt.py")] + args,
                          cwd=cwd, capture_output=True, text=True, encoding="utf-8")


def test_json_roundtrip():
    r = build_e2e_receipt()
    text = json.dumps(r, ensure_ascii=False)
    back = json.loads(text)
    report = verify_receipt(back, source_text=SOURCE, output_text=OUTPUT)
    check("json roundtrip verifies", report.ok, str([c.name for c in report.failed]))
    check("coverage is 0.5", r["compression"]["coverage"] == 0.5)
    check("grade is C", r["certificate"]["grade"] == "C")
    check("2 evidence + 3 audit", len(r["evidence"]["items"]) == 2 and len(r["audit"]["events"]) == 3)


def test_standalone_cli():
    r = build_e2e_receipt()
    with tempfile.TemporaryDirectory() as td:
        rp = os.path.join(td, "receipt.json")
        sp = os.path.join(td, "source.txt")
        op = os.path.join(td, "output.txt")
        for path, content in ((rp, json.dumps(r, ensure_ascii=False)), (sp, SOURCE), (op, OUTPUT)):
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(content)

        p = run_standalone(["verify", rp, "--source", sp, "--output", op], td)
        check("standalone verify exit 0", p.returncode == 0, p.stdout + p.stderr)
        check("standalone verify prints PASS", "[PASS] receipt verification" in p.stdout)

        bad = copy.deepcopy(r)
        bad["compression"]["fidelity"] = 0.99
        with open(rp, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(bad, ensure_ascii=False))
        p2 = run_standalone(["verify", rp, "--json"], td)
        check("tampered receipt exit 1", p2.returncode == 1, p2.stdout + p2.stderr)
        payload = json.loads(p2.stdout)
        check("tampered report lists commitment", "commitment" in payload["failed"], str(payload["failed"]))

        p3 = run_standalone(["inspect", rp], td)
        info = json.loads(p3.stdout)
        check("inspect shows engine/grade", info["engine"] == "axima-compress/FluxCompressor" and info["grade"] == "C")


def test_cli_plugin_and_mcp_handlers():
    import cli as receipt_cli
    import mcp_tool

    r = build_e2e_receipt()
    with tempfile.TemporaryDirectory() as td:
        rp = os.path.join(td, "receipt.json")
        with open(rp, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(r, ensure_ascii=False))

        class Args:
            extra = [rp]

        import io
        import contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = receipt_cli._cmd_verify(Args())
        check("cli plugin verify rc 0", rc == 0, buf.getvalue())

        registered = []

        class FakeCLI:
            def register(self, cmd):
                registered.append(cmd.name)

        receipt_cli.register(FakeCLI())
        check("cli plugin registers 2 commands", registered == ["receipt-verify", "receipt-inspect"], str(registered))

        out = json.loads(mcp_tool._verify({"receipt": r}))
        check("mcp receipt_verify ok", out["ok"] is True)
        out2 = json.loads(mcp_tool._verify({"receipt_json": json.dumps(r)}))
        check("mcp receipt_verify accepts json string", out2["ok"] is True)
        out3 = json.loads(mcp_tool._inspect({"receipt": r}))
        check("mcp receipt_inspect", out3["grade"] == "C" and out3["commitment"] == r["commitment"])


def main():
    test_json_roundtrip()
    test_standalone_cli()
    test_cli_plugin_and_mcp_handlers()
    print("[PASS] axima-receipt integration: %d passed, %d failed" % (_PASS, _FAIL))
    if _FAIL:
        sys.exit(1)


if __name__ == "__main__":
    main()
