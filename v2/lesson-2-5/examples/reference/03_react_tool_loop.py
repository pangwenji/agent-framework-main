"""
知识点：ReAct 思想 — 「推理」与「行动」交替；本示例用 **bind_tools** 展示现代 tool calling 形态。

经典 ReAct 论文使用 Thought / Action / Observation 的**纯文本循环**；
当前主流 API 多以 **函数调用** 表达 Action，语义一致、解析更稳。

运行（在 lesson-2-5 目录）：
  uv run python examples/reference/03_react_tool_loop.py
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool

_ROOT = Path(__file__).resolve().parents[2]
_ENV = _ROOT / ".env"
load_dotenv(_ENV)


def get_api_key() -> str:
    return (os.getenv("DASHSCOPE_API_KEY") or "").strip()


@tool
def multiply(a: int, b: int) -> int:
    """计算两个整数相乘。需要算乘法时调用。"""
    return a * b


@tool
def add(a: int, b: int) -> int:
    """计算两个整数相加。需要算加法时调用。"""
    return a + b


def run_tool_loop(
    llm: ChatTongyi,
    user_text: str,
    max_rounds: int = 6,
) -> str:
    tools = [multiply, add]
    tool_map = {t.name: t for t in tools}
    bound = llm.bind_tools(tools)
    messages = [
        SystemMessage(
            content=(
                "你是数学助手。对用户问题先判断是否需调用工具；"
                "需要时用 multiply / add 精确计算，再给出简短中文结论。"
            ),
        ),
        HumanMessage(content=user_text),
    ]

    for _ in range(max_rounds):
        ai: AIMessage = bound.invoke(messages)
        messages.append(ai)
        if not getattr(ai, "tool_calls", None):
            return str(ai.content)

        for tc in ai.tool_calls:
            name = tc["name"]
            args = tc["args"]
            out = tool_map[name].invoke(args)
            print(out)
            messages.append(ToolMessage(content=str(out), tool_call_id=tc["id"]))

    return "已达到最大工具轮次。"


def main() -> None:
    q = "帮我算 (23 * 17) + 49，只要最终结果。"
    print("用户问题:", q)
    print("\n预期：模型会先 multiply(23,17)，再 add(结果,49)。")

    key = get_api_key()
    if not key:
        print("\n未配置 DASHSCOPE_API_KEY：不执行工具循环。可参考 lesson-2-2 的 bind_tools 脚本。")
        return

    llm = ChatTongyi(
        model=os.getenv("DASHSCOPE_LLM_MODEL", "qwen-plus"),
        temperature=0,
        api_key=key,
    )
    print("\n=== 助手（含工具调用轨迹）===")
    print(run_tool_loop(llm, q))


if __name__ == "__main__":
    main()
