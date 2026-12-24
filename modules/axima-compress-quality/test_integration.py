"""真实集成测试：axima-compress-quality 能被 Agent 通过 CLI/MCP 调用。"""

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
quality_cli = _load_module("quality_cli", os.path.join(HERE, "cli.py"))
quality_mcp = _load_module("quality_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    quality_cli.register(app)
    assert "quality-compare" in {c.name for c in app.commands}
    discovered = axima_cli.CLI()
    assert "quality-compare" in discovered.discover(PARENT)


def test_cli_compare_output() -> None:
    import contextlib
    import io
    app = axima_cli.CLI()
    quality_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "quality-compare", "3"])
    assert code == 0
    data = json.loads(buf.getvalue())
    assert data["new_fidelity"] >= data["old_fidelity"]


def test_mcp_tool_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-quality-test")
    quality_mcp.register(server)
    assert "quality_compare" in {t.name for t in server.tools}
    result = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "quality_compare", "arguments": {
            "lines": ["alpha beta gamma", "beta gamma delta", "epsilon zeta"], "budget": 2,
        }},
    })
    data = json.loads(result["result"]["content"][0]["text"])
    assert data["new_fidelity"] >= data["old_fidelity"]
    assert "improvement" in data


def main() -> int:
    tests = [test_cli_registered_and_discoverable, test_cli_compare_output, test_mcp_tool_callable]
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
        print(f"[FAIL] axima-compress-quality integration: {failures} failed")
        return 1
    print("[PASS] axima-compress-quality integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
