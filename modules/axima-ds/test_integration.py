"""真实集成测试：axima-ds 能被 Agent 通过 CLI/MCP 调用。"""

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
ds_cli = _load_module("ds_cli", os.path.join(HERE, "cli.py"))
ds_mcp = _load_module("ds_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    ds_cli.register(app)
    assert {"ds-merkle", "ds-bloom"} <= {c.name for c in app.commands}
    discovered = axima_cli.CLI()
    assert "ds-merkle" in discovered.discover(PARENT)


def test_cli_merkle_output() -> None:
    import contextlib
    import io
    app = axima_cli.CLI()
    ds_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "ds-merkle"])
    assert code == 0
    data = json.loads(buf.getvalue())
    assert data["verified"] is True


def test_mcp_tools_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-ds-test")
    ds_mcp.register(server)
    assert {"ds_merkle", "ds_bloom", "ds_hash"} <= {t.name for t in server.tools}
    merkle = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "ds_merkle", "arguments": {"items": ["a", "b", "c"]}},
    })
    assert json.loads(merkle["result"]["content"][0]["text"])["verified"] is True
    bloom = server.handle({
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "ds_bloom", "arguments": {"items": ["axima"], "query": "axima"}},
    })
    assert json.loads(bloom["result"]["content"][0]["text"])["contains"] is True
    hashed = server.handle({
        "jsonrpc": "2.0", "id": 3, "method": "tools/call",
        "params": {"name": "ds_hash", "arguments": {"nodes": ["n1", "n2"], "key": "k"}},
    })
    assert json.loads(hashed["result"]["content"][0]["text"])["node"] in {"n1", "n2"}


def main() -> int:
    tests = [test_cli_registered_and_discoverable, test_cli_merkle_output, test_mcp_tools_callable]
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
        print(f"[FAIL] axima-ds integration: {failures} failed")
        return 1
    print("[PASS] axima-ds integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
