"""真实集成测试：axima-reversible 能被 Agent 通过 CLI/MCP 调用。"""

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
rev_cli = _load_module("rev_cli", os.path.join(HERE, "cli.py"))
rev_mcp = _load_module("rev_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    rev_cli.register(app)
    assert {"rev-encode", "rev-roundtrip"} <= {c.name for c in app.commands}
    discovered = axima_cli.CLI()
    assert "rev-encode" in discovered.discover(PARENT)


def test_cli_encode_output() -> None:
    import contextlib
    import io
    app = axima_cli.CLI()
    rev_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "rev-encode"])
    assert code == 0
    data = json.loads(buf.getvalue())
    assert data["roundtrip_ok"] is True


def test_mcp_tools_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-rev-test")
    rev_mcp.register(server)
    assert {"rev_encode", "rev_roundtrip"} <= {t.name for t in server.tools}
    text = "Axima 可验证压缩 Axima 可验证压缩 Axima 可验证压缩"
    result = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "rev_encode", "arguments": {"text": text}},
    })
    data = json.loads(result["result"]["content"][0]["text"])
    assert data["roundtrip_ok"] is True
    check = server.handle({
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "rev_roundtrip", "arguments": {"text": text}},
    })
    assert json.loads(check["result"]["content"][0]["text"])["ok"] is True


def main() -> int:
    tests = [test_cli_registered_and_discoverable, test_cli_encode_output, test_mcp_tools_callable]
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
        print(f"[FAIL] axima-reversible integration: {failures} failed")
        return 1
    print("[PASS] axima-reversible integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
