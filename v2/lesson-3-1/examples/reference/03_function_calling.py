"""
知识点：平台托管搜索 vs 本地 Function Calling；schema、tool_calls、ToolMessage 回填。

运行（在 lesson-3-1 目录）：
  uv run python examples/reference/03_function_calling.py
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langchain_core.tools import tool
from langchain_core.utils.function_calling import convert_to_openai_tool

_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(_ROOT / ".env")

USER_QUESTION_A = "用一句话说：杭州今天天气怎样？（需要查实时信息）"
USER_QUESTION_B = "杭州今天天气怎么样？"


def get_api_key() -> str:
    return (os.getenv("DASHSCOPE_API_KEY") or "").strip()


def build_llm(*, enable_search: bool = False) -> ChatTongyi:
    key = get_api_key()
    if not key:
        raise RuntimeError("未配置 DASHSCOPE_API_KEY")
    model_kwargs = {"enable_search": True} if enable_search else {}
    return ChatTongyi(
        model=os.getenv("DASHSCOPE_LLM_MODEL", "qwen-plus"),
        temperature=0,
        api_key=key,
        model_kwargs=model_kwargs,
    )


@tool
def get_weather(city: str) -> str:
    """查询城市天气（教学用假数据）。"""
    data = {"北京": "晴 18°C", "上海": "多云 22°C", "杭州": "小雨 20°C"}
    return data.get(city, f"{city}：暂无数据")


def build_tools_schema() -> list[dict]:
    schema = convert_to_openai_tool(get_weather)
    return [schema]


def demo_a_platform_search() -> None:
    """A 类：通义千问平台内置联网搜索（enable_search），执行在云端。"""
    print("【A · 平台内置 enable_search】")
    print('  llm = ChatTongyi(..., model_kwargs={"enable_search": True})')
    print("  用户问：", USER_QUESTION_A)

    llm = build_llm(enable_search=True)
    ai: AIMessage = llm.invoke([HumanMessage(content=USER_QUESTION_A)])

    tool_calls = getattr(ai, "tool_calls", None) or []
    print("  tool_calls:", tool_calls if tool_calls else "（通常无，搜索在云端完成）")
    print("  最终回答:", ai.content)


def demo_b_local_tool() -> None:
    """B 类：本地 Python @tool，应用层执行 + ToolMessage 回填。"""
    print("【B · 本地 Python @tool】")

    tools_schema = build_tools_schema()
    print("【步骤 1 · 准备 schema】convert_to_openai_tool → JSON 将随第 1 次请求发出")
    print("  schema →", json.dumps(tools_schema, ensure_ascii=False)[:120], "...")

    llm = build_llm()
    bound = llm.bind(tools=tools_schema)
    messages: list[BaseMessage] = [HumanMessage(content=USER_QUESTION_B)]

    print("\n【步骤 2 · 第 1 次调 LLM】llm.bind(tools=schema).invoke(...)")
    ai: AIMessage = bound.invoke(messages)
    if ai.content:
        print("  content:", ai.content)
    if not getattr(ai, "tool_calls", None):
        print("  （未触发 tool_calls，模型直接文本回答）")
        return

    messages.append(ai)
    for tc in ai.tool_calls:
        print(
            "  tool_call:",
            json.dumps({"name": tc["name"], "args": tc["args"]}, ensure_ascii=False),
        )

        result = get_weather.invoke(tc["args"])
        print(f"【步骤 3 · 应用层执行】{tc['name']}({tc['args']}) → {result!r}")
        messages.append(ToolMessage(content=str(result), tool_call_id=tc["id"]))

    print("\n【步骤 4 · ToolMessage 已写入对话历史】")
    for i, m in enumerate(messages, start=1):
        role = type(m).__name__
        preview = getattr(m, "content", "") or str(getattr(m, "tool_calls", ""))[:80]
        print(f"  [{i}] {role}: {str(preview)[:100]}")

    print("\n【步骤 5 · 第 2 次调 LLM】bound.invoke(messages) — 保持同一工具配置")
    final = bound.invoke(messages)
    print("  【最终自然语言回答】", final.content)


def main() -> None:
    print("=" * 60)
    demo_a_platform_search()
    print()
    print("=" * 60)
    demo_b_local_tool()


if __name__ == "__main__":
    main()
