"""Logging to console-captured output and logs/framework.log."""
from __future__ import annotations

import logging

from config.settings import LOG_DIR


def get_logger(name: str) -> logging.Logger:
    root = logging.getLogger("framework")
    if not root.handlers:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        handler = logging.FileHandler(LOG_DIR / "framework.log", encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
        root.addHandler(handler)
        root.setLevel(logging.INFO)
    return root.getChild(name)
