"""真实集成测试：axima-compiler 能被 Agent 通过 CLI/MCP 调用。"""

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
compiler_cli = _load_module("compiler_cli", os.path.join(HERE, "cli.py"))
compiler_mcp = _load_module("compiler_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    compiler_cli.register(app)
    assert {"compile-run", "compile-bytecode"} <= {c.name for c in app.commands}
    discovered = axima_cli.CLI()
    assert "compile-run" in discovered.discover(PARENT)


def test_cli_run_output() -> None:
    import contextlib
    import io
    app = axima_cli.CLI()
    compiler_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "compile-run", "1+2*3"])
    assert code == 0
    data = json.loads(buf.getvalue())
    assert data["result"] == 7 and data["verified"] is True


def test_mcp_tools_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-compiler-test")
    compiler_mcp.register(server)
    assert {"compile_run", "compile_bytecode"} <= {t.name for t in server.tools}
    result = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "compile_run", "arguments": {"expression": "2^10"}},
    })
    data = json.loads(result["result"]["content"][0]["text"])
    assert data["result"] == 1024 and data["verified"] is True
    bc = server.handle({
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "compile_bytecode", "arguments": {"expression": "1+2"}},
    })
    assert len(json.loads(bc["result"]["content"][0]["text"])["bytecode"]) > 0


def main() -> int:
    tests = [test_cli_registered_and_discoverable, test_cli_run_output, test_mcp_tools_callable]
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
        print(f"[FAIL] axima-compiler integration: {failures} failed")
        return 1
    print("[PASS] axima-compiler integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
