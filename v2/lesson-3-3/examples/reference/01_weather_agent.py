"""
知识点：天气查询 Agent — 单工具 + bind_tools 循环。

运行（在 lesson-3-3 目录）：
  uv run python examples/reference/01_weather_agent.py
"""

from __future__ import annotations

from langchain_core.tools import tool

from _common import WEATHER_DB, demo_weather_offline, get_api_key, run_agent


@tool
def get_weather(city: str) -> str:
    """查询指定城市当前天气。参数 city 为中文城市名，如北京、杭州。"""
    city = city.strip()
    if city not in WEATHER_DB:
        return f"{city}：暂无天气数据，请换一个城市名（支持：{', '.join(WEATHER_DB)}）"
    return WEATHER_DB[city]


def main() -> None:
    questions = [
        "杭州今天天气怎么样？",
        "上海和深圳相比哪个更热？先分别查天气再回答。",
    ]
    if not get_api_key():
        print("未配置 DASHSCOPE_API_KEY，进入离线演示。\n")
        for q in questions:
            demo_weather_offline(q)
            print()
        return

    print("【天气查询 Agent】工具：get_weather\n")
    for q in questions:
        print("用户:", q)
        answer = run_agent(q, [get_weather], max_rounds=6)
        print("助手:", answer)
        print("-" * 50)


if __name__ == "__main__":
    main()
