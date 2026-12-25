"""真实集成测试：axima-cmp-bench 能被 Agent 通过 CLI/MCP 调用。"""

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
cb_cli = _load_module("cb_cli", os.path.join(HERE, "cli.py"))
cb_mcp = _load_module("cb_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    cb_cli.register(app)
    assert "cmp-bench" in {c.name for c in app.commands}
    discovered = axima_cli.CLI()
    assert "cmp-bench" in discovered.discover(PARENT)


def test_cli_benchmark_output() -> None:
    app = axima_cli.CLI()
    cb_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "cmp-bench"])
    assert code == 0
    data = json.loads(buf.getvalue())
    assert data["task_count"] == 5 and len(data["results"]) >= 5


def test_mcp_tool_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-cb-test")
    cb_mcp.register(server)
    assert "cmp_bench" in {t.name for t in server.tools}
    tasks = [{"name": "t1", "steps": ["key_needle_123 here", "noise a b c d", "more noise e f g"], "needles": ["key_needle_123"]}]
    r = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "cmp_bench", "arguments": {
            "tasks": tasks, "budgets": [3], "strategies": ["full", "keep_last_n"],
        }},
    })
    data = json.loads(r["result"]["content"][0]["text"])
    assert len(data["results"]) == 2
    keep_row = [x for x in data["results"] if x["strategy"] == "keep_last_n"][0]
    assert keep_row["solve_rate"] == 0.0 and keep_row["lost_vs_full"] == ["t1"]


def main() -> int:
    tests = [test_cli_registered_and_discoverable, test_cli_benchmark_output, test_mcp_tool_callable]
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
        print(f"[FAIL] axima-cmp-bench integration: {failures} failed")
        return 1
    print("[PASS] axima-cmp-bench integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
