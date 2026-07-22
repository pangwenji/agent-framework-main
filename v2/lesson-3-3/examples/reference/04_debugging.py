"""
知识点：调试技巧 — verbose=debug 打印每轮消息与 tool_call。

运行（在 lesson-3-3 目录）：
  uv run python examples/reference/04_debugging.py
"""

from __future__ import annotations

from langchain_core.tools import tool

from _common import WEATHER_DB, get_api_key, run_agent


@tool
def get_weather(city: str) -> str:
    """查询城市天气。"""
    return WEATHER_DB.get(city.strip(), f"{city}：暂无数据")


@tool
def calculator(expression: str) -> str:
    """计算算术表达式。"""
    # 复用 02 的逻辑，调试课简化
    import ast
    import operator

    allowed = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
    }

    def ev(n: ast.AST) -> float:
        if isinstance(n, ast.Constant):
            return float(n.value)
        if isinstance(n, ast.BinOp):
            return allowed[type(n.op)](ev(n.left), ev(n.right))
        raise ValueError("invalid")

    return str(int(ev(ast.parse(expression, mode="eval").body)))


def print_debug_tips() -> None:
    print(
        """
【调试清单】
  1. 看每轮是否出现 tool_calls（没有则可能 prompt 不清晰或模型直接答）
  2. 核对 Observation 是否与工具返回值一致（排除执行层 bug）
  3. 检查 messages 是否按 Human -> AI -> ToolMessage 顺序回填
  4. 限制 max_rounds，防止死循环烧额度
  5. 生产可接 LangSmith / 自建日志，本课用 verbose=debug 入门
"""
    )


def main() -> None:
    q = "杭州天气怎样？顺便算 12*8。"
    if not get_api_key():
        print("未配置 DASHSCOPE_API_KEY，无法演示 debug 轨迹。")
        print_debug_tips()
        return

    print("【调试模式】verbose=debug\n")
    print("用户:", q)
    answer = run_agent(q, [get_weather, calculator], max_rounds=6, verbose="debug")
    print("\n【最终回答】", answer)
    print_debug_tips()


if __name__ == "__main__":
    main()
