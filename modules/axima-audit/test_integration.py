"""真实集成测试：axima-audit 能被 Agent 通过 CLI/MCP 调用。"""

from __future__ import annotations

import importlib.util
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
audit_cli = _load_module("audit_cli", os.path.join(HERE, "cli.py"))
audit_mcp = _load_module("audit_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    audit_cli.register(app)
    assert {"audit-snapshot", "audit-verify"} <= {c.name for c in app.commands}
    discovered = axima_cli.CLI()
    assert "audit-snapshot" in discovered.discover(PARENT)


def test_cli_snapshot_and_verify() -> None:
    import contextlib
    import io
    app = axima_cli.CLI()
    audit_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "audit-snapshot"])
    assert code == 0
    data = json.loads(buf.getvalue())
    assert data["verified"] is True
    assert data["count"] == 3


def test_mcp_tools_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-audit-test")
    audit_mcp.register(server)
    assert {"audit_build", "audit_verify"} <= {t.name for t in server.tools}
    events = [
        {"actor": "agent", "action": "read", "detail": "a.py", "timestamp": "t1"},
        {"actor": "guard", "action": "check", "detail": "sandbox", "timestamp": "t2"},
    ]
    result = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "audit_build", "arguments": {"events": events}},
    })
    data = json.loads(result["result"]["content"][0]["text"])
    assert data["verified"] is True and data["count"] == 2
    verify = server.handle({
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "audit_verify", "arguments": {"events": events}},
    })
    check = json.loads(verify["result"]["content"][0]["text"])
    assert check["ok"] is True


def main() -> int:
    tests = [test_cli_registered_and_discoverable, test_cli_snapshot_and_verify, test_mcp_tools_callable]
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
        print(f"[FAIL] axima-audit integration: {failures} failed")
        return 1
    print("[PASS] axima-audit integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
