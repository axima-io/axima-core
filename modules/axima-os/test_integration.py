"""真实集成测试：axima-os 能被 Agent 通过 CLI/MCP 调用。"""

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
os_cli = _load_module("os_cli", os.path.join(HERE, "cli.py"))
os_mcp = _load_module("os_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    os_cli.register(app)
    assert {"os-schedule", "os-memory"} <= {c.name for c in app.commands}
    discovered = axima_cli.CLI()
    assert "os-schedule" in discovered.discover(PARENT)


def test_cli_schedule_output() -> None:
    import contextlib
    import io
    app = axima_cli.CLI()
    os_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "os-schedule", "sjf"])
    assert code == 0
    data = json.loads(buf.getvalue())
    assert data["order"] == ["P1", "P3", "P2"]


def test_mcp_tools_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-os-test")
    os_mcp.register(server)
    assert {"os_schedule", "os_memory"} <= {t.name for t in server.tools}
    sched = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "os_schedule", "arguments": {
            "algorithm": "fcfs",
            "processes": [{"pid": "A", "arrival": 0, "burst": 3}, {"pid": "B", "arrival": 1, "burst": 2}],
        }},
    })
    assert json.loads(sched["result"]["content"][0]["text"])["order"] == ["A", "B"]
    mem = server.handle({
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "os_memory", "arguments": {"strategy": "best", "total": 50}},
    })
    assert json.loads(mem["result"]["content"][0]["text"])["valid"] is True


def main() -> int:
    tests = [test_cli_registered_and_discoverable, test_cli_schedule_output, test_mcp_tools_callable]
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
        print(f"[FAIL] axima-os integration: {failures} failed")
        return 1
    print("[PASS] axima-os integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
