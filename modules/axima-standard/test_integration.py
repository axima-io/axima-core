"""真实集成测试：axima-standard 能被 Agent 通过 CLI/MCP 调用。"""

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
std_cli = _load_module("std_cli", os.path.join(HERE, "cli.py"))
std_mcp = _load_module("std_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    std_cli.register(app)
    assert {"std-grade", "std-cert"} <= {c.name for c in app.commands}
    discovered = axima_cli.CLI()
    assert "std-grade" in discovered.discover(PARENT)


def test_cli_grade_output() -> None:
    import contextlib
    import io
    app = axima_cli.CLI()
    std_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "std-grade", "0.95"])
    assert code == 0
    assert json.loads(buf.getvalue())["grade"] == "A"


def test_mcp_tools_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-standard-test")
    std_mcp.register(server)
    assert {"std_grade", "std_cert"} <= {t.name for t in server.tools}
    result = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "std_grade", "arguments": {"coverage": 0.8}},
    })
    assert json.loads(result["result"]["content"][0]["text"])["grade"] == "B"


def main() -> int:
    tests = [test_cli_registered_and_discoverable, test_cli_grade_output, test_mcp_tools_callable]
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
        print(f"[FAIL] axima-standard integration: {failures} failed")
        return 1
    print("[PASS] axima-standard integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
