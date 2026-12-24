"""真实集成测试：axima-info 能被 Agent 通过 CLI/MCP 调用。"""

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
info_cli = _load_module("info_cli", os.path.join(HERE, "cli.py"))
info_mcp = _load_module("info_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    info_cli.register(app)
    assert {"info-entropy", "info-mi"} <= {c.name for c in app.commands}
    discovered = axima_cli.CLI()
    assert "info-entropy" in discovered.discover(PARENT)


def test_cli_entropy_output() -> None:
    import contextlib
    import io
    app = axima_cli.CLI()
    info_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "info-entropy"])
    assert code == 0
    assert json.loads(buf.getvalue())["entropy_bits"] > 0


def test_mcp_tools_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-info-test")
    info_mcp.register(server)
    assert {"info_entropy", "info_mi", "info_kl"} <= {t.name for t in server.tools}
    ent = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "info_entropy", "arguments": {"items": ["a", "b", "c", "d"]}},
    })
    assert json.loads(ent["result"]["content"][0]["text"])["entropy_bits"] == 2.0
    mi = server.handle({
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "info_mi", "arguments": {"pairs": [["a", "x"], ["b", "y"]]}},
    })
    assert json.loads(mi["result"]["content"][0]["text"])["I_XY"] >= 0


def main() -> int:
    tests = [test_cli_registered_and_discoverable, test_cli_entropy_output, test_mcp_tools_callable]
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
        print(f"[FAIL] axima-info integration: {failures} failed")
        return 1
    print("[PASS] axima-info integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
