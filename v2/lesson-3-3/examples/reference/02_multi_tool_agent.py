"""
知识点：多工具协作 — 模型按问题选择不同工具，可多轮串联。

运行（在 lesson-3-3 目录）：
  uv run python examples/reference/02_multi_tool_agent.py
"""

from __future__ import annotations

import ast
import operator
from datetime import datetime

from langchain_core.tools import tool

from _common import WEATHER_DB, demo_multi_tool_offline, get_api_key, run_agent


@tool
def get_weather(city: str) -> str:
    """查询城市天气。"""
    city = city.strip()
    return WEATHER_DB.get(city, f"{city}：暂无数据")


@tool
def calculator(expression: str) -> str:
    """计算简单算术表达式，仅支持 + - * / 和括号。例如 (23*17)+49"""
    allowed_ops = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.USub: operator.neg,
    }

    def _eval(node: ast.AST) -> float:
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.BinOp):
            return allowed_ops[type(node.op)](_eval(node.left), _eval(node.right))
        if isinstance(node, ast.UnaryOp):
            return allowed_ops[type(node.op)](_eval(node.operand))
        raise ValueError("不支持的表达式")

    tree = ast.parse(expression.strip(), mode="eval")
    result = _eval(tree.body)
    if result == int(result):
        return str(int(result))
    return str(result)


@tool
def get_current_time() -> str:
    """返回当前服务器时间（教学演示）。"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def main() -> None:
    q = "先查北京天气，再帮我算 (23*17)+49，最后告诉我现在几点。"
    if not get_api_key():
        print("未配置 DASHSCOPE_API_KEY，进入离线演示。\n")
        demo_multi_tool_offline(q)
        return

    tools = [get_weather, calculator, get_current_time]
    print("【多工具协作】工具：", ", ".join(t.name for t in tools))
    print("用户:", q, "\n")
    answer = run_agent(q, tools, max_rounds=10)
    print("\n助手:", answer)


if __name__ == "__main__":
    main()
