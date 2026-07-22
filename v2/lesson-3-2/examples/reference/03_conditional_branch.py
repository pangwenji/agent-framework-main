"""
知识点：条件分支 — add_conditional_edges 根据状态路由。

运行（在 lesson-3-2 目录）：
  uv run python examples/reference/03_conditional_branch.py
"""

from __future__ import annotations

import operator
from typing import Annotated, Literal, TypedDict

from langgraph.graph import END, START, StateGraph

from _common import print_log


class State(TypedDict):
    log: Annotated[list[str], operator.add]
    score: int


def grade(state: State) -> dict:
    return {"log": [f"阅卷 score={state['score']}"]}


def pass_node(state: State) -> dict:
    return {"log": ["及格：发证书"]}


def retry_node(state: State) -> dict:
    return {"log": ["不及格：安排补考"]}


def route_after_grade(state: State) -> Literal["pass", "retry"]:
    return "pass" if state["score"] >= 60 else "retry"


def build_app():
    graph = StateGraph(State)
    graph.add_node("grade", grade)
    graph.add_node("pass", pass_node)
    graph.add_node("retry", retry_node)
    graph.add_edge(START, "grade")
    graph.add_conditional_edges(
        "grade",
        route_after_grade,
        {"pass": "pass", "retry": "retry"},
    )
    graph.add_edge("pass", END)
    graph.add_edge("retry", END)
    return graph.compile()


def main() -> None:
    app = build_app()
    for score in (75, 45):
        print(f"\n--- 输入 score={score} ---")
        result = app.invoke({"log": [], "score": score})
        print_log(result, label="最终")


if __name__ == "__main__":
    main()
