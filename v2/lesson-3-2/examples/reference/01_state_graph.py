"""
知识点：StateGraph — 共享状态 + 编译后可 invoke 的图。

运行（在 lesson-3-2 目录）：
  uv run python examples/reference/01_state_graph.py
"""

from __future__ import annotations

import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph

from _common import print_log


class State(TypedDict):
    """图的全局状态：log 用 reducer 把各节点返回值拼接起来。"""

    log: Annotated[list[str], operator.add]


def ingest(state: State) -> dict:
    return {"log": ["收到任务"]}


def summarize(state: State) -> dict:
    return {"log": [f"共 {len(state['log'])} 步后汇总"]}


def build_app():
    graph = StateGraph(State)
    graph.add_node("ingest", ingest)
    graph.add_node("summarize", summarize)
    graph.add_edge(START, "ingest")
    graph.add_edge("ingest", "summarize")
    graph.add_edge("summarize", END)
    return graph.compile()


def main() -> None:
    app = build_app()
    print("【StateGraph】线性流：START -> ingest -> summarize -> END\n")
    result = app.invoke({"log": []})
    print_log(result, label="最终")


if __name__ == "__main__":
    main()
