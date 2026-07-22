"""
知识点：循环 — 条件边指回前序节点，直到满足退出条件。

运行（在 lesson-3-2 目录）：
  uv run python examples/reference/04_loop.py
"""

from __future__ import annotations

import operator
from typing import Annotated, Literal, TypedDict

from langgraph.graph import END, START, StateGraph

from _common import print_log


class State(TypedDict):
    log: Annotated[list[str], operator.add]
    round: int
    max_rounds: int


def work(state: State) -> dict:
    n = state["round"] + 1
    return {"log": [f"第 {n} 轮处理"], "round": n}


def should_continue(state: State) -> Literal["loop", "done"]:
    if state["round"] >= state["max_rounds"]:
        return "done"
    return "loop"


def build_app():
    graph = StateGraph(State)
    graph.add_node("work", work)
    graph.add_edge(START, "work")
    graph.add_conditional_edges(
        "work",
        should_continue,
        {"loop": "work", "done": END},
    )
    return graph.compile()


def main() -> None:
    app = build_app()
    print("【循环】work 自环，max_rounds=3 后结束\n")
    result = app.invoke({"log": [], "round": 0, "max_rounds": 3})
    print_log(result, label="最终")
    print("  round =", result["round"])


if __name__ == "__main__":
    main()
