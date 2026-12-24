"""真实集成测试：axima-db 能被 Agent 通过 CLI/MCP 调用。"""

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
db_cli = _load_module("db_cli", os.path.join(HERE, "cli.py"))
db_mcp = _load_module("db_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    db_cli.register(app)
    assert {"db-bptree", "db-table"} <= {c.name for c in app.commands}
    discovered = axima_cli.CLI()
    assert "db-bptree" in discovered.discover(PARENT)


def test_cli_bptree_output() -> None:
    import contextlib
    import io
    app = axima_cli.CLI()
    db_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "db-bptree", "20"])
    assert code == 0
    data = json.loads(buf.getvalue())
    assert data["inserted"] == 20 and len(data["range_5_10"]) == 6


def test_mcp_tools_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-db-test")
    db_mcp.register(server)
    assert {"db_bptree", "db_table"} <= {t.name for t in server.tools}
    bp = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "db_bptree", "arguments": {"items": [
            {"key": 1, "value": "a"}, {"key": 2, "value": "b"}, {"key": 3, "value": "c"},
        ], "lo": 1, "hi": 2}},
    })
    data = json.loads(bp["result"]["content"][0]["text"])
    assert len(data["range"]) == 2


def main() -> int:
    tests = [test_cli_registered_and_discoverable, test_cli_bptree_output, test_mcp_tools_callable]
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
        print(f"[FAIL] axima-db integration: {failures} failed")
        return 1
    print("[PASS] axima-db integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
