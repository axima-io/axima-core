"""真实集成测试：axima-diff 能被 Agent 通过 CLI/MCP 调用。"""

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
diff_cli = _load_module("diff_cli", os.path.join(HERE, "cli.py"))
diff_mcp = _load_module("diff_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    diff_cli.register(app)
    assert "diff-texts" in {c.name for c in app.commands}
    discovered = axima_cli.CLI()
    assert "diff-texts" in discovered.discover(PARENT)


def test_cli_diff_output() -> None:
    import contextlib
    import io
    app = axima_cli.CLI()
    diff_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "diff-texts"])
    assert code == 0
    data = json.loads(buf.getvalue())
    assert data["verified"] is True


def test_mcp_tool_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-diff-test")
    diff_mcp.register(server)
    assert "diff_patch" in {t.name for t in server.tools}
    result = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "diff_patch", "arguments": {
            "a": "a\nb\nc", "b": "a\nx\nc",
        }},
    })
    data = json.loads(result["result"]["content"][0]["text"])
    assert data["verified"] is True and data["restored"] is True


def main() -> int:
    tests = [test_cli_registered_and_discoverable, test_cli_diff_output, test_mcp_tool_callable]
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
        print(f"[FAIL] axima-diff integration: {failures} failed")
        return 1
    print("[PASS] axima-diff integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
