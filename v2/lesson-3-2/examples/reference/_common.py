"""lesson-3-2 参考示例公共工具。"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

LESSON_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = LESSON_ROOT / ".env"
load_dotenv(ENV_FILE)


def get_api_key() -> str:
    return (os.getenv("DASHSCOPE_API_KEY") or "").strip()


def thread_config(thread_id: str) -> dict:
    """LangGraph checkpoint / 人机协作用的 thread_id 配置。"""
    return {"configurable": {"thread_id": thread_id}}


def print_log(state: dict, *, label: str = "state") -> None:
    log = state.get("log") or []
    print(f"【{label}】log =", " -> ".join(log) if log else "(empty)")
