"""真实集成测试：axima-rate-distortion 能被 Agent 通过 CLI/MCP 调用。"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
sys.path.insert(0, HERE)


def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


axima_cli = _load_module("axima_cli_host", os.path.join(PARENT, "axima-cli", "cli.py"))
axima_mcp = _load_module("axima_mcp_host", os.path.join(PARENT, "axima-mcp", "mcp.py"))
sys.modules["mcp"] = axima_mcp
rd_cli = _load_module("rd_cli", os.path.join(HERE, "cli.py"))
rd_mcp = _load_module("rd_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    rd_cli.register(app)
    assert "rd-bound" in {c.name for c in app.commands}
    discovered = axima_cli.CLI()
    assert "rd-bound" in discovered.discover(PARENT)


def test_cli_verify_and_curve_output() -> None:
    app = axima_cli.CLI()
    rd_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "rd-bound", "2", "3", "2"])
    assert code == 0
    data = json.loads(buf.getvalue())
    assert data["verified"] is True and data["violations"] == 0

    buf2 = io.StringIO()
    with contextlib.redirect_stdout(buf2):
        code2 = app.run(["axima", "rd-bound", "curve", "2", "4", "10"])
    assert code2 == 0
    curve = json.loads(buf2.getvalue())
    assert len(curve) == 3 and curve[-1]["distortion"] == 0.0


def test_mcp_tools_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-rd-test")
    rd_mcp.register(server)
    assert {"rd_bound_verify", "rd_curve"} <= {t.name for t in server.tools}
    r1 = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "rd_bound_verify", "arguments": {"alphabet_size": 2, "source_dim": 3, "num_codewords": 2}},
    })
    d1 = json.loads(r1["result"]["content"][0]["text"])
    assert d1["verified"] is True and d1["checked"] > 0

    r2 = server.handle({
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "rd_curve", "arguments": {"lines": ["alpha beta", "beta gamma", "delta"], "budgets": [1, 3]}},
    })
    d2 = json.loads(r2["result"]["content"][0]["text"])
    assert len(d2) == 2 and d2[0]["distortion"] > d2[1]["distortion"]


def main() -> int:
    tests = [test_cli_registered_and_discoverable, test_cli_verify_and_curve_output, test_mcp_tools_callable]
    failures = 0
    for fn in tests:
        try:
            fn()
            print(f"[PASS] {fn.__name__}")
        except Exception:
            failures += 1
            print(f"[FAIL] {fn.__name__}")
            traceback.print_exc()
    if failures:
        print(f"[FAIL] axima-rate-distortion integration: {failures} failed")
        return 1
    print("[PASS] axima-rate-distortion integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
