"""真实集成测试：axima-benchmark 能被 Agent 通过 CLI/MCP 调用。"""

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
bench_cli = _load_module("bench_cli", os.path.join(HERE, "cli.py"))
bench_mcp = _load_module("bench_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    bench_cli.register(app)
    assert "bench-measure" in {c.name for c in app.commands}
    discovered = axima_cli.CLI()
    assert "bench-measure" in discovered.discover(PARENT)


def test_cli_measure_output() -> None:
    import contextlib
    import io
    app = axima_cli.CLI()
    bench_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "bench-measure", "5"])
    assert code == 0
    data = json.loads(buf.getvalue())
    assert 0 <= data["fidelity"] <= 1


def test_mcp_tools_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-benchmark-test")
    bench_mcp.register(server)
    assert "bench_measure" in {t.name for t in server.tools}
    result = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "bench_measure", "arguments": {
            "lines": ["Axima 可验证压缩", "零模型零成本", "CJK 分词"], "budget": 2,
        }},
    })
    data = json.loads(result["result"]["content"][0]["text"])
    assert 0 <= data["fidelity"] <= 1 and data["algorithm"] == "top-k"


def main() -> int:
    tests = [test_cli_registered_and_discoverable, test_cli_measure_output, test_mcp_tools_callable]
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
        print(f"[FAIL] axima-benchmark integration: {failures} failed")
        return 1
    print("[PASS] axima-benchmark integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
