"""真实样本：一个带类型注解与 docstring 的小模块 / Real sample module."""

import os
from typing import Dict, List


class Cache:
    """Simple in-memory cache."""

    def __init__(self, capacity: int = 100) -> None:
        self.capacity = capacity
        self.data: Dict[str, str] = {}

    def get(self, key: str) -> str | None:
        """Return value for key."""
        return self.data.get(key)

    def put(self, key: str, value: str) -> None:
        self.data[key] = value


def load_config(path: str) -> Dict[str, str]:
    """Load a config from disk."""
    with open(path, "r", encoding="utf-8") as handle:
        return dict(line.split("=", 1) for line in handle if "=" in line)
