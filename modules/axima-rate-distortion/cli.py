"""axima-rate-distortion 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
from typing import Any

from rd import rate_distortion_curve, verify_codebook_bound


def _cmd_rd(args) -> int:
    extra = list(args.extra)
    if extra and extra[0] == "curve":
        budgets = [int(x) for x in extra[1:]] or [2, 4, 6, 8]
        units = [
            "Axima 可验证压缩引擎 零模型零成本",
            "确定性信息单元切分 保留文件路径",
            "语义指纹去重 避免重复保留重叠信息",
            "贪心最大覆盖 提升预算内信息覆盖",
            "CLI 与 MCP 宿主 真实集成测试",
            "率失真下界 码簿穷举验证",
            "上下文压缩 保留关键状态",
            "诚实报告 实测数字不虚报",
            "错误恢复 循环检测",
            "工作集大小 窗口预算",
        ]
        data: Any = rate_distortion_curve(units, budgets)
    else:
        k = int(extra[0]) if extra else 2
        n = int(extra[1]) if len(extra) > 1 else 3
        m = int(extra[2]) if len(extra) > 2 else 2
        data = verify_codebook_bound(k, n, m)
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0


class _Command:
    def __init__(self, name, description, handler, module):
        self.name = name
        self.description = description
        self.handler = handler
        self.module = module

    def to_dict(self):
        return {"name": self.name, "description": self.description, "module": self.module}


def register(cli: Any) -> None:
    cli.register(_Command(
        "rd-bound",
        "率失真下界穷举验证或经验曲线（参数 K n m 或 curve b1 b2 ...）",
        _cmd_rd,
        "axima-rate-distortion",
    ))
