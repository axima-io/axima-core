"""真实集成测试：axima-surprisal-prune 能被 Agent 通过 CLI/MCP 调用。"""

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
sp_cli = _load_module("sp_cli", os.path.join(HERE, "cli.py"))
sp_mcp = _load_module("sp_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    sp_cli.register(app)
    assert "surprisal-prune" in {c.name for c in app.commands}
    discovered = axima_cli.CLI()
    assert "surprisal-prune" in discovered.discover(PARENT)


def test_cli_prune_output() -> None:
    app = axima_cli.CLI()
    sp_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "surprisal-prune", "0.5"])
    assert code == 0
    data = json.loads(buf.getvalue())
    assert data["kept_tokens"] < data["original_tokens"]
    assert "timeout_ms" in data["text"] or data["protected_tokens"] > 0


def test_mcp_tool_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-sp-test")
    sp_mcp.register(server)
    assert "surprisal_prune" in {t.name for t in server.tools}
    r = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "surprisal_prune", "arguments": {
            "text": "normal normal normal normal read /etc/app.conf 8080 normal",
            "keep_ratio": 0.3,
        }},
    })
    data = json.loads(r["result"]["content"][0]["text"])
    assert "/etc/app.conf" in data["text"] and "8080" in data["text"]


def main() -> int:
    tests = [test_cli_registered_and_discoverable, test_cli_prune_output, test_mcp_tool_callable]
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
        print(f"[FAIL] axima-surprisal-prune integration: {failures} failed")
        return 1
    print("[PASS] axima-surprisal-prune integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
