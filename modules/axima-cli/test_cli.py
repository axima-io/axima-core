"""统一测试入口 / Unified test entry point.

运行 axima-cli 全部测试，全部通过则打印
``[PASS] axima-cli all tests passed``。

纯标准库（unittest 风格断言，零第三方依赖），使用临时目录。
Pure standard library (unittest-style assertions, zero third-party deps),
temporary directories only.

运行方式 / Run::

    py test_cli.py
    python test_cli.py
"""

from __future__ import annotations

import argparse
import os
import sys
import tempfile
import traceback

# 确保同目录模块可直接导入 / Ensure sibling imports.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cli import CLI, Command, VERSION


def test_builtin_commands() -> None:
    cli = CLI()
    names = [c.name for c in cli.commands]
    assert "help" in names
    assert "list" in names
    assert "version" in names


def test_register_and_run() -> None:
    cli = CLI()

    def handler(args: argparse.Namespace) -> int:
        print("called", args.extra)
        return 0

    cli.register(Command("greet", "Greet", handler, "demo"))
    assert any(c.name == "greet" for c in cli.commands)
    assert cli.run(["axima", "greet", "a", "b"]) == 0


def test_decorator_registration() -> None:
    cli = CLI()

    @cli.command("ping", "Ping")
    def ping(args: argparse.Namespace) -> int:
        return 0

    assert any(c.name == "ping" for c in cli.commands)


def test_unknown_command_returns_2() -> None:
    cli = CLI()
    assert cli.run(["axima", "does-not-exist"]) == 2


def test_no_args_prints_help() -> None:
    cli = CLI()
    assert cli.run(["axima"]) == 0


def test_help_text_contains_commands() -> None:
    text = CLI().help_text()
    assert "help" in text
    assert "list" in text
    assert "usage:" in text


def test_discover_loads_plugin() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        mod = os.path.join(tmp, "axima-demo")
        os.makedirs(mod)
        with open(os.path.join(mod, "cli.py"), "w", encoding="utf-8") as f:
            f.write(
                "def register(cli):\n"
                "    cli.register(__import__('cli').Command('demo-cmd', 'Demo', lambda a: 0, 'demo'))\n"
            )
        cli = CLI()
        found = cli.discover(tmp)
        assert "demo-cmd" in found
        assert any(c.name == "demo-cmd" for c in cli.commands)


def test_discover_skips_broken_plugin() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        mod = os.path.join(tmp, "axima-broken")
        os.makedirs(mod)
        with open(os.path.join(mod, "cli.py"), "w", encoding="utf-8") as f:
            f.write("this is not valid python !!!\n")
        cli = CLI()
        found = cli.discover(tmp)
        assert found == []


def test_version() -> None:
    cli = CLI()
    assert cli.run(["axima", "version"]) == 0


def main() -> int:
    tests = [
        test_builtin_commands,
        test_register_and_run,
        test_decorator_registration,
        test_unknown_command_returns_2,
        test_no_args_prints_help,
        test_help_text_contains_commands,
        test_discover_loads_plugin,
        test_discover_skips_broken_plugin,
        test_version,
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
        print(f"[FAIL] axima-cli: {failures} test(s) failed")
        return 1
    print("[PASS] axima-cli all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
