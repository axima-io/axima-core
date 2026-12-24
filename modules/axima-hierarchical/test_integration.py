"""真实集成测试：axima-hierarchical 能被 Agent 通过 CLI/MCP 调用。"""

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
hier_cli = _load_module("hier_cli", os.path.join(HERE, "cli.py"))
hier_mcp = _load_module("hier_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    hier_cli.register(app)
    assert "hier-view" in {c.name for c in app.commands}
    discovered = axima_cli.CLI()
    assert "hier-view" in discovered.discover(PARENT)


def test_cli_view_output() -> None:
    import contextlib
    import io
    app = axima_cli.CLI()
    hier_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "hier-view", "4"])
    assert code == 0
    data = json.loads(buf.getvalue())
    assert data["budget"] in (1, 2, 4, 6, 8)


def test_mcp_tools_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-hier-test")
    hier_mcp.register(server)
    assert {"hier_view", "hier_progressive"} <= {t.name for t in server.tools}
    text = "# 标题\n- 要点\n这是细节描述内容比较长。"
    result = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "hier_view", "arguments": {"text": text, "budget": 2}},
    })
    data = json.loads(result["result"]["content"][0]["text"])
    assert len(data["units"]) == 2
    prog = server.handle({
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "hier_progressive", "arguments": {"text": text, "budgets": [1, 2, 3]}},
    })
    assert json.loads(prog["result"]["content"][0]["text"])["monotonic"] is True


def main() -> int:
    tests = [test_cli_registered_and_discoverable, test_cli_view_output, test_mcp_tools_callable]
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
        print(f"[FAIL] axima-hierarchical integration: {failures} failed")
        return 1
    print("[PASS] axima-hierarchical integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
