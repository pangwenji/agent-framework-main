"""
知识点：ReAct 循环 — 决策 / Action / Observation；本课用 create_agent 跑工具循环。

运行（在 lesson-3-1 目录）：
  uv run python examples/reference/02_react_loop.py
"""

from __future__ import annotations

import os
from collections.abc import Sequence
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langchain_core.tools import tool

_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(_ROOT / ".env")

REACT_SYSTEM_PROMPT = (
    "你是数学助手。需要精确计算时调用 multiply / add；"
    "根据工具返回继续决策，最终只给出简短答案。"
)
MAX_ROUNDS = 6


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


def print_react_trajectory(messages: Sequence[BaseMessage]) -> None:
    """把 Agent 消息列表格式化为 ReAct 轨迹。"""
    round_i = 0
    for msg in messages:
        if isinstance(msg, AIMessage):
            if getattr(msg, "tool_calls", None):
                round_i += 1
                print(f"\n--- 第 {round_i} 轮 ---")
                if msg.content:
                    print("[模型文本] ", msg.content)
                for tc in msg.tool_calls:
                    print(f"[Action] {tc['name']}({tc['args']})")
            else:
                round_i += 1
                print(f"\n--- 第 {round_i} 轮 ---")
                print("[Observation] 无工具调用，模型给出 Final Answer")
                print("  回答:", msg.content)
        elif isinstance(msg, ToolMessage):
            print(f"[Observation] {msg.content}")


@tool
def multiply(a: int, b: int) -> int:
    """计算两个整数相乘。"""
    return a * b


@tool
def add(a: int, b: int) -> int:
    """计算两个整数相加。"""
    return a + b


def main() -> None:
    q = "帮我算 (23 * 17) + 49，只要最终结果。"
    print("用户问题:", q)
    print("\n预期轨迹：multiply(23,17) → add(结果,49) → Final Answer")

    llm = build_llm()
    agent = create_agent(
        model=llm,
        tools=[multiply, add],
        system_prompt=REACT_SYSTEM_PROMPT,
    )

    print("\n=== ReAct 轨迹（create_agent）===")
    result = agent.invoke(
        {"messages": [HumanMessage(content=q)]},
        config={"recursion_limit": MAX_ROUNDS * 2 + 2},
    )
    print_react_trajectory(result["messages"])


if __name__ == "__main__":
    main()
