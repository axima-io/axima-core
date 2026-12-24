"""真实集成测试：axima-opt 能被 Agent 通过 CLI/MCP 调用。"""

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
opt_cli = _load_module("opt_cli", os.path.join(HERE, "cli.py"))
opt_mcp = _load_module("opt_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    opt_cli.register(app)
    assert {"opt-gd", "opt-knapsack", "opt-ga"} <= {c.name for c in app.commands}
    discovered = axima_cli.CLI()
    assert "opt-gd" in discovered.discover(PARENT)


def test_cli_gd_output() -> None:
    import contextlib
    import io
    app = axima_cli.CLI()
    opt_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "opt-gd"])
    assert code == 0
    data = json.loads(buf.getvalue())
    assert abs(data["point"][0] - 3.0) < 1e-3


def test_mcp_tools_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-opt-test")
    opt_mcp.register(server)
    assert {"opt_gd", "opt_knapsack", "opt_ga"} <= {t.name for t in server.tools}
    gd = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "opt_gd", "arguments": {"start": [0.0]}},
    })
    assert abs(json.loads(gd["result"]["content"][0]["text"])["point"][0] - 3.0) < 1e-3
    kn = server.handle({
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "opt_knapsack", "arguments": {}},
    })
    assert json.loads(kn["result"]["content"][0]["text"])["value"] == 220


def main() -> int:
    tests = [test_cli_registered_and_discoverable, test_cli_gd_output, test_mcp_tools_callable]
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
        print(f"[FAIL] axima-opt integration: {failures} failed")
        return 1
    print("[PASS] axima-opt integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
