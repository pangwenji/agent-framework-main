"""
知识点：错误处理 — 工具异常捕获后作为 Observation 回填，避免 Agent 整体崩溃。

运行（在 lesson-3-3 目录）：
  uv run python examples/reference/03_error_handling.py
"""

from __future__ import annotations

from langchain_core.tools import tool

from _common import WEATHER_DB, get_api_key, run_agent


@tool
def get_weather_strict(city: str) -> str:
    """查询天气。city 必须是支持列表中的城市，否则报错。"""
    city = city.strip()
    if city not in WEATHER_DB:
        raise ValueError(f"不支持的城市: {city}")
    return WEATHER_DB[city]


@tool
def get_weather_safe(city: str) -> str:
    """查询天气（安全版，未知城市返回提示而不抛异常）。"""
    city = city.strip()
    return WEATHER_DB.get(city, f"{city}：暂无数据，请换城市")


def demo_unsafe() -> None:
    """未开 safe_tools 时，严格工具抛错会中断循环（教学对比）。"""
    print("--- A. 未包装：get_weather_strict + 火星市 ---")
    print("（若模型调用了 strict 工具，可能看到 TOOL_ERROR 或异常栈）\n")
    try:
        run_agent(
            "火星市今天天气怎么样？",
            [get_weather_strict],
            max_rounds=4,
            safe_tools=False,
        )
    except Exception as exc:  # noqa: BLE001
        print("  捕获到未处理异常:", exc)


def demo_safe() -> None:
    print("\n--- B. safe_tools=True：异常转成 Observation ---\n")
    answer = run_agent(
        "火星市天气如何？若失败请换杭州再答。",
        [get_weather_strict, get_weather_safe],
        max_rounds=6,
        safe_tools=True,
    )
    print("\n助手:", answer)


def main() -> None:
    if not get_api_key():
        print("未配置 DASHSCOPE_API_KEY，无法演示错误处理（需真实 tool_calls）。")
        print("\n离线说明：")
        print("  1. 工具 raise → 应用层应 catch，把错误文本塞进 ToolMessage")
        print("  2. 模型看到 Observation 里的错误，可改参数重试或换工具")
        return

    print("【错误处理】对比未包装 vs safe_tools\n")
    demo_unsafe()
    demo_safe()


if __name__ == "__main__":
    main()
