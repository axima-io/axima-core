"""真实集成测试：axima-linalg 能被 Agent 通过 CLI/MCP 调用。"""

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
linalg_cli = _load_module("linalg_cli", os.path.join(HERE, "cli.py"))
linalg_mcp = _load_module("linalg_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    linalg_cli.register(app)
    assert {"linalg-cosine", "linalg-tfidf"} <= {c.name for c in app.commands}
    discovered = axima_cli.CLI()
    assert "linalg-cosine" in discovered.discover(PARENT)


def test_cli_cosine_output() -> None:
    import contextlib
    import io
    app = axima_cli.CLI()
    linalg_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "linalg-cosine", "1,0,0", "0,1,0"])
    assert code == 0
    assert json.loads(buf.getvalue())["cosine"] == 0.0


def test_mcp_tools_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-linalg-test")
    linalg_mcp.register(server)
    assert {"linalg_cosine", "linalg_tfidf"} <= {t.name for t in server.tools}
    cos = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "linalg_cosine", "arguments": {"a": [1, 2, 3], "b": [1, 2, 3]}},
    })
    assert abs(json.loads(cos["result"]["content"][0]["text"])["cosine"] - 1.0) < 1e-9
    tfidf = server.handle({
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "linalg_tfidf", "arguments": {}},
    })
    assert json.loads(tfidf["result"]["content"][0]["text"])["vocab_size"] > 0


def main() -> int:
    tests = [test_cli_registered_and_discoverable, test_cli_cosine_output, test_mcp_tools_callable]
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
        print(f"[FAIL] axima-linalg integration: {failures} failed")
        return 1
    print("[PASS] axima-linalg integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
