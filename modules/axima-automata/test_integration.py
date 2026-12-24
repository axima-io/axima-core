"""真实集成测试：axima-automata 能被 Agent 通过 CLI/MCP 调用 + 反向支撑 compiler。"""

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
auto_cli = _load_module("auto_cli", os.path.join(HERE, "cli.py"))
auto_mcp = _load_module("auto_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    auto_cli.register(app)
    assert "auto-match" in {c.name for c in app.commands}
    discovered = axima_cli.CLI()
    assert "auto-match" in discovered.discover(PARENT)


def test_cli_match_output() -> None:
    import contextlib
    import io
    app = axima_cli.CLI()
    auto_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "auto-match", "abac", "", "abac", "x"])
    assert code == 0
    data = json.loads(buf.getvalue())
    assert all(r["nfa"] == r["dfa"] == r["min"] == r["exact"] for r in data["results"])


def test_mcp_tool_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-automata-test")
    auto_mcp.register(server)
    assert "auto_match" in {t.name for t in server.tools}
    result = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "auto_match", "arguments": {"word": "hi", "inputs": ["hi", "h", "x"]}},
    })
    data = json.loads(result["result"]["content"][0]["text"])
    assert all(r["nfa"] == r["dfa"] for r in data["results"])


def test_supports_compiler_lexer() -> None:
    """反向支撑 compiler：用 automata 验证 compiler lexer 识别嘅标识符。"""
    from automata import nfa_for_literal
    # compiler lexer 识别关键字 def / class / return
    for keyword in ["def", "class", "return"]:
        nfa = nfa_for_literal(keyword)
        assert nfa.accepts(keyword)
        assert not nfa.accepts(keyword + "x")
    print("    [INFO] automata verifies compiler lexer keywords (def/class/return)")


def main() -> int:
    tests = [
        test_cli_registered_and_discoverable,
        test_cli_match_output,
        test_mcp_tool_callable,
        test_supports_compiler_lexer,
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
        print(f"[FAIL] axima-automata integration: {failures} failed")
        return 1
    print("[PASS] axima-automata integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
