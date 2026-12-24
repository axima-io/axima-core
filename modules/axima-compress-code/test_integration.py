"""真实集成测试：证明 axima-compress-code 能被 Agent 通过 CLI/MCP 调用。"""

from __future__ import annotations

import importlib.util
import json
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(PARENT, "axima-cli"))
sys.path.insert(0, os.path.join(PARENT, "axima-mcp"))


def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


code_cli = _load_module("code_cli", os.path.join(HERE, "cli.py"))
code_mcp = _load_module("code_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_dispatchable() -> None:
    from cli import CLI
    app = CLI()
    code_cli.register(app)
    assert "code-skeleton" in {c.name for c in app.commands}


def test_cli_discover_finds_plugin() -> None:
    from cli import CLI
    app = CLI()
    registered = app.discover(PARENT)
    assert "code-skeleton" in registered, f"discover 未加载：{registered}"


def test_cli_skeleton_output() -> None:
    import contextlib
    import io
    from cli import CLI
    app = CLI()
    code_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "code-skeleton"])
    assert code == 0
    data = json.loads(buf.getvalue())
    assert len(data["symbols"]) >= 5


def test_mcp_tools_callable() -> None:
    from mcp import MCPServer
    server = MCPServer(name="axima-code-test")
    code_mcp.register(server)
    assert "code_skeleton" in {t.name for t in server.tools}
    result = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "code_skeleton", "arguments": {"source": "def f(x: int) -> int:\n    return x + 1\n"}},
    })
    data = json.loads(result["result"]["content"][0]["text"])
    assert "f" in data["symbols"]
    assert "def f(x: int) -> int: ..." in "\n".join(data["lines"])


def main() -> int:
    tests = [
        test_cli_registered_and_dispatchable,
        test_cli_discover_finds_plugin,
        test_cli_skeleton_output,
        test_mcp_tools_callable,
    ]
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
        print(f"[FAIL] axima-compress-code integration: {failures} failed")
        return 1
    print("[PASS] axima-compress-code integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
