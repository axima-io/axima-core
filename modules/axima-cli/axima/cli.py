"""Axima 统一命令行入口 / Axima unified CLI.

把分散的 Axima 模块聚合成一个命令入口。命令通过注册表加入，
内置命令提供 help/list/version。可选用 ``discover`` 从磁盘扫描
``axima-*`` 仓库目录下的 ``cli.py`` 注册命令。

Unify the scattered Axima modules into one command entry point. Commands are
added via a registry; built-ins provide help/list/version. Optionally
``discover`` scans ``axima-*`` repo directories for a ``cli.py`` to register.

标准库实现，零重依赖 / Standard library only, no heavy deps.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

VERSION = "0.1.0"

Handler = Callable[[argparse.Namespace], int]


@dataclass
class Command:
    """一个 CLI 命令 / A CLI command."""

    name: str
    description: str
    handler: Handler
    module: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """转为字典 / Convert to a dict."""
        return {"name": self.name, "description": self.description, "module": self.module}


class CLI:
    """命令注册表与分发 / Command registry and dispatch."""

    def __init__(self, prog: str = "axima") -> None:
        self.prog = prog
        self._commands: Dict[str, Command] = {}
        self._register_builtins()

    def _register_builtins(self) -> None:
        self.register(Command("help", "Show this help", self._cmd_help, "core"))
        self.register(Command("list", "List all commands", self._cmd_list, "core"))
        self.register(Command("version", "Show Axima CLI version", self._cmd_version, "core"))

    def register(self, command: Command) -> Command:
        """注册命令；同名覆盖 / Register a command; duplicate name overwrites."""
        self._commands[command.name] = command
        return command

    def command(self, name: str, description: str, module: str = "") -> Callable[[Handler], Handler]:
        """装饰器方式注册命令 / Decorator to register a command."""
        def decorator(fn: Handler) -> Handler:
            self.register(Command(name, description, fn, module))
            return fn
        return decorator

    @property
    def commands(self) -> List[Command]:
        """所有命令（按名排序）/ All commands (sorted by name)."""
        return [self._commands[k] for k in sorted(self._commands)]

    def _cmd_help(self, args: argparse.Namespace) -> int:
        print(self.help_text())
        return 0

    def _cmd_list(self, args: argparse.Namespace) -> int:
        for cmd in self.commands:
            print(f"{cmd.name:16} {cmd.description}  [{cmd.module}]")
        return 0

    def _cmd_version(self, args: argparse.Namespace) -> int:
        print(f"{self.prog} {VERSION}")
        return 0

    def help_text(self) -> str:
        """生成帮助文本 / Build help text."""
        lines = [f"usage: {self.prog} <command> [args]", "", "commands:"]
        for cmd in self.commands:
            lines.append(f"  {cmd.name:16} {cmd.description}")
        return "\n".join(lines)

    def discover(self, root: str | Path, pattern: str = "axima-*") -> List[str]:
        """从磁盘扫描模块目录并尝试注册其 ``cli.py``。

        每个模块的 ``cli.py`` 若定义 ``register(cli)`` 函数，则调用它注册命令。
        扫描失败（无 cli.py / 导入错误）会被跳过，不影响其它模块。
        Scan repo directories for ``cli.py``; if it defines ``register(cli)``,
        call it. Failures are skipped so one bad module doesn't break others.
        """
        registered: List[str] = []
        base = Path(root)
        for directory in sorted(base.glob(pattern)):
            cli_file = directory / "cli.py"
            if not cli_file.exists():
                continue
            try:
                ns: Dict[str, Any] = {"__name__": "_axima_plugin"}
                exec(compile(cli_file.read_text(encoding="utf-8"), str(cli_file), "exec"), ns)
                register_fn = ns.get("register")
                if callable(register_fn):
                    before = set(self._commands)
                    register_fn(self)
                    registered.extend(set(self._commands) - before)
            except Exception:
                # 插件加载失败不影响 CLI 主体 / A broken plugin must not break the CLI.
                continue
        return registered

    def run(self, argv: Optional[List[str]] = None) -> int:
        """解析并执行 / Parse and dispatch.

        ``argv`` 为完整参数列表（含程序名），默认取 ``sys.argv``。
        ``argv`` is the full argument list (incl. program name), defaults to sys.argv.
        """
        args_list = list(sys.argv if argv is None else argv)
        if len(args_list) < 2:
            print(self.help_text())
            return 0
        name = args_list[1]
        if name not in self._commands:
            print(f"{self.prog}: unknown command: {name}", file=sys.stderr)
            print(self.help_text(), file=sys.stderr)
            return 2
        command = self._commands[name]
        # 用 argparse 解析剩余参数（兼容 --key value）/ Parse remaining args with argparse.
        parser = argparse.ArgumentParser(prog=f"{self.prog} {name}", description=command.description)
        parser.add_argument("extra", nargs="*", help="command arguments")
        parsed = parser.parse_args(args_list[2:])
        return int(command.handler(parsed) or 0)


def main() -> int:
    """默认入口 / Default entry point."""
    cli = CLI()
    return cli.run()
