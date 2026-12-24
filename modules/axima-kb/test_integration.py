"""真实集成测试：axima-kb 能被 Agent 通过 CLI/MCP 调用。"""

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
kb_cli = _load_module("kb_cli", os.path.join(HERE, "cli.py"))
kb_mcp = _load_module("kb_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    kb_cli.register(app)
    names = {c.name for c in app.commands}
    assert {"kb-build", "kb-query"} <= names
    discovered = axima_cli.CLI()
    assert "kb-build" in discovered.discover(PARENT)


def test_cli_build_and_query() -> None:
    import contextlib
    import io
    app = axima_cli.CLI()
    kb_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "kb-build"])
    assert code == 0
    data = json.loads(buf.getvalue())
    assert data["size"] == 7
    buf2 = io.StringIO()
    with contextlib.redirect_stdout(buf2):
        app.run(["axima", "kb-query", "Axima"])
    results = json.loads(buf2.getvalue())
    assert all(t["subject"] == "Axima" for t in results)


def test_mcp_tools_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-kb-test")
    kb_mcp.register(server)
    assert {"kb_build", "kb_query"} <= {t.name for t in server.tools}
    result = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "kb_build", "arguments": {"lines": ["Axima 使用 BM25 检索。", "Axima 提供压缩。"]}},
    })
    data = json.loads(result["result"]["content"][0]["text"])
    assert data["size"] == 2
    query = server.handle({
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "kb_query", "arguments": {"lines": ["Axima 使用 BM25 检索。"], "subject": "Axima"}},
    })
    results = json.loads(query["result"]["content"][0]["text"])
    assert len(results) == 1 and results[0]["predicate"] == "使用"


def main() -> int:
    tests = [test_cli_registered_and_discoverable, test_cli_build_and_query, test_mcp_tools_callable]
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
        print(f"[FAIL] axima-kb integration: {failures} failed")
        return 1
    print("[PASS] axima-kb integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
