"""axima-stats 的 axima-cli 插件."""
from __future__ import annotations
import json
from stats import mean, percentile, montecarlo_pi

def _cmd_stats(args) -> int:
    xs = [float(x) for x in args.extra] or [2, 4, 4, 4, 5, 5, 7, 9]
    print(json.dumps({"mean": mean(xs), "p50": percentile(xs, 50), "pi_est": montecarlo_pi(10000, 1)}, ensure_ascii=False, indent=2))
    return 0


def register(cli):
    cli.register(__import__("cli").Command("stats-summary", "Descriptive stats", _cmd_stats, "axima-stats"))
