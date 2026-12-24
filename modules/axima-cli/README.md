<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-cli · Axima 统一命令行入口

把分散的 Axima 模块聚合成一个命令入口。

## 这是什么 / What is it

**中文**：`axima-cli` 是 Axima 系列的统一命令行入口。42 个模块各自为政，本模块提供命令注册表与分发：内置 `help` / `list` / `version`，可用装饰器或 `register()` 加入新命令，也可用 `discover()` 扫描磁盘上的 `axima-*` 仓库加载其 `cli.py` 插件。

**English**: `axima-cli` is the unified command entry for the Axima series. It provides a command registry and dispatcher with built-in `help` / `list` / `version`, supports adding commands via decorator or `register()`, and can `discover()` plugins from `axima-*` repo directories.

## 如何使用 / How to use

**中文**：

```python
from cli import CLI, Command

cli = CLI()
cli.register(Command("greet", "Greet someone", lambda args: 0, "demo"))
cli.run(["axima", "list"])
```

装饰器方式 / Decorator:

```python
@cli.command("ping", "Ping")
def ping(args):
    return 0
```

命令行 / CLI:

```bash
python cli.py help
python cli.py list
python cli.py version
```

**English**: Register commands with `Command` or the `@cli.command` decorator, dispatch with `cli.run(argv)`.

## 模块发现 / Plugin discovery

**中文**：`cli.discover(root)` 会扫描 `root` 下的 `axima-*` 目录，若其 `cli.py` 定义了 `register(cli)` 函数就调用它注册命令。加载失败的插件会被跳过，不影响主体。

**English**: `cli.discover(root)` scans `axima-*` directories under `root` and calls `register(cli)` in each `cli.py` if present. Broken plugins are skipped.

## 安全 / Safety

**中文**：`discover()` 会通过 `exec` 加载插件代码——**只对可信目录使用**（例如你自己的 Axima 仓库目录），不要指向不受信任的路径。命令 handler 只在注册时由你提供，CLI 不会执行任意用户输入的命令。

**English**: `discover()` uses `exec` to load plugin code — **only use it on trusted directories** (e.g. your own Axima repos), never untrusted paths. Command handlers are provided by you at registration time; the CLI never executes arbitrary user input.

## 免费 / Free

**中文**：Axima 全系列完全免费，不收取任何费用。

**English**: The entire Axima series is free, with no charges.

## 许可 / License

MIT © 2026 alanchan-io
