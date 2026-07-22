"""lesson-3-3 参考示例公共工具。"""

from __future__ import annotations

import json
import os
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any, Literal

from dotenv import load_dotenv
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import BaseTool

LESSON_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = LESSON_ROOT / ".env"
load_dotenv(ENV_FILE)

VerboseMode = Literal["agent", "debug"] | None

# 教学用天气假数据（与 3-1 function calling 示例一致，便于对照）
WEATHER_DB: dict[str, str] = {
    "北京": "晴 18°C，北风 2 级",
    "上海": "多云 22°C，东南风 1 级",
    "杭州": "小雨 20°C，微风",
    "深圳": "阴 26°C，湿度较高",
    "广州": "雷阵雨 28°C，出门带伞",
}


def get_api_key() -> str:
    return (os.getenv("DASHSCOPE_API_KEY") or "").strip()


def build_llm() -> ChatTongyi:
    key = get_api_key()
    if not key:
        raise RuntimeError("未配置 DASHSCOPE_API_KEY")
    return ChatTongyi(
        model=os.getenv("DASHSCOPE_LLM_MODEL", "qwen-plus"),
        temperature=0,
        api_key=key,
    )


def default_system_prompt() -> str:
    return (
        "你是实用助手。需要查天气、算数、看时间时请调用对应工具；"
        "根据工具返回组织简洁中文回答。不要编造工具未返回的数据。"
    )


def run_tool_loop(
    llm: ChatTongyi,
    messages: list[BaseMessage],
    tools: Sequence[BaseTool],
    *,
    max_rounds: int = 8,
    verbose: VerboseMode = "agent",
    safe_tools: bool = False,
) -> str:
    """bind_tools 循环；safe_tools=True 时工具异常转为 Observation 文本。"""
    tool_map = {t.name: t for t in tools}
    bound = llm.bind_tools(list(tools))

    for round_i in range(1, max_rounds + 1):
        if verbose == "debug":
            print(f"\n{'=' * 50}\n[DEBUG] 第 {round_i} 轮 — 调用模型")
            _debug_print_messages(messages)

        ai: AIMessage = bound.invoke(messages)
        messages.append(ai)

        if verbose == "debug" and ai.content:
            print("[DEBUG] 模型文本:", ai.content)

        if not getattr(ai, "tool_calls", None):
            if verbose in ("agent", "debug"):
                print(f"  第 {round_i} 轮 → 直接回答:", ai.content)
            return str(ai.content)

        for tc in ai.tool_calls:
            name, args, tid = tc["name"], tc["args"], tc["id"]
            if verbose == "agent":
                print(f"  第 {round_i} 轮 → 调用工具 {name}({args})")
            elif verbose == "debug":
                print(f"[DEBUG] tool_call: {json.dumps({'name': name, 'args': args}, ensure_ascii=False)}")

            if safe_tools:
                out = _safe_invoke(tool_map[name], args)
            else:
                out = tool_map[name].invoke(args)

            if verbose == "agent":
                print("           Observation:", out)
            elif verbose == "debug":
                print("[DEBUG] Observation:", out)

            messages.append(ToolMessage(content=str(out), tool_call_id=tid))

    return "已达到最大工具轮次。"


def _safe_invoke(tool: BaseTool, args: dict[str, Any]) -> str:
    try:
        return str(tool.invoke(args))
    except Exception as exc:  # noqa: BLE001
        return f"工具执行失败（已捕获）: {type(exc).__name__}: {exc}"


def _debug_print_messages(messages: list[BaseMessage]) -> None:
    for i, m in enumerate(messages, start=1):
        role = type(m).__name__
        content = getattr(m, "content", "")
        extra = ""
        if isinstance(m, AIMessage) and getattr(m, "tool_calls", None):
            extra = f" tool_calls={m.tool_calls!r}"
        preview = str(content)[:120].replace("\n", " ")
        print(f"  [{i}] {role}: {preview}{extra}")


def run_agent(
    user_text: str,
    tools: Sequence[BaseTool],
    *,
    system: str | None = None,
    max_rounds: int = 8,
    verbose: VerboseMode = "agent",
    safe_tools: bool = False,
) -> str:
    llm = build_llm()
    messages = [
        SystemMessage(content=system or default_system_prompt()),
        HumanMessage(content=user_text),
    ]
    return run_tool_loop(
        llm, messages, tools, max_rounds=max_rounds, verbose=verbose, safe_tools=safe_tools
    )


def demo_weather_offline(user_text: str) -> None:
    print("【天气 Agent · 离线演示】")
    print("  用户:", user_text)
    cities = [c for c in WEATHER_DB if c in user_text]
    if not cities and "天气" in user_text:
        cities = ["杭州"]
    if len(cities) >= 2:
        for i, c in enumerate(cities[:2], start=1):
            print(f"  第 {i} 轮 → get_weather({{'city': '{c}'}})")
            print("           Observation:", WEATHER_DB[c])
        print(f"  第 {len(cities[:2]) + 1} 轮 → 直接回答: 对比后简要结论（示意）。")
    elif len(cities) == 1:
        c = cities[0]
        print(f"  第 1 轮 → get_weather({{'city': '{c}'}})")
        print("           Observation:", WEATHER_DB[c])
        print(f"  第 2 轮 → 直接回答: {c}天气见 Observation（示意）。")
    else:
        print("  第 1 轮 → 直接回答: 请告诉我城市名，例如「杭州天气怎么样」。")


def demo_multi_tool_offline(user_text: str) -> None:
    print("【多工具 · 离线演示】")
    print("  用户:", user_text)
    print("  第 1 轮 → get_weather({'city': '北京'})")
    print("           Observation:", WEATHER_DB["北京"])
    print("  第 2 轮 → calculator({'expression': '(23*17)+49'})")
    print("           Observation: 440")
    print("  第 3 轮 → get_current_time({})")
    print("           Observation: <当前服务器时间>")
    print("  第 4 轮 → 直接回答: 北京晴 18°C；计算结果 440；当前时间见 Observation。")
